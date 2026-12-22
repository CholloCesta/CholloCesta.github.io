#!/usr/bin/env python3
"""Fetch matching battery product images from the official AliExpress affiliate API.
Only edits pilas-baterias.html. Runs in the existing AliExpress Actions job so secrets
stay in GitHub Actions and no affiliate credentials are copied to a file.
"""
import html, hmac, hashlib, json, os, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / 'pilas-baterias.html'


def req_env(key):
    value=os.getenv(key,'').strip()
    if not value: raise RuntimeError(f'Missing {key} for official AliExpress affiliate API')
    return value


def signature(params, secret):
    body=secret+''.join(f'{k}{params[k]}' for k in sorted(params))+secret
    return hmac.new(secret.encode(),body.encode(),hashlib.sha256).hexdigest().upper()


def query_api(keywords):
    params={
      'app_key':req_env('ALIEXPRESS_APP_KEY'), 'keywords':keywords,
      'method':'aliexpress.affiliate.product.query','page_no':'1','page_size':'30',
      'ship_to_country':'ES','sign_method':'sha256','sort':'LAST_VOLUME_DESC',
      'target_currency':'EUR','target_language':'ES',
      'timestamp':str(int(time.time()*1000)), 'tracking_id':req_env('ALIEXPRESS_TRACKING_ID')
    }
    params['sign']=signature(params,req_env('ALIEXPRESS_APP_SECRET'))
    request=urllib.request.Request('https://api-sg.aliexpress.com/sync',data=urllib.parse.urlencode(params).encode(),method='POST')
    with urllib.request.urlopen(request,timeout=35) as response:
        data=json.loads(response.read().decode('utf-8'))
    key='aliexpress_affiliate_product_query_response'
    if key not in data:
        err=data.get('error_response',{})
        raise RuntimeError('AliExpress API response has no products ('+str(err.get('code','?'))+')')
    products=data[key].get('resp_result',{}).get('result',{}).get('products',{}).get('product',[])
    return [products] if isinstance(products,dict) else products


def clean(text):
    return re.sub(r'[^a-z0-9]+',' ',html.unescape(text).lower()).strip()


def parse_query(block):
    m=re.search(r'<a\b(?=[^>]*\bclass="ali")(?=[^>]*\bhref="([^"]+)")[^>]*>',block,re.I)
    if not m: return ''
    url=html.unescape(m.group(1)); path=urllib.parse.urlparse(url).path
    q=re.search(r'/w/wholesale-(.+)\.html$',path,re.I)
    return urllib.parse.unquote(q.group(1)).replace('-',' ') if q else ''


def is_expected(title, heading):
    t=clean(title); h=clean(heading)
    # Exact form-factor / chemistry constraints stop the API's generic top sellers
    # from supplying an unrelated battery photo.
    if re.search(r'\b(?:cargador|charger)\b',h):
        if not re.search(r'\b(?:cargador|charger)\b',t): return False
        if not re.search(r'\b(?:nimh|ni mh|ni-mh)\b',h) or not re.search(r'\b(?:nimh|ni mh|ni-mh)\b',t):
            if 'litio' not in h and 'lithium' not in h: return False
        if 'litio' in h or 'lithium' in h:
            return ('lithium' in t or 'li ion' in t or 'litio' in t) and bool(re.search(r'\baa\b',t)) and bool(re.search(r'\baaa\b',t))
        if re.search(r'\buniversal\b',h):
            return bool(re.search(r'\b(?:aa|aaa)\b',t)) and ('c' in t or 'd' in t or '9v' in t)
        return bool(re.search(r'\baa\b',t)) and bool(re.search(r'\baaa\b',t))
    mapping=[
      (r'\bcr123a\b', ['cr123a']), (r'\bcr2032\b',['cr2032']), (r'\bcr2025\b',['cr2025']),
      (r'\bcr2016\b',['cr2016']), (r'\bcr1632\b',['cr1632']), (r'\bcr2450\b',['cr2450']),
      (r'\blr44\b|\bag13\b',['lr44','ag13']), (r'\blr41\b|\bag3\b',['lr41','ag3']),
      (r'\bsr626sw\b|\b377\b',['sr626sw','377']), (r'\bsr621sw\b|\b364\b',['sr621sw','364']),
    ]
    for pattern, tokens in mapping:
      if re.search(pattern,h): return any(re.search(r'\b'+re.escape(x)+r'\b',t) for x in tokens)
    if re.search(r'\b(?:aaa|lr03|hr03)\b',h): return bool(re.search(r'\b(?:aaa|lr03|hr03)\b',t))
    if re.search(r'\b(?:aa|lr6|hr6)\b',h): return bool(re.search(r'\b(?:aa|lr6|hr6)\b',t)) and not re.search(r'\b(?:aaa|lr03|hr03)\b',t)
    if re.search(r'\b(?:lr14|hr14)\b|\b(?:pila c|c lr14|c hr14)\b',h): return bool(re.search(r'\b(?:lr14|hr14|size c|type c|baby c)\b',t))
    if re.search(r'\b(?:lr20|hr20)\b|\b(?:pila d|d lr20|d hr20)\b',h): return bool(re.search(r'\b(?:lr20|hr20|size d|type d|mono d)\b',t))
    if re.search(r'\b(?:9 ?v|6lr61)\b',h): return bool(re.search(r'\b(?:9 ?v|6lr61)\b',t))
    return False


