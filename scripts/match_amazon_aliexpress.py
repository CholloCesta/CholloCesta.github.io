#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de automatización para CholloCesta:
Cruza los productos de Amazon (de data/productos_paapi.json) con la API de AliExpress Portals
(aliexpress.affiliate.product.query) para detectar equivalencias y generar data/equivalencias_aliexpress.json.
Seguridad: El App Secret se lee exclusivamente de la variable de entorno ALIEXPRESS_APP_SECRET.
"""

import os
import json
import hmac
import hashlib
import time
import urllib.parse
import urllib.request
import re

APP_KEY = os.getenv("ALIEXPRESS_APP_KEY", "563626")
APP_SECRET = os.getenv("ALIEXPRESS_APP_SECRET")
TRACKING_ID = os.getenv("ALIEXPRESS_TRACKING_ID", "chollocesta")
PARTNER_ID = "iop-sdk-python-20220609"

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAAPI_PATH = os.path.join(REPO_DIR, "data", "productos_paapi.json")
EQUIVALENCIAS_PATH = os.path.join(REPO_DIR, "data", "equivalencias_aliexpress.json")

def generar_firma(params: dict, app_secret: str) -> str:
    ordenados = sorted(params.items())
    cadena = "".join(f"{k}{v}" for k, v in ordenados)
    firma = hmac.new(
        app_secret.encode("utf-8"),
        cadena.encode("utf-8"),
        hashlib.sha256
    ).hexdigest().upper()
    return firma

def limpiar_keywords(nombre: str) -> str:
    clean = re.sub(r'[🔥📉⭐⚡️💰€\d,\.\-\(\)]+', ' ', nombre)
    words = [w for w in clean.split() if len(w) > 2]
    return " ".join(words[:4])

def consultar_aliexpress(keywords):
    if not APP_SECRET:
        print("⚠️ ALIEXPRESS_APP_SECRET no está definido. Omitiendo consulta real.")
        return None

    url_base = "https://api-sg.aliexpress.com/sync"
    timestamp_ms = str(int(time.time() * 1000))

    params = {
        "app_key": APP_KEY,
        "format": "json",
        "keywords": keywords,
        "method": "aliexpress.affiliate.product.query",
        "page_no": "1",
        "page_size": "1",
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

    try:
        datos_codificados = urllib.parse.urlencode(params).encode("utf-8")
        req = urllib.request.Request(url_base, data=datos_codificados, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            resp_key = "aliexpress_affiliate_product_query_response"
            if resp_key in data:
                products = data[resp_key].get("resp_result", {}).get("result", {}).get("products", {}).get("product", [])
                if isinstance(products, dict):
                    products = [products]
                if products:
                    p = products[0]
                    return {
                        "title": p.get("product_title", ""),
                        "price": f"{p.get('target_sale_price', '')} €",
                        "original_price": f"{p.get('target_original_price', '')} €",
                        "image_url": p.get("product_main_image_url", ""),
                        "affiliate_url": p.get("promotion_link", p.get("product_detail_url", ""))
                    }
    except Exception as e:
        print(f"Error API para keywords '{keywords}': {e}")
    return None

def main():
    if not os.path.exists(PAAPI_PATH):
        print(f"No se encontró {PAAPI_PATH}")
        return

    with open(PAAPI_PATH, "r", encoding="utf-8") as f:
        paapi_data = json.load(f)

    equivalencias = {}
    matched_count = 0
    total_checked = 0

    for page, products in paapi_data.items():
        equivalencias[page] = {}
        for prod in products:
            asin = prod.get("asin")
            nombre = prod.get("nombre")
            if not asin or not nombre:
                continue
            
            total_checked += 1
            keywords = limpiar_keywords(nombre)
            print(f"[{total_checked}] Buscando equivalencia en AliExpress para: {keywords} (ASIN: {asin})")
            
            match = consultar_aliexpress(keywords)
            if match:
                equivalencias[page][asin] = match
                matched_count += 1
                print(f"  -> ¡Coincidencia encontrada! {match['title']} ({match['price']})")
            else:
                equivalencias[page][asin] = None

            time.sleep(0.3)

    os.makedirs(os.path.dirname(EQUIVALENCIAS_PATH), exist_ok=True)
    with open(EQUIVALENCIAS_PATH, "w", encoding="utf-8") as f:
        json.dump(equivalencias, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Proceso completado. Verificados {total_checked} productos. Coincidencias encontradas: {matched_count}. Guardado en {EQUIVALENCIAS_PATH}")

if __name__ == "__main__":
    main()
