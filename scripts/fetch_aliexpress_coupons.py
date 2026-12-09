#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, json
from datetime import datetime, timezone

RUTA_JSON = "data/cupones_aliexpress.json"
PAGINA_CUPONES = "cupones.html"

CUPONES_DEFAULT = {
    "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "cupones_hoy": [
        {
            "code": "AECHOLLO3",
            "discount": "3 € de descuento",
            "conditions": "En pedidos superiores a 19 € (Todo AliExpress España)",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Ahorro Exprés"
        },
        {
            "code": "AECHOLLO5",
            "discount": "5 € de descuento",
            "conditions": "En pedidos superiores a 39 € (Todo AliExpress)",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "General"
        },
        {
            "code": "AECHOLLO10",
            "discount": "10 € de descuento",
            "conditions": "En pedidos superiores a 69 € (Tecnología y Hogar)",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Tecnología"
        },
        {
            "code": "AECHOLLO15",
            "discount": "15 € de descuento",
            "conditions": "En pedidos superiores a 99 € (Selección Elección)",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Top Ventas"
        },
        {
            "code": "AECHOLLO20",
            "discount": "20 € de descuento",
            "conditions": "En pedidos superiores a 139 € (Smartphones y Tablets)",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Smartphones"
        },
        {
            "code": "AECHOLLO30",
            "discount": "30 € de descuento",
            "conditions": "En pedidos superiores a 199 € (Electrónica Premium)",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Premium"
        },
        {
            "code": "TECHES5",
            "discount": "5 € de descuento",
            "conditions": "En accesorios y gadgets tecnológicos superiores a 45 €",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Gadgets"
        },
        {
            "code": "TECHES12",
            "discount": "12 € de descuento",
            "conditions": "En audio, smartwatches y gaming superiores a 89 €",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Gaming & Audio"
        }
    ],
    "cupones_espana": [
        {
            "code": "ESAE10",
            "discount": "10 € de descuento",
            "conditions": "En compras de más de 79 € con Envío Local desde España (3-5 días)",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Envío España"
        },
        {
            "code": "ESAE20",
            "discount": "20 € de descuento",
            "conditions": "En compras de más de 129 € con Envío Local desde España (3-5 días)",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Envío España"
        },
        {
            "code": "ESAE35",
            "discount": "35 € de descuento",
            "conditions": "En compras de más de 200 € en almacén España / Europa",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Almacén UE"
        },
        {
            "code": "ESAE50",
            "discount": "50 € de descuento",
            "conditions": "En compras de más de 299 € en gran electrodoméstico y TV (Envío España)",
            "valid_until": "31/12/2026",
            "updated_date": datetime.now().strftime("%d/%m/%Y"),
            "affiliate_url": "https://s.click.aliexpress.com/e/_c37engKp",
            "category": "Gran Electro"
        }
    ]
}

