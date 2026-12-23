import hashlib,hmac,json,os,time,urllib.parse,urllib.request
from datetime import datetime,timezone
KEY=os.environ['ALIEXPRESS_APP_KEY'].strip(); SECRET=os.environ['ALIEXPRESS_APP_SECRET'].strip(); TRACK=os.environ['ALIEXPRESS_TRACKING_ID'].strip()
BASE='https://api-sg.aliexpress.com/sync'
def canonical(p): return ''.join(k+str(p[k]) for k in sorted(p) if k!='sign' and p[k] is not None and str(p[k])!='')
def sign(p, mode):
 c=canonical(p)
 if mode=='md5-wrap': return hashlib.md5((SECRET+c+SECRET).encode()).hexdigest().upper()
 if mode=='hmac-md5': return hmac.new(SECRET.encode(),c.encode(),hashlib.md5).hexdigest().upper()
 if mode=='hmac-sha256': return hmac.new(SECRET.encode(),c.encode(),hashlib.sha256).hexdigest().upper()
 if mode=='sha256-wrap': return hashlib.sha256((SECRET+c+SECRET).encode()).hexdigest().upper()
 if mode=='hmac-sha256-wrap': return hmac.new(SECRET.encode(),(SECRET+c+SECRET).encode(),hashlib.sha256).hexdigest().upper()
 raise ValueError(mode)
def call(method_label,sign_label,timestamp):
 p={'app_key':KEY,'format':'json','method':'aliexpress.affiliate.product.query','partner_id':'taobao-sdk-python-20200924','sign_method':method_label,'timestamp':timestamp,'v':'2.0','keywords':'AA alkaline battery','page_no':'1','page_size':'1','ship_to_country':'ES','sort':'LAST_VOLUME_DESC','target_currency':'EUR','target_language':'ES','tracking_id':TRACK}
 p['sign']=sign(p,sign_label)
 data=urllib.parse.urlencode(p).encode()
 req=urllib.request.Request(BASE,data=data,method='POST',headers={'Content-Type':'application/x-www-form-urlencoded;charset=UTF-8'})
 try:
  with urllib.request.urlopen(req,timeout=25) as r: out=json.loads(r.read().decode())
 except Exception as e:
  if hasattr(e,'read'):
   try:out=json.loads(e.read().decode())
   except Exception:return ('HTTP_ERROR',str(getattr(e,'code','?')))
  else:return ('HTTP_ERROR',type(e).__name__)
 if 'error_response' in out:
  er=out['error_response'];return ('API_ERROR',str(er.get('code','?')),str(er.get('msg',''))[:100],str(er.get('sub_code',''))[:80],str(er.get('sub_msg',''))[:120])
 key='aliexpress_affiliate_product_query_response'
 if key in out:
  resp=out[key].get('resp_result',{}).get('result',{}).get('products',{}).get('product',[])
  count=len(resp) if isinstance(resp,list) else (1 if resp else 0)
  return ('OK',count)
 return ('UNEXPECTED',','.join(list(out)[:5]))
# Different signature algorithms, the two documented parameter-name conventions, and both documented timestamp forms.
methods=[('md5','md5-wrap'),('hmac','hmac-md5'),('hmac-sha256','hmac-sha256'),('sha256','hmac-sha256'),('hmac-sha256','sha256-wrap'),('hmac-sha256','hmac-sha256-wrap')]
for label,mode in methods:
 for ts in (str(int(time.time()*1000)),datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')):
  result=call(label,mode,ts)
  print('probe',label,mode,'timestamp_ms' if ts.isdigit() else 'timestamp_text','=>',result,flush=True)
  if result[0]=='OK': raise SystemExit(0)
print('No signature variant was accepted; no page or Telegram changes were attempted.')
raise SystemExit(2)
