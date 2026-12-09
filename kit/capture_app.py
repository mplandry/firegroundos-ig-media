"""Capture screens from the REAL FiregroundOS app's demo department (fake data).

Usage: python3 capture_app.py "<demo link from Michael>" <library_dir>

The demo link is Michael's personal trial link (https://demo.firegroundos.com/app?trial=...).
Never print it, post it, or put it in captions/files that get published.
Requires the network to reach demo.firegroundos.com and the two Supabase hosts the app calls.
Saves PNGs named app_<view>_<YYYYMMDD>.png (2732x2048, iPad-landscape @2x) into library_dir.
Views: home (incident list), board, accountability, dispatch, mobile (deputy), reports, panel.
After capture, LOOK at every file (Read tool) and delete any that show an error, a sign-in page,
the trial-request screen, or a real department / real person name.
"""
import asyncio, sys, os, re, datetime
from playwright.async_api import async_playwright

LINK, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
STAMP = datetime.date.today().strftime("%Y%m%d")

async def snap(pg, name):
    await pg.wait_for_timeout(2500)
    path = f"{OUT}/app_{name}_{STAMP}.png"
    await pg.screenshot(path=path)
    print("saved", os.path.basename(path))

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 1366, "height": 1024}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.goto(LINK, wait_until="networkidle", timeout=60000)
        await pg.wait_for_timeout(4000)
        await snap(pg, "home")
        base = re.match(r"https?://[^/]+", pg.url).group(0)
        # find an incident id from any link/route on the page
        hrefs = await pg.evaluate("Array.from(document.querySelectorAll('a[href]')).map(a=>a.getAttribute('href'))")
        inc = next((m.group(1) for h in hrefs if h for m in [re.search(r"/incident/([^/?#]+)", h)] if m), None)
        if not inc:
            # try clicking the first incident-looking card
            for txt in ["Open", "View", "Resume", "Active"]:
                try:
                    await pg.get_by_text(txt, exact=False).first.click(timeout=3000)
                    await pg.wait_for_timeout(3000)
                    m = re.search(r"/incident/([^/?#]+)", pg.url)
                    if m:
                        inc = m.group(1); break
                except Exception:
                    pass
        if not inc:
            print("NO_INCIDENT_FOUND: only the home screen was captured; look at it and capture by hand if needed")
            await b.close(); return
        for sub, name in [("", "board"), ("/accountability", "accountability"), ("/dispatch", "dispatch"),
                          ("/mobile", "mobile"), ("/reports", "reports"), ("/panel", "panel")]:
            try:
                await pg.goto(f"{base}/incident/{inc}{sub}", wait_until="networkidle", timeout=45000)
                await snap(pg, name)
            except Exception as e:
                print("fail", name, str(e)[:120])
        await b.close()

asyncio.run(main())
