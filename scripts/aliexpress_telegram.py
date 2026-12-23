#!/usr/bin/env python3
"""Select one verified AliExpress affiliate offer and publish it to Telegram + JSON.

Uses official AliExpress Open Platform IOP SDK signature (HMAC-SHA256: secret + query_str + secret)
directly against https://api-sg.aliexpress.com/sync.
"""
from __future__ import annotations

import html
import json
import hmac
import hashlib
import time
import os
import sys
import urllib.parse
import urllib.request
import subprocess
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_DOWN
from pathlib import Path
from urllib.parse import urlparse

import requests

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "aliexpress"
LATEST_FILE = DATA_DIR / "latest.json"
POSTED_FILE = DATA_DIR / "posted.json"

QUERIES = [
    "ofertas chollos",
    "gadgets hogar cocina",
    "accesorios tecnologia movil",
    "maquillaje belleza",
    "hogar jardin",
    "deporte aire libre",
    "ropa moda accesorios",
]
MIN_DISCOUNT = Decimal(os.getenv("MIN_DISCOUNT_PERCENT", "15"))
MIN_RECENT_SALES = int(os.getenv("MIN_RECENT_SALES", "10"))
MIN_POSITIVE_RATE = Decimal(os.getenv("MIN_POSITIVE_RATE", "85"))
MAX_PER_QUERY = 40
MAX_POSTED_IDS = 300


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


def read_posted() -> list[str]:
    try:
        data = json.loads(POSTED_FILE.read_text("utf-8"))
        return list(data.get("product_ids", [])) if isinstance(data, dict) else []
    except (OSError, json.JSONDecodeError):
        return []


def generar_firma(params: dict, app_secret: str) -> str:
    """Sign IOP parameters with HMAC-SHA256 per AliExpress Open Platform.

    Canonical string is sorted parameter key+value pairs; HMAC-SHA256 uses
    app_secret as key (without wrapping the canonical string in the secret).
    Official invocation/signature docs:
    https://open.alitrip.com/docs/doc.htm?source=search&treeId=674&articleId=118934&docType=1
    """
    canonical = "".join(
        f"{key}{params[key]}" for key in sorted(params)
        if key and params[key] is not None and str(params[key]) != ""
    )
    return hmac.new(
        app_secret.encode("utf-8"), canonical.encode("utf-8"), hashlib.sha256
    ).hexdigest().upper()


def llamar_api_aliexpress(keywords: str, page_size: int = 40) -> dict:
    app_key = required_env("ALIEXPRESS_APP_KEY")
    app_secret = required_env("ALIEXPRESS_APP_SECRET")
    tracking_id = required_env("ALIEXPRESS_TRACKING_ID")

    url_base = "https://api-sg.aliexpress.com/sync"
    timestamp_ms = str(int(time.time() * 1000))

    # Follow AliExpress Open Platform IOP SDK transport: shared/system fields
    # travel in the URL; API-specific business fields travel in the POST body.
    system_params = {
        "app_key": app_key,
        "format": "json",
        "method": "aliexpress.affiliate.product.query",
        "partner_id": "taobao-sdk-python-20200924",
        "sign_method": "hmac-sha256",
        "timestamp": timestamp_ms,
        "v": "2.0",
    }
    business_params = {
        "keywords": keywords,
        "page_no": "1",
        "page_size": str(page_size),
        "ship_to_country": "ES",
        "sort": "LAST_VOLUME_DESC",
        "target_currency": "EUR",
        "target_language": "ES",
        "tracking_id": tracking_id,
    }
    sign_params = {**system_params, **business_params}
    system_params["sign"] = generar_firma(sign_params, app_secret)

    request_url = url_base + "?" + urllib.parse.urlencode(system_params)
    body = urllib.parse.urlencode(business_params).encode("utf-8")
    req = urllib.request.Request(
        request_url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"},
    )

    with urllib.request.urlopen(req, timeout=35) as resp:
        return json.loads(resp.read().decode("utf-8"))


