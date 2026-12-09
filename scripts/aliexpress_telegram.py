#!/usr/bin/env python3
"""Select one verified AliExpress affiliate offer and publish it to Telegram + JSON.

Requires an approved AliExpress Affiliate API app and an authorized Telegram bot.
No credentials are stored in this file.
"""
from __future__ import annotations

import html
import json
import os
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_DOWN
from pathlib import Path
from urllib.parse import urlparse

import requests
from aliexpress_api import AliexpressApi, models
from aliexpress_api.skd.api.base import RestApi
from aliexpress_api.skd.api.rest import AliexpressAffiliateProductQueryRequest
from aliexpress_api.helpers import api_request

# This wrapper defaults to port 80: force TLS for every SDK request.
_original_rest_init = RestApi.__init__
def _secure_rest_init(self, domain="api-sg.aliexpress.com", port=443):
    if domain != "api-sg.aliexpress.com":
        raise RuntimeError("Dominio de API no autorizado.")
    _original_rest_init(self, domain, 443)
RestApi.__init__ = _secure_rest_init

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "aliexpress"
LATEST_FILE = DATA_DIR / "latest.json"
POSTED_FILE = DATA_DIR / "posted.json"

QUERIES = [
    "ofertas chollos",
    "hogar jardin",
    "herramientas bricolaje",
    "deporte aire libre",
    "ropa moda accesorios",
    "juguetes niños",
    "coche moto",
    "mascotas",
    "gadgets hogar cocina",
    "accesorios tecnologia movil",
]
MIN_DISCOUNT = Decimal(os.getenv("MIN_DISCOUNT_PERCENT", "25"))
MIN_RECENT_SALES = int(os.getenv("MIN_RECENT_SALES", "20"))
MIN_POSITIVE_RATE = Decimal(os.getenv("MIN_POSITIVE_RATE", "90"))
MAX_PER_QUERY = 30
MAX_POSTED_IDS = 300

FIELDS = [
    "product_id", "product_title", "product_main_image_url", "product_detail_url",
    "promotion_link", "target_original_price", "target_original_price_currency",
    "target_sale_price", "target_sale_price_currency", "lastest_volume",
    "evaluate_rate", "commission_rate",
]


def required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Falta la variable de entorno {name}.")
    return value


def decimal_or_none(value) -> Decimal | None:
    if value is None:
        return None
    try:
        return Decimal(str(value).strip().replace("%", "").replace(",", "."))
    except (InvalidOperation, ValueError):
        return None


def euro(value: Decimal) -> str:
    value = value.quantize(Decimal("0.01"), rounding=ROUND_DOWN)
    whole, _, cents = f"{value:.2f}".partition(".")
    grouped = f"{int(whole):,}".replace(",", ".")
    return f"{grouped},{cents} €"


def allowed_image(url: str) -> bool:
    try:
        host = (urlparse(url).hostname or "").lower()
        return urlparse(url).scheme == "https" and (
            host.endswith(".alicdn.com") or host.endswith(".aliexpress-media.com")
        )
    except Exception:
        return False


def field(product, name, default=None):
    return getattr(product, name, default)


def read_posted() -> list[str]:
    try:
        data = json.loads(POSTED_FILE.read_text("utf-8"))
        return list(data.get("product_ids", [])) if isinstance(data, dict) else []
    except (OSError, json.JSONDecodeError):
        return []


