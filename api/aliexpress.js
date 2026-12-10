// Signing proxy for the AliExpress Affiliate API.
// Deploy as a Vercel serverless function. Keep all secrets in environment
// variables, never in this file:
//   ALIEXPRESS_APP_KEY, ALIEXPRESS_APP_SECRET, PROXY_TOKEN
// Optional: ALIEXPRESS_TRACKING_ID (defaults to chollocesta)

const crypto = require("crypto");

function timestampShanghai() {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Shanghai",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  }).formatToParts(new Date());
  const get = (type) => parts.find((part) => part.type === type).value;
  return `${get("year")}-${get("month")}-${get("day")} ${get("hour")}:${get("minute")}:${get("second")}`;
}

function signTop(params, secret) {
  const base = Object.keys(params)
    .sort()
    .filter((key) => params[key] !== undefined && params[key] !== "")
    .map((key) => key + params[key])
    .join("");
  return crypto
    .createHash("md5")
    .update(secret + base + secret, "utf8")
    .digest("hex")
    .toUpperCase();
}

module.exports = async (req, res) => {
  const proxyToken = process.env.PROXY_TOKEN;
  const appKey = (process.env.ALIEXPRESS_APP_KEY || "").trim();
  const appSecret = (process.env.ALIEXPRESS_APP_SECRET || "").trim();
  if (!proxyToken || !appKey || !appSecret) {
    return res.status(500).json({ error: "proxy_not_configured" });
  }
  if (req.headers.authorization !== `Bearer ${proxyToken}`) {
    return res.status(401).json({ error: "unauthorized" });
  }

  const q = req.query || {};
  const params = {
    app_key: appKey,
    format: "json",
    method: "aliexpress.affiliate.hotproduct.query",
    sign_method: "md5",
    timestamp: timestampShanghai(),
    v: "2.0",
    tracking_id: process.env.ALIEXPRESS_TRACKING_ID || "chollocesta",
    target_currency: "EUR",
    target_language: "ES",
    ship_to_country: "ES",
    page_no: String(q.page_no || "1"),
    page_size: String(q.page_size || "20"),
  };
  if (q.keywords) params.keywords = String(q.keywords);
  if (q.category_ids) params.category_ids = String(q.category_ids);
  if (q.sort) params.sort = String(q.sort);

  params.sign = signTop(params, appSecret);

  let upstream;
  try {
    upstream = await fetch("https://api-sg.aliexpress.com/sync", {
      method: "POST",
      headers: { "content-type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams(params).toString(),
    });
  } catch (error) {
    return res.status(502).json({ error: "upstream_unreachable" });
  }
  const text = await upstream.text();
  res.status(upstream.status);
  res.setHeader("content-type", "application/json; charset=utf-8");
  return res.send(text);
};
