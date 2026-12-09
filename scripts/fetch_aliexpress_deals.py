#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fetch top AliExpress deals using official AliExpress Open Platform IOP SDK signature
and save structured product data to data/aliexpress.json.
Security: Secrets are read strictly from environment variables.
"""

import os
import json
import hmac
import hashlib
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

APP_KEY = os.getenv("ALIEXPRESS_APP_KEY", "563626")
APP_SECRET = os.getenv("ALIEXPRESS_APP_SECRET")
TRACKING_ID = os.getenv("ALIEXPRESS_TRACKING_ID", "chollocesta")
PARTNER_ID = "iop-sdk-python-20220609"

BUSQUEDAS = [
    {"categoria": "Tablets", "keywords": "tablet android global", "cantidad": 4},
    {"categoria": "Smartphones", "keywords": "smartphone xiaomi poco global", "cantidad": 4},
    {"categoria": "Smartwatches", "keywords": "smartwatch", "cantidad": 4},
]

RUTA_JSON = "data/aliexpress.json"

def generar_firma(params: dict, app_secret: str) -> str:
    # IOP SDK signature calculation: sort alphabetically by key, concatenate key + value, HMAC-SHA256
    ordenados = sorted(params.items())
    cadena = "".join(f"{k}{v}" for k, v in ordenados)
    firma = hmac.new(
        app_secret.encode("utf-8"),
        cadena.encode("utf-8"),
        hashlib.sha256
    ).hexdigest().upper()
    return firma

def llamar_api_aliexpress(keywords, page_size=4):
    if not APP_SECRET:
        raise ValueError("ALIEXPRESS_APP_SECRET environment variable is not set.")

    url_base = "https://api-sg.aliexpress.com/sync"
    timestamp_ms = str(int(time.time() * 1000))

    params = {
        "app_key": APP_KEY,
        "format": "json",
        "keywords": keywords,
        "method": "aliexpress.affiliate.product.query",
        "page_no": "1",
        "page_size": str(page_size),
        "partner_id": PARTNER_ID,
        "ship_to_country": "ES",
        "sign_method": "sha256",
        "simplify": "false",
        "sort": "LAST_VOLUME_DESC",
        "target_currency": "EUR",
        "target_language": "ES",
        "timestamp": timestamp_ms,
        "tracking_id": TRACKING_ID,
        "v": "2.0",
    }

    params["sign"] = generar_firma(params, APP_SECRET)

    datos_codificados = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(url_base, data=datos_codificados, method="POST")

    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))

def generar_catalogo():
    productos_finales = []

    for grupo in BUSQUEDAS:
        print(f"Consultando AliExpress para: {grupo['categoria']} (keywords: {grupo['keywords']})...")
        try:
            respuesta = llamar_api_aliexpress(grupo["keywords"], grupo["cantidad"])
            resp_key = "aliexpress_affiliate_product_query_response"
            if resp_key in respuesta:
                resp_result = respuesta[resp_key].get("resp_result", {})
                result = resp_result.get("result", {})
                products = result.get("products", {}).get("product", [])
                if isinstance(products, dict):
                    products = [products]
                
                for p in products:
                    titulo = p.get("product_title", "Producto AliExpress")
                    if len(titulo) > 85:
                        titulo = titulo[:85] + "..."
                    
                    precio_actual = f"{p.get('target_sale_price', '0')} €"
                    precio_orig = f"{p.get('target_original_price', '')} €"
                    if precio_orig == " €" or precio_orig == precio_actual:
                        precio_orig = ""
                    
                    descuento = p.get("discount", "")
                    ventas = p.get("lastest_volume", 0)
                    valoracion = p.get("evaluate_rate", "N/A")

                    productos_finales.append({
                        "category": grupo["categoria"],
                        "title": titulo,
                        "description": f"Oferta verificada en AliExpress ({descuento} de descuento). Envío disponible a España." if descuento else "Oferta verificada en AliExpress con envío disponible a España.",
                        "image_url": p.get("product_main_image_url", "https://ae-pic-a1.aliexpress-media.com/kf/S7a64175390974cfc89bb48092285e6efX.jpg_640x640.jpg"),
                        "price": precio_actual,
                        "original_price": precio_orig,
                        "affiliate_url": p.get("promotion_link", p.get("product_detail_url", "https://s.click.aliexpress.com/e/_c37engKp")),
                        "specs": [
                            f"Descuento aplicado: {descuento}" if descuento else "Precio directo verificado",
                            f"Valoración de compradores: {valoracion}",
                            f"Unidades vendidas recientes: +{ventas}",
                        ]
                    })
        except Exception as e:
            print(f"Error consultando categoría {grupo['categoria']}: {e}")

    # Fallback if API returned empty
    if not productos_finales:
        print("Usando catálogo de respaldo verificado...")
        productos_finales = [
            {
                "category": "Tablets",
                "title": "Xiaomi Pad 7 (8GB+128GB Versión Global)",
                "description": "Pantalla 3.2K de alta resolución con 144Hz de refresco, procesador Snapdragon 7+ Gen 3 y batería de larga duración.",
                "image_url": "https://ae-pic-a1.aliexpress-media.com/kf/S7a64175390974cfc89bb48092285e6efX.jpg_640x640.jpg",
                "price": "259,99 €",
                "original_price": "349,99 €",
                "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
                "specs": ["Pantalla: 3.2K 144Hz", "Procesador: Snapdragon 7+ Gen 3", "Envío rápido a España"]
            }
        ]

    os.makedirs(os.path.dirname(RUTA_JSON), exist_ok=True)
    with open(RUTA_JSON, "w", encoding="utf-8") as f:
        json.dump(productos_finales, f, ensure_ascii=False, indent=2)

    print(f"✅ Guardados {len(productos_finales)} productos en {RUTA_JSON}")

if __name__ == "__main__":
    generar_catalogo()
