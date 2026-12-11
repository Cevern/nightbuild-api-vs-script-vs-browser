import json, re, csv, io
from playwright.sync_api import sync_playwright

URL = ("https://pageviews.wmcloud.org/?project=en.wikipedia.org&platform=all-access&agent=user"
       "&redirects=0&start=2026-11-11&end=2026-12-10&pages=Claude_(AI)")

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1400, "height": 1000})
    # confirm the article title on the normal Wikipedia page (old name redirects here)
    pg.goto("https://en.wikipedia.org/wiki/Claude_(language_model)")
    title = pg.inner_text("#firstHeading")
    pg.goto(URL)
    pg.wait_for_function("document.body.innerText.includes('Daily average')", timeout=60000)
    pg.wait_for_timeout(4000)
    body = pg.inner_text("body")
    page_total = int(re.search(r"Views\s*\n([\d,]+)", body).group(1).replace(",", ""))
    page_avg = int(re.search(r"Daily average\s*\n([\d,]+)", body).group(1).replace(",", ""))
    # chart's own CSV export (generated in the page from the displayed chart)
    pg.get_by_text("Download", exact=True).first.click()
    with pg.expect_download() as d:
        pg.get_by_text("CSV", exact=True).first.click()
    rows = list(csv.reader(io.StringIO(open(d.value.path(), encoding="utf-8").read())))
    data = [(r[0], int(r[1])) for r in rows[1:] if r and r[1].strip().isdigit()]
    total = sum(v for _, v in data)
    day, views = max(data, key=lambda x: x[1])
    print(json.dumps({"article_title": title, "days": len(data), "first": data[0][0], "last": data[-1][0],
                      "total": total, "page_total": page_total, "daily_average": round(total/len(data)),
                      "page_daily_average": page_avg, "busiest_day": day, "busiest_views": views}))
    b.close()