def candidate_from(product) -> dict | None:
    original = decimal_or_none(field(product, "target_original_price"))
    sale = decimal_or_none(field(product, "target_sale_price"))
    original_currency = str(field(product, "target_original_price_currency", "")).upper()
    sale_currency = str(field(product, "target_sale_price_currency", "")).upper()
    if not original or not sale or original <= sale or sale <= 0:
        return None
    if original_currency != "EUR" or sale_currency != "EUR":
        return None
    discount = ((original - sale) * Decimal(100) / original).quantize(
        Decimal("1"), rounding=ROUND_DOWN
    )
    if discount < MIN_DISCOUNT:
        return None
    try:
        recent_sales = int(field(product, "lastest_volume", 0) or 0)
    except (ValueError, TypeError):
        recent_sales = 0
    rating_percent = decimal_or_none(field(product, "evaluate_rate"))
    if recent_sales < MIN_RECENT_SALES or rating_percent is None or rating_percent < MIN_POSITIVE_RATE:
        return None

    image = str(field(product, "product_main_image_url", "") or "")
    if not allowed_image(image):
        return None
    product_id = str(field(product, "product_id", "") or "")
    title = " ".join(str(field(product, "product_title", "") or "").split())
    product_url = str(field(product, "product_detail_url", "") or "")
    affiliate_url = str(field(product, "promotion_link", "") or "")
    if not affiliate_url:
        affiliate_url = product_url
    if not product_id.isdigit() or not title or not product_url:
        return None
    parsed = urlparse(product_url)
    host = (parsed.hostname or '').lower()
    if parsed.scheme != 'https' or not (host == 'aliexpress.com' or host.endswith('.aliexpress.com')):
        return None
    return {
        "product_id": product_id,
        "title": title[:180],
        "image_url": image,
        "product_url": product_url,
        "affiliate_url": affiliate_url,
        "original_price": str(original),
        "sale_price": str(sale),
        "currency": "EUR",
        "discount_percent": int(discount),
        "recent_sales": recent_sales,
        "positive_rate_percent": str(rating_percent),
        "commission_rate": str(field(product, "commission_rate", "") or ""),
        "coupon_code": None,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def select_offer(api, posted_ids: set[str]) -> dict | None:
    candidates = []
    errors = []
    successful_queries = 0
    for query in QUERIES:
        try:
            request = AliexpressAffiliateProductQueryRequest()
            request.keywords = query
            request.page_no = 1
            request.page_size = MAX_PER_QUERY
            request.sort = models.SortBy.LAST_VOLUME_DESC
            request.ship_to_country = 'ES'
            request.target_language = 'ES'
            request.target_currency = 'EUR'
            request.tracking_id = required_env('ALIEXPRESS_TRACKING_ID')
            request.fields = ','.join(FIELDS)
            response = api_request(request, 'aliexpress_affiliate_product_query_response')
            successful_queries += 1
            products = getattr(getattr(response, 'products', None), 'product', [])
            if not isinstance(products, list):
                products = [products]
            for product in products:
                candidate = candidate_from(product)
                if candidate and candidate["product_id"] not in posted_ids:
                    candidate["query"] = query
                    candidates.append(candidate)
        except Exception as exc:  # don't expose keys or raw request data
            if type(exc).__name__ == "ProductsNotFoudException":
                successful_queries += 1  # valid response, but this keyword has no results
            else:
                errors.append(f"{query}: {type(exc).__name__}")
    if not candidates:
        if errors:
            raise RuntimeError("Fallo consultando la API: " + "; ".join(errors))
        return None
    # Prefer a strong discount, then stronger recent sales and positive feedback.
    candidates.sort(
        key=lambda p: (p["discount_percent"], p["recent_sales"], Decimal(p["positive_rate_percent"])),
        reverse=True,
    )
    return candidates[0]


def ensure_affiliate_link(api, offer: dict) -> None:
    link = offer.get("affiliate_url", "")
    host = (urlparse(link).hostname or '').lower()
    if urlparse(link).scheme == 'https' and host == 's.click.aliexpress.com':
        return
    generated = api.get_affiliate_links(offer["product_url"])
    if not generated or not getattr(generated[0], "promotion_link", None):
        raise RuntimeError("La API no devolvió un enlace de afiliado para el producto.")
    link = generated[0].promotion_link
    if urlparse(link).scheme != 'https' or (urlparse(link).hostname or '').lower() != 's.click.aliexpress.com':
        raise RuntimeError('La API devolvió un enlace de afiliado no reconocido.')
    offer['affiliate_url'] = link


def save_json(offer: dict, posted_ids: list[str]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LATEST_FILE.write_text(json.dumps(offer, ensure_ascii=False, indent=2) + "\n", "utf-8")
    POSTED_FILE.write_text(
        json.dumps({"product_ids": posted_ids[-MAX_POSTED_IDS:]}, ensure_ascii=False, indent=2) + "\n",
        "utf-8",
    )


def publish_photo(offer: dict) -> None:
    token = required_env("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "@CholloCesta").strip()
    caption = (
        "<b>🔥 Oferta AliExpress: {title}</b>\n\n"
        "Precio de referencia de la ficha: <s>{original}</s>\n"
        "Ahora: <b>{sale}</b> · <b>−{discount}%</b>\n\n"
        "📦 Precio y entrega pueden variar según variante y dirección. Comprueba el total final en AliExpress.\n"
        "🔗 <a href=\"{link}\">Ver oferta en AliExpress</a>\n\n"
        "📲 <b>Únete a nuestro canal de chollos:</b> https://t.me/CholloCesta\n\n"
        "<i>Enlace de afiliado: CholloCesta puede recibir una comisión si compras, sin coste adicional para ti.</i>"
    ).format(
        title=html.escape(offer["title"]),
        original=euro(Decimal(offer["original_price"])),
        sale=euro(Decimal(offer["sale_price"])),
        discount=offer["discount_percent"],
        link=html.escape(offer["affiliate_url"], quote=True),
    )
    if len(caption) > 1024:
        raise RuntimeError("El texto excede el límite de caption de Telegram; acorta el título.")
    try:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendPhoto",
            data={"chat_id": chat_id, "photo": offer["image_url"], "caption": caption, "parse_mode": "HTML"},
            timeout=45,
        )
        if not response.ok:
            raise RuntimeError(f'Telegram rechazó la petición (HTTP {response.status_code}).')
        body = response.json()
    except requests.RequestException:
        raise RuntimeError('Error de conexión con Telegram; no se ha confirmado el envío.') from None
    if not body.get("ok"):
        raise RuntimeError("Telegram no aceptó la publicación; comprueba que el bot pueda publicar en el canal.")


def main() -> int:
    api = AliexpressApi(
        required_env("ALIEXPRESS_APP_KEY"),
        required_env("ALIEXPRESS_APP_SECRET"),
        models.Language.ES,
        models.Currency.EUR,
        required_env("ALIEXPRESS_TRACKING_ID"),
    )
    posted_ids = read_posted()
    offer = select_offer(api, set(posted_ids))
    if offer is None:
        # Clear a stale web offer only after the API successfully returned searches with no eligible items.
        inactive = {
            "active": False,
            "currency": "EUR",
            "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        if os.getenv("PUBLISH_TO_TELEGRAM", "false").strip().lower() in {"1", "true", "yes"}:
            save_json(inactive, posted_ids)
        print("No se encontró una oferta nueva que supere los filtros; no se publicó nada.")
        return 0
    offer["active"] = True
    ensure_affiliate_link(api, offer)
    offer.pop("query", None)
    if os.getenv("PUBLISH_TO_TELEGRAM", "false").strip().lower() not in {"1", "true", "yes"}:
        print("PRUEBA SIN PUBLICAR:")
        print(json.dumps(offer, ensure_ascii=False, indent=2))
        return 0
    # Post first; only mark the product as posted after Telegram confirms success.
    publish_photo(offer)
    posted_ids.append(offer["product_id"])
    save_json(offer, posted_ids)
    print(f"Publicado producto {offer['product_id']} con descuento calculado del {offer['discount_percent']}%.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        # Third-party SDK exceptions may contain request URLs; never print them.
        if isinstance(exc, RuntimeError):
            print(f"ERROR: {exc}", file=sys.stderr)
        else:
            print(f"ERROR: {type(exc).__name__}; revisa permisos y configuración sin exponer credenciales.", file=sys.stderr)
        raise SystemExit(1)
