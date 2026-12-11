import json, re
from playwright.sync_api import sync_playwright

URL = ("https://pageviews.wmcloud.org/?project=en.wikipedia.org&platform=all-access&agent=user"
       "&redirects=0&start=2026-11-11&end=2026-12-10&pages=Claude_(language_model)")

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(accept_downloads=True)
    pg.goto(URL, wait_until="networkidle")
    pg.wait_for_selector("text=Daily average", timeout=60000)
    pg.wait_for_timeout(3000)
    body = pg.inner_text("body")
    total = int(re.search(r"Views\s+([\d,]+)", body).group(1).replace(",", ""))
    avg = int(re.search(r"Daily average\s+([\d,]+)", body).group(1).replace(",", ""))
    # daily values: use the page's own CSV download (generated client-side from the chart)
    pg.click("button:has-text('Download')")
    with pg.expect_download() as d:
        pg.get_by_role("option", name="CSV").click()
    path = d.value.path()
    csv = open(path, encoding="utf-8").read().strip().splitlines()
    rows = [l.split(",") for l in csv[1:]]
    daily = {r[0].strip('"'): int(r[1]) for r in rows}
    best = max(daily, key=daily.get)
    print(json.dumps({"article_title": "Claude (language model)", "total": total,
        "daily_average": avg, "busiest_day": best, "busiest_views": daily[best],
        "days": len(daily), "sum_daily": sum(daily.values())}))
    b.close()
