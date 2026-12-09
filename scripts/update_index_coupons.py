#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os

INDEX_FILE = "index.html"
with open(INDEX_FILE, "r", encoding="utf-8") as f:
    content = f.read()

nav_link = '<a href="cupones.html" style="background: #e61206; color: #fff; font-weight: bold; border-radius: 4px; padding: 2px 6px;">🎟️ Cupones</a>'
if 'cupones.html' not in content:
    if '<div class="nav-links">' in content:
        content = content.replace('<div class="nav-links">', f'<div class="nav-links">\n{nav_link}')

banner_cupones = """
<div style="background: linear-gradient(135deg, #e61206 0%, #ff5722 100%); color: #fff; padding: 25px; border-radius: 12px; margin: 25px auto; max-width: 1000px; text-align: center; box-shadow: 0 4px 15px rgba(230,18,6,0.3);">
  <h2 style="margin: 0 0 10px 0; font-size: 1.6rem;">🎟️ Códigos Descuento y Cupones AliExpress de Hoy</h2>
  <p style="margin: 0 0 15px 0; font-size: 1.05rem; opacity: 0.95;">Ahorra con códigos verificados en EUR para España y cupones de almacén local actualizados diariamente en CholloCesta.</p>
  <a href="cupones.html" style="background: #fff; color: #e61206; padding: 10px 20px; border-radius: 6px; text-decoration: none; font-weight: bold; display: inline-block;">Ver Cupones Activos y Copiar Códigos →</a>
</div>
"""

if 'cupones.html' in content and 'Códigos Descuento y Cupones AliExpress de Hoy' not in content:
    if '<header>' in content:
        parts = content.split('</header>', 1)
        content = parts[0] + '</header>\n' + banner_cupones + parts[1]

with open(INDEX_FILE, "w", encoding="utf-8") as f:
    f.write(content)