def allowed_image(url):
    host=(urlparse(url).hostname or '').lower()
    return urlparse(url).scheme=='https' and (host.endswith('.alicdn.com') or host.endswith('.aliexpress-media.com'))


def valid_promo(url):
    u=urlparse(url or '')
    return u.scheme=='https' and (u.hostname or '').lower()=='s.click.aliexpress.com'


def main():
    if not PAGE.is_file(): raise RuntimeError('battery page not found in repository')
    source=PAGE.read_text(encoding='utf-8')
    pattern=re.compile(r'<article class="product-card"[^>]*>.*?</article>',re.S)
    matches=list(pattern.finditer(source))
    if len(matches)!=25: raise RuntimeError(f'Expected 25 battery cards; found {len(matches)}')
    updated=source
    successes=0
    for match in reversed(matches):
        block=match.group(0)
        h=re.search(r'<h3>(.*?)</h3>',block,re.S)
        if not h: print('Skip card without heading'); continue
        heading=re.sub(r'<[^>]+>','',h.group(1)).strip()
        keywords=parse_query(block)
        if not keywords: print('Skip card without AliExpress query:',heading); continue
        try:
            products=query_api(keywords)
        except Exception as exc:
            print('API query failed for',heading,':',type(exc).__name__,str(exc)[:160]); continue
        candidates=[]
        for product in products:
            title=' '.join(str(product.get('product_title','')).split())
            image=str(product.get('product_main_image_url','') or '')
            product_url=str(product.get('product_detail_url','') or '')
            promo=str(product.get('promotion_link','') or '')
            if title and allowed_image(image) and is_expected(title,heading) and product_url.startswith('https://'):
                score=sum(1 for word in clean(keywords).split() if len(word)>2 and word in clean(title))
                candidates.append((score,product,title,image,product_url,promo))
        if not candidates:
            print('No exact-format match returned; left placeholder:',heading); continue
        _,product,title,image,product_url,promo=max(candidates,key=lambda x:x[0])
        # The photo is clickable. Use an API-generated promotion link if returned;
        # otherwise keep the existing AliExpress search CTA unchanged.
        old_link=parse_existing_ali(block)
        target=promo if valid_promo(promo) else (old_link or product_url)
        figure=(f'<figure class="api-product-image"><a href="{html.escape(target,quote=True)}" target="_blank" '
                f'rel="sponsored nofollow noopener"><img src="{html.escape(image,quote=True)}" '
                f'alt="{html.escape(title,quote=True)}" loading="lazy" referrerpolicy="no-referrer"></a>'
                '<figcaption>Imagen de producto de la API oficial de AliExpress</figcaption></figure>')
        # Replace any previous API image so the routine is safe to re-run.
        block=re.sub(r'<figure class="api-product-image">.*?</figure>\s*','',block,flags=re.S)
        icon=re.search(r'<div class="product-icon"[^>]*>.*?</div>',block,re.S)
        if icon:
            block=block[:icon.start()]+figure+block[icon.end():]
        else:
            block=re.sub(r'(<article class="product-card"[^>]*>)',r'\1'+figure,block,count=1)
        # If the API returned its actual affiliate deep link, use it for the Ali CTA too.
        if valid_promo(promo):
            block=re.sub(r'(<a class="ali" href=")[^"]+',lambda m:m.group(1)+html.escape(promo,quote=True),block,count=1)
        updated=updated[:match.start()]+block+updated[match.end():]
        successes+=1
        print('MATCHED IMAGE:',heading,'=>',title[:130],'| affiliate link:',valid_promo(promo))
        time.sleep(.15)
    if successes==0: raise RuntimeError('AliExpress API returned no verified product images; no page changes made')
    if '.api-product-image{' not in updated:
        css='''\n.api-product-image{margin:0 0 13px;padding:10px;background:#fff;border:1px solid var(--line);border-radius:12px}.api-product-image a{display:grid;place-items:center;min-height:160px}.api-product-image img{display:block;width:100%;height:160px;object-fit:contain}.api-product-image figcaption{font-size:.74rem;text-align:center;color:var(--muted);padding-top:5px}\n'''
        updated=updated.replace('</style>',css+'</style>',1)
    PAGE.write_text(updated,encoding='utf-8')
    print(f'Updated {successes}/{len(matches)} battery product cards using official AliExpress API image URLs.')
    return 0


def parse_existing_ali(block):
    m=re.search(r'<a class="ali" href="([^"]+)"',block)
    return html.unescape(m.group(1)) if m else ''

if __name__=='__main__':
    try: raise SystemExit(main())
    except Exception as exc:
        print(f'ERROR: {type(exc).__name__}: {exc}',file=sys.stderr)
        raise SystemExit(1)
