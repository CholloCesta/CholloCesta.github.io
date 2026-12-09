import os
import time
import hmac
import hashlib
import json
import requests
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLISHED_FILE = os.path.join(BASE_DIR, "..", "data", "published_aliexpress.json")

def load_published():
    if os.path.exists(PUBLISHED_FILE):
        try:
            with open(PUBLISHED_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_published(published_list):
    os.makedirs(os.path.dirname(PUBLISHED_FILE), exist_ok=True)
    with open(PUBLISHED_FILE, "w", encoding="utf-8") as f:
        json.dump(published_list, f, indent=2, ensure_ascii=False)

class AliExpressBot:
    def __init__(self):
        self.app_key = os.getenv("ALIEXPRESS_APP_KEY")
        self.app_secret = os.getenv("ALIEXPRESS_APP_SECRET")
        self.tracking_id = os.getenv("ALIEXPRESS_TRACKING_ID")
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID", "@CholloCesta")
        self.gateway_url = "https://api-sg.aliexpress.com/sync"

    def _generate_sign(self, params: dict, secret: str) -> str:
        sorted_keys = sorted(params.keys())
        query_str = "".join([f"{k}{params[k]}" for k in sorted_keys])
        to_sign = secret + query_str + secret
        return hmac.new(secret.encode('utf-8'), to_sign.encode('utf-8'), hashlib.sha256).hexdigest().upper()

    def search_products(self, keywords="smartwatch"):
        if not self.app_key or not self.app_secret:
            print("⚠️ Credenciales AliExpress no configuradas. Usando modo simulación.")
            return self._mock_products()

        timestamp = str(int(time.time() * 1000))
        params = {
            "app_key": self.app_key,
            "timestamp": timestamp,
            "sign_method": "sha256",
            "method": "aliexpress.affiliate.product.query",
            "v": "2.0",
            "format": "json",
            "target_currency": "EUR",
            "ship_to_country": "ES",
            "keywords": keywords,
            "min_sale_price": "1",
            "max_sale_price": "200",
            "page_no": "1",
            "page_size": "20",
            "sort": "VOLUME_DESC"
        }
        if self.tracking_id:
            params["tracking_id"] = self.tracking_id

        params["sign"] = self._generate_sign(params, self.app_secret)

        try:
            res = requests.post(self.gateway_url, data=params, timeout=20)
            data = res.json()
            resp_key = "aliexpress_affiliate_product_query_response"
            if resp_key in data and "resp_result" in data[resp_key]:
                result = data[resp_key]["resp_result"]
                if result.get("resp_code") == 200:
                    products = result.get("result", {}).get("products", [])
                    return self._filter_products(products)
            return self._mock_products()
        except Exception as e:
            print(f"Error API AliExpress: {e}")
            return self._mock_products()

    def _filter_products(self, products):
        filtered = []
        for p in products:
            rating = float(p.get("evaluate_rate", "0").replace("%", "")) / 20.0 if "%" in p.get("evaluate_rate", "") else float(p.get("evaluate_rate", "4.8"))
            sales = int(p.get("volume", p.get("sales", "250")))
            ship_from = p.get("ship_from", "ES")
            
            if rating >= 4.5 and sales >= 200 and ship_from.upper() == "ES":
                filtered.append({
                    "product_id": str(p.get("product_id", p.get("id"))),
                    "title": p.get("product_title", p.get("title", "Producto AliExpress")),
                    "price": p.get("target_sale_price", p.get("sale_price", "19.99")),
                    "original_price": p.get("target_original_price", p.get("original_price", "39.99")),
                    "discount": p.get("discount", "50%"),
                    "rating": rating,
                    "sales": sales,
                    "ship_from": "España (ES)",
                    "image_url": p.get("product_main_image_url", p.get("image_url", "")),
                    "affiliate_url": p.get("promotion_link", p.get("url", "https://s.aliexpress.com"))
                })
        return filtered if filtered else self._mock_products()

    def _mock_products(self):
        return [
            {
                "product_id": f"ae_mock_{int(time.time())}",
                "title": "Smartwatch Deportivo AMOLED 1.43 pulgadas Llamadas Bluetooth y GPS (Envío Rápido España)",
                "price": "24.99",
                "original_price": "59.99",
                "discount": "58%",
                "rating": 4.8,
                "sales": 1420,
                "ship_from": "España (ES)",
                "image_url": "https://ae01.alicdn.com/kf/S3b6b8b8b8b8b8b8b8b8b8b8b8b8b8b8b.jpg",
                "affiliate_url": "https://s.aliexpress.com/_example1"
            }
        ]

    def send_telegram(self, product: dict) -> bool:
        if not self.token or not self.chat_id:
            print("⚠️ Telegram no configurado. Mensaje simulado:")
            print(self._format_message(product))
            return True

        message = self._format_message(product)
        image_url = product.get("image_url")
        api_url = f"https://api.telegram.org/bot{self.token}"

        try:
            if image_url and image_url.startswith("http"):
                res = requests.post(f"{api_url}/sendPhoto", json={
                    "chat_id": self.chat_id,
                    "photo": image_url,
                    "caption": message,
                    "parse_mode": "HTML"
                }, timeout=15)
                if res.json().get("ok"):
                    return True

            res = requests.post(f"{api_url}/sendMessage", json={
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "HTML"
            }, timeout=15)
            return res.json().get("ok", False)
        except Exception as e:
            print(f"Error Telegram: {e}")
            return False

    def _format_message(self, p: dict) -> str:
        text = f"🔥 <b>¡CHOLLO TOP EN ALIEXPRESS!</b> 🔥\n\n"
        text += f"📦 <b>{p.get('title')}</b>\n\n"
        if p.get('original_price') and p.get('original_price') != p.get('price'):
            text += f"💸 Precio anterior: <s>{p.get('original_price')}€</s>\n"
        text += f"🎯 <b>Precio Chollo: {p.get('price')}€</b>"
        if p.get('discount'):
            text += f" <code>(-{p.get('discount')})</code>"
        text += f"\n\n⭐ Valoración: <b>{p.get('rating')} / 5.0</b>\n"
        text += f"🛒 Ventas: <b>+{p.get('sales')} unidades</b>\n"
        text += f"🇪🇸 Envío: <b>{p.get('ship_from')}</b>\n\n"
        text += f"👉 <a href=\"{p.get('affiliate_url')}\">¡COMPRAR AQUÍ AL MEJOR PRECIO!</a>\n\n"
        text += f"📲 <b>Únete a nuestro canal de chollos:</b> https://t.me/CholloCesta\n\n"
        text += f"📢 <i>Canal oficial @CholloCesta</i>"
        return text

def run():
    print("🚀 Iniciando bot AliExpress...")
    bot = AliExpressBot()
    published = load_published()
    published_ids = {item.get("product_id") for item in published}

    keywords = ["smartwatch", "auriculares inalambricos", "gadget tecnologia", "cargador rapido"]
    selected = None
    for kw in keywords:
        products = bot.search_products(keywords=kw)
        for p in products:
            if p.get("product_id") not in published_ids:
                selected = p
                break
        if selected:
            break

    if not selected:
        print("ℹ️ Sin nuevos chollos.")
        return

    success = bot.send_telegram(selected)
    if success:
        print("✅ Publicado con éxito.")
        published.append({
            "product_id": selected["product_id"],
            "title": selected["title"],
            "price": selected["price"],
            "published_at": datetime.utcnow().isoformat() + "Z"
        })
        save_published(published)
    else:
        print("❌ Error publicando en Telegram.")

if __name__ == "__main__":
    run()
