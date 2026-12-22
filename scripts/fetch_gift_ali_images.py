#!/usr/bin/env python3
"""Add only official AliExpress affiliate API images to matching gift cards."""
import os, re, json, hmac, hashlib, time, urllib.parse, urllib.request, html, sys
from pathlib import Path

PAGE = Path('regalos-navidad-reyes.html')
PARTNER_ID = 'iop-sdk-python-20220609'
APP_KEY = os.getenv('ALIEXPRESS_APP_KEY', '563626')
APP_SECRET = os.getenv('ALIEXPRESS_APP_SECRET', '')
TRACKING_ID = os.getenv('ALIEXPRESS_TRACKING_ID', 'chollocesta')

# Each entry requires at least one match from every group. This avoids putting
# a vaguely related marketplace photo on a card.
ITEMS = {
 'Set de Cuidado Facial e Hidratación': ('set cuidado facial hidratacion regalo', [['facial','skin','skincare','serum','crema'], ['set','kit','pack','gift']]),
 'Secador iónico o moldeador de pelo': ('secador ionico moldeador pelo', [['secador','dryer','hair'], ['pelo','hair','ionic','ionico','styler','moldeador']]),
 'Masajeador eléctrico cervical y corporal': ('masajeador cervical electrico cuello', [['masajeador','massager','massage'], ['cervical','neck','cuello','shiatsu']]),
 'Reloj inteligente deportivo': ('smartwatch deportivo gps', [['smartwatch','smart watch','reloj'], ['deportivo','sport','gps','fitness']]),
 'Auriculares inalámbricos con cancelación de ruido': ('auriculares bluetooth cancelacion ruido', [['auricular','headphone','earbud','earphone'], ['bluetooth','wireless','inalambrico']]),
 'Asistente de voz y altavoz inteligente': ('altavoz inteligente asistente voz', [['altavoz','speaker'], ['inteligente','smart','voice','asistente']]),
 'Juegos de mesa en familia': ('juegos de mesa familiares', [['juego','game'], ['mesa','board','family','familia']]),
 'Robótica y bloques de construcción': ('juguete robotica bloques construccion niños', [['robot','robotica','building','bloques','construction'], ['toy','juguete','kids','niños','children','block']]),
 'Guirnaldas y luces LED decorativas': ('guirnaldas luces led decorativas navidad', [['guirnalda','string','fairy','decorative','decorativa'], ['led','light','luces','lights']]),
 'Velas aromáticas y difusores de ambiente': ('velas aromaticas difusor ambiente', [['vela','candle','difusor','diffuser'], ['aromatica','scented','aromatic','aroma','essential']]),
 'Taza térmica o infusor de té original': ('taza termica infusor te', [['taza','mug','cup','infusor','infuser'], ['termica','thermal','tea','te','insulated']]),
 'Organizador de escritorio y soporte': ('soporte portatil organizador escritorio', [['organizador','organizer','stand','support','soporte'], ['escritorio','desk','laptop','portatil']]),
}

def sign(params):
    text = ''.join(f'{k}{v}' for k, v in sorted(params.items()))
    return hmac.new(APP_SECRET.encode(), text.encode(), hashlib.sha256).hexdigest().upper()

def query(keywords):
    params = {
      'app_key': APP_KEY, 'format': 'json', 'keywords': keywords,
      'method': 'aliexpress.affiliate.product.query', 'page_no': '1', 'page_size': '15',
      'partner_id': PARTNER_ID, 'ship_to_country': 'ES', 'sign_method': 'sha256',
      'simplify': 'false', 'sort': 'LAST_VOLUME_DESC', 'target_currency': 'EUR',
      'target_language': 'ES', 'timestamp': str(int(time.time()*1000)),
      'tracking_id': TRACKING_ID, 'v': '2.0'
    }
    params['sign'] = sign(params)
    req = urllib.request.Request('https://api-sg.aliexpress.com/sync', data=urllib.parse.urlencode(params).encode(), method='POST')
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode())

def normalize(text):
    return re.sub(r'[^a-z0-9áéíóúñ]+', ' ', text.lower())

def choose(products, groups):
    candidates=[]
    for p in products:
        title=p.get('product_title','')
        t=normalize(title)
        if not p.get('product_main_image_url','').startswith('https://'):
            continue
        url=p.get('promotion_link','')
        if not url.startswith('https://'):
            continue
        hits=[sum(1 for word in group if normalize(word).strip() in t) for group in groups]
        if all(hits):
            candidates.append((sum(hits), p))
    return max(candidates, key=lambda x:x[0])[1] if candidates else None

def main():
    if not APP_SECRET:
        print('No se ejecutó: falta el secreto de la API de AliExpress en GitHub Actions.', file=sys.stderr); return 2
    if not PAGE.exists():
        print('No existe la página esperada.', file=sys.stderr); return 2
    source=PAGE.read_text(encoding='utf-8')
    changed=0
    for heading,(keywords,groups) in ITEMS.items():
        pattern=re.compile(r'<article class="card">.*?</article>', re.S)
        match=next((m for m in pattern.finditer(source) if re.search(r'<h3>\s*'+re.escape(heading)+r'\s*</h3>',m.group(0))),None)
        if not match:
            print('No encuentro tarjeta:',heading); continue
        block=match.group(0)
        if 'class="btn btn-ali"' not in block:
            print('Sin botón AliExpress:',heading); continue
        try:
            data=query(keywords)
        except Exception as e:
            print('Falló consulta para',heading,':',type(e).__name__); continue
        root=data.get('aliexpress_affiliate_product_query_response',{})
        products=root.get('resp_result',{}).get('result',{}).get('products',{}).get('product',[])
        if isinstance(products,dict): products=[products]
        item=choose(products,groups)
        if not item:
            print('Sin producto suficientemente coincidente:',heading); continue
        image=item['product_main_image_url']
        link=item['promotion_link']
        title=item.get('product_title','Producto AliExpress')
        image_html=(f'<figure class="card-art card-product-image"><a href="{html.escape(link,quote=True)}" '
                    f'target="_blank" rel="sponsored noopener noreferrer"><img src="{html.escape(image,quote=True)}" '
                    f'alt="{html.escape(title,quote=True)}" loading="lazy"></a><figcaption>Imagen del producto de AliExpress</figcaption></figure>')
        block2=re.sub(r'<div class="card-art">.*?</div>',lambda _:image_html,block,count=1,flags=re.S)
        block2=re.sub(r'href="[^"]*" class="btn btn-ali"',lambda _:f'href="{html.escape(link,quote=True)}" class="btn btn-ali"',block2,count=1)
        if block2!=block:
            source=source[:match.start()]+block2+source[match.end():]
            changed+=1
            print('Añadida imagen/API:',heading,'—',title[:110])
        time.sleep(.25)
    if changed:
        source=source.replace('</style>', '.card-product-image{height:auto;min-height:0;background:#fff;border:1px solid var(--line);padding:10px;display:flex;flex-direction:column;justify-content:center;gap:6px}.card-product-image a{display:flex;align-items:center;justify-content:center;width:100%;min-height:150px}.card-product-image img{display:block;width:100%;height:150px;object-fit:contain}.card-product-image figcaption{font-size:.75rem;color:var(--muted);text-align:center}</style>',1)
        PAGE.write_text(source,encoding='utf-8')
    print('Tarjetas actualizadas:',changed)
    return 0 if changed else 1

if __name__=='__main__':
    sys.exit(main())