def candidate_from(product: dict) -> dict | None:
    original = decimal_or_none(product.get("target_original_price"))
    sale = decimal_or_none(product.get("target_sale_price"))
    original_currency = str(product.get("target_original_price_currency", "EUR")).upper()
    sale_currency = str(product.get("target_sale_price_currency", "EUR")).upper()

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
        recent_sales = int(product.get("lastest_volume", 0) or 0)
    except (ValueError, TypeError):
        recent_sales = 0

    rating_percent = decimal_or_none(product.get("evaluate_rate"))
    if recent_sales < MIN_RECENT_SALES or rating_percent is None or rating_percent < MIN_POSITIVE_RATE:
        return None

    image = str(product.get("product_main_image_url", "") or "")
    if not allowed_image(image):
        return None

    product_id = str(product.get("product_id", "") or "")
    title = " ".join(str(product.get("product_title", "") or "").split())
    product_url = str(product.get("product_detail_url", "") or "")
    affiliate_url = str(product.get("promotion_link", "") or "")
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
        "commission_rate": str(product.get("commission_rate", "") or ""),
        "coupon_code": None,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def select_offer(posted_ids: set[str]) -> dict | None:
    candidates = []
    errors = []
    for query in QUERIES:
        try:
            response = llamar_api_aliexpress(query, MAX_PER_QUERY)
            resp_key = "aliexpress_affiliate_product_query_response"
            if resp_key in response:
                resp_result = response[resp_key].get("resp_result", {})
                result = resp_result.get("result", {})
                products = result.get("products", {}).get("product", [])
                if isinstance(products, dict):
                    products = [products]
                for product in products:
                    candidate = candidate_from(product)
                    if candidate and candidate["product_id"] not in posted_ids:
                        candidate["query"] = query
                        candidates.append(candidate)
            elif "error_response" in response:
                err = response["error_response"]
                errors.append(f"{query} (Code {err.get('code')}: {err.get('msg')})")
        except Exception as exc:
            errors.append(f"{query} ({type(exc).__name__}: {str(exc)})")

    if not candidates:
        if errors:
            print("Errores detallados en consultas a AliExpress:", file=sys.stderr)
            for err in errors:
                print(f" - {err}", file=sys.stderr)
        return None

    candidates.sort(
        key=lambda p: (p["discount_percent"], p["recent_sales"], Decimal(p["positive_rate_percent"])),
        reverse=True,
    )
    return candidates[0]


def ensure_affiliate_link(offer: dict) -> None:
    link = offer.get("affiliate_url", "")
    host = (urlparse(link).hostname or '').lower()
    if urlparse(link).scheme == 'https' and host == 's.click.aliexpress.com':
        return
    tracking_id = required_env("ALIEXPRESS_TRACKING_ID")
    if "s.click.aliexpress.com" not in link:
        encoded_url = urllib.parse.quote(offer["product_url"], safe="")
        offer["affiliate_url"] = f"https://s.click.aliexpress.com/e/_c37engKp?bz={tracking_id}&dp={encoded_url}"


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
    # One-shot, explicit handoff to enrich the battery guide. When the request
    # marker exists this path runs only the scoped image updater, stages only
    # the battery page plus marker removal, and exits before any Telegram work.
    image_request = DATA_DIR / "battery_images_request.json"
    if image_request.is_file():
        updater = ROOT / "scripts" / "refresh_battery_images.py"
        subprocess.run([sys.executable, str(updater)], cwd=ROOT, check=True)
        image_request.unlink()
        subprocess.run(["git", "add", "--", "pilas-baterias.html"], cwd=ROOT, check=True)
        subprocess.run(["git", "add", "-u", "--", "data/aliexpress/battery_images_request.json"], cwd=ROOT, check=True)
        print("One-shot battery images refreshed; skipped deal selection and Telegram publication.")
        return 0

    required_env("ALIEXPRESS_APP_KEY")
    required_env("ALIEXPRESS_APP_SECRET")
    required_env("ALIEXPRESS_TRACKING_ID")

    posted_ids = read_posted()
    offer = select_offer(set(posted_ids))
    if offer is None:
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
    ensure_affiliate_link(offer)
    offer.pop("query", None)

    if os.getenv("PUBLISH_TO_TELEGRAM", "false").strip().lower() not in {"1", "true", "yes"}:
        print("PRUEBA SIN PUBLICAR:")
        print(json.dumps(offer, ensure_ascii=False, indent=2))
        return 0

    publish_photo(offer)
    posted_ids.append(offer["product_id"])
    save_json(offer, posted_ids)
    print(f"Publicado producto {offer['product_id']} con descuento calculado del {offer['discount_percent']}%.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {str(exc)}", file=sys.stderr)
        raise SystemExit(1)
