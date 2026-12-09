#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, json, requests

RUTA_JSON = "data/cupones_aliexpress.json"
DEFAULT_TOKEN = "8776194715:AAEZjDE_B0oJ7D-vpZL0Q7JQ2eQsKuYQ4BA"

def enviar_telegram():
    token = os.getenv("TELEGRAM_BOT_TOKEN", DEFAULT_TOKEN)
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "@CholloCesta")
    if not os.path.exists(RUTA_JSON):
        print("⚠️ No se encontró el archivo de cupones.")
        return

    with open(RUTA_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    hoy = data.get("cupones_hoy", [])
    espana = data.get("cupones_espana", [])

    texto = "<b>🎟️ ¡Nuevos Cupones AliExpress de Hoy en CholloCesta!</b>\n\n"
    texto += "Aprovecha los códigos verificados en euros (€) para España:\n\n"

    texto += "<b>🔥 Cupones de Hoy:</b>\n"
    for c in hoy[:3]:
        texto += f"• <code>{c['code']}</code>: <b>{c['discount']}</b> ({c['conditions'][:50]}...)\n"

    texto += "\n<b>🇪🇸 Envío desde España / Almacén Local:</b>\n"
    for c in espana[:2]:
        texto += f"• <code>{c['code']}</code>: <b>{c['discount']}</b> ({c['conditions'][:50]}...)\n"

    texto += "\n🔗 <b>Copia los códigos y úsalos aquí:</b>\n"
    texto += "👉 <a href=\"https://chollocesta.github.io/cupones.html\">Ver Todos los Cupones AliExpress</a>\n\n"
    texto += "📢 <i>Únete a nuestro canal para no perderte ni un chollo:</i> @CholloCesta"

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    resp = requests.post(url, json={"chat_id": chat_id, "text": texto, "parse_mode": "HTML"}, timeout=30)
    if resp.ok:
        print("✅ Resumen de cupones enviado con éxito a Telegram.")
    else:
        print(f"❌ Error al enviar a Telegram: {resp.status_code} - {resp.text}")

if __name__ == "__main__":
    enviar_telegram()
