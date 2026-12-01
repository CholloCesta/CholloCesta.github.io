# Integración AliExpress — preparación

Esta integración está en preparación: **todavía no está instalado el workflow de GitHub Actions, no hay programación automática y no se publica nada**.

## Archivos
- `scripts/aliexpress_telegram.py`: búsqueda y selección de productos para ES/EUR, enlace afiliado y publicación mediante foto en Telegram.
- `snippets/aliexpress-deals.yml`: propuesta de flujo manual; hay que instalarlo en `.github/workflows/` con permisos adecuados. La opción de publicación viene desmarcada y el cron está comentado.
- `snippets/aliexpress-card.html`: tarjeta responsive para integrar más adelante; oculta ofertas con datos anteriores a 24 horas.

## Antes de activar
1. Obtener aprobación en AliExpress Portals y acceso Affiliate API.
2. Guardar como secretos de GitHub Actions `ALIEXPRESS_APP_KEY`, `ALIEXPRESS_APP_SECRET`, `ALIEXPRESS_TRACKING_ID` y `TELEGRAM_BOT_TOKEN`. El bot necesita permiso para publicar en @CholloCesta. No poner secretos en archivos.
3. Ejecutar manualmente el workflow con la casilla de publicación desmarcada. Revisar los datos devueltos, las condiciones comerciales, el producto, la variante y el enlace de afiliado. Probar primero con credenciales reales: este código no ha sido probado contra la API real.
4. Revisar condiciones vigentes del programa, permisos para usar imágenes y comunicar precios y descuentos, incluido el precio de referencia legalmente aplicable; la API puede no aportar el histórico necesario para afirmar un descuento conforme a la normativa de España.
5. Solo después de validar todo, integrar la tarjeta en la página y activar el cron. Para evitar duplicados, primero identificar y coordinar los flujos de Telegram existentes. El script y el cron de esta preparación no los modifican.

El wrapper `python-aliexpress-api` es de terceros y está fijado a la versión 3.1.0. Para evitar su valor predeterminado HTTP, el script fuerza el puerto HTTPS 443. El script no está conectado a la web hasta insertar la tarjeta en una página. La tarjeta se oculta ante datos ausentes, no válidos o de más de 24 horas.
