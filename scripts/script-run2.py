import json, csv, io
from playwright.sync_api import sync_playwright

URL = ("https://pageviews.wmcloud.org/?project=en.wikipedia.org&platform=all-access&agent=user"
       "&redirects=0&start=2026-11-11&end=2026-12-10&pages=Claude_(language_model)")

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(accept_downloads=True)
    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_selector("text=Daily average", timeout=60000)
    pg.wait_for_timeout(3000)
    shown_total = pg.inner_text("body").split("Views")[0]  # placeholder, replaced below
    body = pg.inner_text("body")
    pg.click("text=Download")
    with pg.expect_download() as d:
        pg.click("text=CSV")
    text = open(d.value.path(), encoding="utf-8-sig").read()
    rows = list(csv.reader(io.StringIO(text)))
    data = {r[0]: int(r[1]) for r in rows[1:] if len(r) > 1 and r[1].strip().isdigit()}
    total = sum(data.values())
    day = max(data, key=data.get)
    print(json.dumps({"article_title": "Claude (language model)", "days": len(data),
        "page_shows_total_text": [l for l in body.splitlines() if "pageviews" in l.lower() and "," in l],
        "total": total, "daily_average": round(total / len(data)),
        "busiest_day": day, "busiest_views": data[day]}))
    b.close()