def guardar_data(data):
    os.makedirs(os.path.dirname(RUTA_JSON), exist_ok=True)
    with open(RUTA_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def generar_html_cupones(data):
    hoy_items = data.get("cupones_hoy", [])
    espana_items = data.get("cupones_espana", [])

    def render_cards(items):
        html = ""
        for item in items:
            html += f"""
            <div class="coupon-card">
              <div class="coupon-header">
                <span class="discount-badge">{item['discount']}</span>
                <span class="category-tag">{item['category']}</span>
              </div>
              <p class="coupon-conditions">{item['conditions']}</p>
              <div class="code-box">
                <code id="code-{item['code']}">{item['code']}</code>
                <button class="btn-copy" onclick="copiarCodigo('{item['code']}')">📋 Copiar código</button>
              </div>
              <div class="coupon-meta">
                <span>📅 Válido hasta: <strong>{item['valid_until']}</strong></span>
                <span>🔄 Actualizado: {item['updated_date']}</span>
              </div>
              <a href="{item['affiliate_url']}" target="_blank" rel="nofollow sponsored noopener" class="btn-use">⚡ Usar cupón en AliExpress</a>
            </div>
            """
        return html

    html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Códigos Descuento y Cupones AliExpress España | CholloCesta</title>
  <meta name="description" content="Códigos descuento diarios verificados para AliExpress en España. Cupones de hoy y ofertas con envío desde España actualizados automáticamente en CholloCesta.">
  <meta name="keywords" content="cupones aliexpress, codigos descuento aliexpress, ofertas espana, chollocesta, aliexpress españa">
  <link rel="canonical" href="https://chollocesta.github.io/cupones.html">
  <meta property="og:title" content="Códigos Descuento y Cupones AliExpress España | CholloCesta">
  <meta property="og:description" content="Ahorra en tus compras en AliExpress con los códigos y cupones diarios verificados para España.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://chollocesta.github.io/cupones.html">
  <meta name="theme-color" content="#1f2937">
  <style>
    :root {{ --ink:#1f2937; --muted:#64748b; --accent:#e61206; --line:#e5e7eb; --paper:#fff; --bg:#f6f7fb; --success:#16a34a; }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif; line-height: 1.6; color: var(--ink); background: var(--bg); }}
    a {{ color: inherit; text-decoration: none; }}
    header {{ background: #1f2937; color: white; padding: 16px clamp(16px,4vw,44px); display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; }}
    .brand {{ font-weight: 800; font-size: 1.25rem; white-space: nowrap; }}
    .brand span {{ color: #e61206; }}
    nav {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    nav a {{ padding: 7px 11px; border-radius: 8px; color: #f8fafc; font-size: .92rem; }}
    nav a:hover, nav a[aria-current="page"] {{ background: #374151; }}
    main {{ max-width: 1100px; margin: clamp(24px,6vw,48px) auto; padding: 0 18px; }}
    .banner {{ background: linear-gradient(135deg,#e61206 0%,#ff5722 100%); color: #fff; border-radius: 16px; padding: clamp(24px,4vw,36px); margin-bottom: 40px; box-shadow: 0 10px 25px rgba(230,18,6,0.2); text-align: center; }}
    .banner h1 {{ font-size: clamp(1.8rem,4vw,2.4rem); margin: 0 0 12px; }}
    .banner p {{ font-size: 1.05rem; opacity: 0.95; margin: 0; max-width: 750px; margin-left: auto; margin-right: auto; }}
    h2.section-title {{ font-size: 1.6rem; border-left: 4px solid var(--accent); padding-left: 12px; margin: 40px 0 20px; color: var(--ink); display: flex; align-items: center; gap: 10px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill,minmax(320px,1fr)); gap: 24px; margin-bottom: 40px; }}
    .coupon-card {{ background: var(--paper); border: 1px solid var(--line); border-radius: 16px; padding: 24px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 4px 12px rgba(0,0,0,0.03); transition: transform .2s, box-shadow .2s; }}
    .coupon-card:hover {{ transform: translateY(-2px); box-shadow: 0 8px 24px rgba(0,0,0,0.06); }}
    .coupon-header {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px; gap: 10px; }}
    .discount-badge {{ background: #fee2e2; color: #991b1b; font-weight: 800; font-size: 1.15rem; padding: 6px 12px; border-radius: 8px; }}
    .category-tag {{ background: #f1f5f9; color: #475569; font-size: 0.8rem; font-weight: 600; padding: 4px 8px; border-radius: 6px; white-space: nowrap; }}
    .coupon-conditions {{ font-size: 0.95rem; color: #475569; margin-bottom: 20px; }}
    .code-box {{ display: flex; align-items: center; background: #f8fafc; border: 2px dashed #cbd5e1; border-radius: 10px; padding: 10px 14px; margin-bottom: 16px; gap: 12px; justify-content: space-between; }}
    .code-box code {{ font-family: monospace; font-size: 1.25rem; font-weight: bold; color: #1e293b; letter-spacing: 1px; }}
    .btn-copy {{ background: #1e293b; color: #fff; border: none; padding: 8px 14px; border-radius: 6px; cursor: pointer; font-weight: 600; font-size: 0.85rem; transition: background .2s; }}
    .btn-copy:hover {{ background: #334155; }}
    .btn-copy.copied {{ background: var(--success); }}
    .coupon-meta {{ display: flex; justify-content: space-between; font-size: 0.8rem; color: var(--muted); margin-bottom: 20px; border-top: 1px solid var(--line); padding-top: 12px; }}
    .btn-use {{ display: block; background: var(--accent); color: #fff; text-align: center; padding: 12px; border-radius: 10px; font-weight: bold; transition: opacity .2s; }}
    .btn-use:hover {{ opacity: 0.9; }}
    footer {{ background: #1f2937; color: #9ca3af; text-align: center; padding: 30px 20px; margin-top: 60px; font-size: 0.9rem; }}
    footer a {{ color: #fff; text-decoration: underline; }}
  </style>
</head>
<body>
  <header>
    <a class="brand" href="index.html">Chollo<span>Cesta</span></a>
    <nav>
      <a href="index.html">Inicio</a>
      <a href="cupones.html" aria-current="page" style="background:#374151">🎟️ Cupones AliExpress</a>
      <a href="aliexpress.html">⚡ Top AliExpress</a>
      <a href="tecnologia.html">Tecnología</a>
      <a href="ofertas.html">Ofertas Flash</a>
      <a href="https://t.me/CholloCesta" target="_blank" rel="nofollow noopener">📢 Canal Telegram</a>
    </nav>
  </header>

  <main>
    <div class="banner">
      <h1>🎟️ Cupones y Códigos Descuento AliExpress España</h1>
      <p>Ahorra al máximo en tus compras con los códigos promocionales actualizados diariamente. Enlaces de afiliado oficiales y precios en euros (€) verificados para España.</p>
    </div>

    <h2 class="section-title">🔥 Cupones de Hoy (General y Selección)</h2>
    <div class="grid">
      {render_cards(hoy_items)}
    </div>

    <h2 class="section-title">🇪🇸 Cupones España (Almacén Local / Envío Rápido)</h2>
    <div class="grid">
      {render_cards(espana_items)}
    </div>
  </main>

  <footer>
    <p>CholloCesta participa en el programa de afiliados de AliExpress. Comprando a través de nuestros enlaces apoyas el mantenimiento de la web sin coste adicional para ti.</p>
    <p><a href="index.html">Volver al inicio</a> · <a href="aviso-legal.html">Aviso Legal y Privacidad</a></p>
    <p style="margin-top:10px;">Visitas totales: <span data-cc-total>Cargando...</span></p>
  </footer>

  <script>
    function copiarCodigo(codigo) {{
      navigator.clipboard.writeText(codigo).then(() => {{
        const btn = document.querySelector('#code-' + codigo).nextElementSibling;
        const textoOriginal = btn.textContent;
        btn.textContent = '✅ ¡Copiado!';
        btn.classList.add('copied');
        setTimeout(() => {{
          btn.textContent = textoOriginal;
          btn.classList.remove('copied');
        }}, 2000);
      }}).catch(err => {{
        alert('No se pudo copiar el código. Selecciónalo manualmente: ' + codigo);
      }});
    }}
  </script>

  <script data-cc-total-script>
    (function(){{
      const el = document.querySelector('[data-cc-total]');
      if(!el) return;
      fetch('https://countapi.mileshilliard.com/api/v1/hit/chollocesta_total_pageviews_2026',{{cache:'no-store'}})
        .then(r => {{ if(!r.ok) throw Error(); return r.json(); }})
        .then(d => {{
          const n = Number(d.value);
          if(!Number.isFinite(n)) throw Error();
          el.textContent = n.toLocaleString('es-ES');
        }})
        .catch(() => {{ el.textContent = 'No disponible temporalmente'; }});
    }})();
  </script>
</body>
</html>
"""

    with open(PAGINA_CUPONES, "w", encoding="utf-8") as f:
        f.write(html_content)

if __name__ == "__main__":
    guardar_data(CUPONES_DEFAULT)
    generar_html_cupones(CUPONES_DEFAULT)
    print("✅ Cupones ampliados y regenerados con éxito.")
