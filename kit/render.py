"""FiregroundOS Instagram renderer.

Usage: python3 render.py spec.json shots_dir out_dir

spec.json:
{
  "story":   {"kicker": "...", "headline": "...", "sub": "...", "shot": "app_accountability_20261209.png", "crop": "full" | [x,y,w,h], "cta": "..."},
  "feed": {
    "type": "reel" | "carousel" | "photo",
    # reel:     "frames": [{"shot":..,"crop":..,"word":"BIG WORD"}, ... 5 frames] (0.6 s each => 3.0 s)
    # voiced:   "audio": "audio/2026-12-13.mp3" (path inside shots_dir, Michael's ElevenLabs file),
    #           "frames": [{"shot":..,"crop":..,"word":"on-screen text","weight":1}, ...]  (6-12 frames;
    #           the audio length is split across frames by weight; reel length = audio length)
    # carousel: "slides": [{"kind":"cover","kicker":..,"headline":..,"sub":..},
    #                      {"kind":"shot","kicker":..,"title":..,"body":..,"shot":..,"crop":..},
    #                      {"kind":"text","kicker":..,"headline":..,"body":..},
    #                      {"kind":"cta","headline":..,"sub":..}]   (2-10 slides)
    # photo:    {"kind":"stat"|"quote"|"shot", "kicker":..,"headline":..,"sub":..,"shot":..,"crop":..}
    "caption": "..."
  }
}
Outputs in out_dir: story.jpg, and reel.mp4 + reel_cover.jpg | slide_01.jpg.. | photo.jpg
shot = a file in the screenshot library (real app screens only); crop = "full" or [x,y,w,h] fractions.
"""
import asyncio, base64, json, os, subprocess, sys, html
from pathlib import Path
from PIL import Image

KIT = Path(__file__).resolve().parent
FONTS = KIT / "fonts"

# Crops: "full", or [x, y, w, h] as FRACTIONS (0-1) of the source screenshot.
# Prefer narrow/tall regions (about half the screen width or less) so text stays readable on a phone.
CROPS = {"full": [0, 0, 1, 1]}

def font_face():
    faces = []
    for fam, files in {
        "BarlowC": [("barlow-condensed-latin-600-normal.woff2", 600), ("barlow-condensed-latin-700-normal.woff2", 700), ("barlow-condensed-latin-800-normal.woff2", 800)],
        "Inter": [("inter-latin-400-normal.woff2", 400), ("inter-latin-600-normal.woff2", 600), ("inter-latin-800-normal.woff2", 800)],
        "JBM": [("jetbrains-mono-latin-500-normal.woff2", 500), ("jetbrains-mono-latin-700-normal.woff2", 700)],
    }.items():
        for f, w in files:
            p = FONTS / f
            if p.exists():
                faces.append(f"@font-face{{font-family:{fam};font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(p.read_bytes()).decode()}) format('woff2');}}")
    return "\n".join(faces)

LOGO = """<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><path d="M50 22 L74 36 L74 64 L50 78 L26 64 L26 36 Z" stroke="#ff4438" stroke-width="3" fill="none"/><path d="M50 71 Q43 64 43 56 Q43 50 47 45 Q47 51 50 49 Q54 42 52 33 Q60 40 62 50 Q64 59 58 66 Q55 58 50 61 Q50 66 50 71 Z" fill="#ff4438"/></svg>"""

BASE_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:%(w)dpx;height:%(h)dpx;background:#0a0e14;color:#eef2f8;font-family:Inter,sans-serif;overflow:hidden;position:relative}
.bg{position:absolute;inset:0;background:radial-gradient(ellipse 80%% 55%% at 50%% 105%%,rgba(255,68,56,.22),transparent 70%%),radial-gradient(ellipse 60%% 40%% at 100%% 0%%,rgba(61,155,255,.08),transparent 70%%)}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(36,48,68,.35) 1px,transparent 1px),linear-gradient(90deg,rgba(36,48,68,.35) 1px,transparent 1px);background-size:54px 54px;mask-image:linear-gradient(180deg,transparent,#000 30%%,#000 70%%,transparent)}
.ghost{position:absolute;width:%(gw)dpx;right:-%(go)dpx;bottom:-%(go)dpx;opacity:.06}
.brand{position:absolute;left:64px;top:%(bt)dpx;display:flex;align-items:center;gap:14px;font:800 34px Inter;letter-spacing:-.5px}
.brand svg{width:52px;height:52px}.brand b{color:#ff4438}
.handle{position:absolute;left:64px;bottom:%(hb)dpx;font:500 24px JBM;color:#5d6d85;letter-spacing:3px}
.kicker{display:inline-block;font:700 26px JBM;letter-spacing:5px;text-transform:uppercase;color:#ffb020;border:2px solid rgba(255,176,32,.5);background:rgba(255,176,32,.08);padding:10px 18px;border-radius:8px}
.kicker.red{color:#ff4438;border-color:rgba(255,68,56,.55);background:rgba(255,68,56,.1)}
.h{font-family:BarlowC;font-weight:800;text-transform:uppercase;line-height:.92;letter-spacing:.5px}
.h em{font-style:normal;color:#ff4438}
.sub{font:400 34px/1.35 Inter;color:#9fb0c7}
.shot{border-radius:22px;overflow:hidden;border:2px solid #243044;box-shadow:0 30px 80px rgba(0,0,0,.65),0 0 0 10px #10151f,0 0 0 12px #243044}
.shot img{display:block;width:100%%}
.cta{display:inline-flex;align-items:center;gap:14px;background:#ff4438;color:#fff;font:800 34px Inter;padding:22px 34px;border-radius:14px}
.pill{font:500 24px JBM;color:#5d6d85;letter-spacing:2px}
.stack{position:absolute;left:64px;right:64px;display:flex;flex-direction:column}
.slot{flex:1;min-height:0;display:flex;align-items:flex-start;justify-content:center;margin-top:48px}
.slot .shot{max-height:100%%;display:flex}
.slot .shot img{max-height:100%%;width:auto;max-width:100%%;object-fit:contain}
"""

def esc(t):
    t = html.escape(t or "")
    # *word* -> red emphasis
    out, on = "", False
    for part in t.split("*"):
        out += (("<em>" if on else "") + part + ("</em>" if on else ""))
        on = not on
    return out.replace("\n", "<br>")

def crop_img(shots, shot, crop, out_png):
    """shot = filename in the library (with or without extension). Only REAL app screenshots belong there."""
    p = Path(shots) / shot
    if not p.exists():
        for ext in (".png", ".jpg", ".jpeg", ".PNG", ".JPG", ".jpeg"):
            if (Path(shots) / (shot + ext)).exists():
                p = Path(shots) / (shot + ext); break
    src = Image.open(p).convert("RGB")
    box = CROPS[crop] if isinstance(crop, str) else (crop or CROPS["full"])
    x, y, w, h = box
    W, H = src.size
    src.crop((round(x * W), round(y * H), round((x + w) * W), round((y + h) * H))).save(out_png)
    return out_png

def data_uri(p):
    return "data:image/png;base64," + base64.b64encode(Path(p).read_bytes()).decode()

def page(w, h, body, extra_css=""):
    css = BASE_CSS % dict(w=w, h=h, gw=int(w * .9), go=int(w * .22), bt=72 if h > 1400 else 56, hb=64 if h > 1400 else 48)
    return f"<html><head><style>{font_face()}{css}{extra_css}</style></head><body><div class=bg></div><div class=grid></div><div class=ghost>{LOGO}</div>{body}</body></html>"

BRAND = f"<div class=brand>{LOGO}<span>Fireground<b>OS</b></span></div><div class=handle>@FIREGROUNDOS</div>"

def story_html(s, shots, tmp):
    shot = ""
    if s.get("shot"):
        p = crop_img(shots, s["shot"], s.get("crop"), f"{tmp}/story_crop.png")
        shot = f"<div class=slot><div class=shot><img src='{data_uri(p)}'></div></div>"
    body = f"""{BRAND}
    <div class=stack style="top:220px;bottom:290px;{'' if shot else 'justify-content:center'}">
      <div><span class="kicker {'red' if s.get('red') else ''}">{esc(s.get('kicker',''))}</span></div>
      <div class=h style="font-size:{s.get('size',140)}px;margin-top:34px">{esc(s['headline'])}</div>
      <div class=sub style="margin-top:26px">{esc(s.get('sub',''))}</div>
      {shot}
    </div>
    <div style="position:absolute;left:64px;bottom:140px"><span class=cta>{esc(s.get('cta','Free 5-day trial · link in bio'))}</span></div>"""
    return page(1080, 1920, body)

def slide_html(sl, shots, tmp, idx, total):
    k, body = sl["kind"], ""
    counter = f"<div class=pill style='position:absolute;right:64px;top:70px'>{idx:02d} / {total:02d}</div>"
    if k == "cover":
        body = f"""<div style="position:absolute;left:64px;right:64px;top:250px">
          <span class="kicker {'red' if sl.get('red') else ''}">{esc(sl.get('kicker',''))}</span>
          <div class=h style="font-size:{sl.get('size',170)}px;margin-top:40px">{esc(sl['headline'])}</div>
          <div class=sub style="margin-top:34px;font-size:38px">{esc(sl.get('sub',''))}</div></div>
          <div class=pill style="position:absolute;right:64px;bottom:52px;color:#9fb0c7">SWIPE →</div>"""
    elif k == "shot":
        p = crop_img(shots, sl["shot"], sl.get("crop"), f"{tmp}/slide{idx}.png")
        body = f"""<div class=stack style="top:160px;bottom:120px">
          <div><span class="kicker {'red' if sl.get('red') else ''}">{esc(sl.get('kicker',''))}</span></div>
          <div class=h style="font-size:{sl.get('size',96)}px;margin-top:28px">{esc(sl.get('title',''))}</div>
          <div class=sub style="margin-top:20px;font-size:32px">{esc(sl.get('body',''))}</div>
          <div class=slot style="margin-top:40px"><div class=shot><img src='{data_uri(p)}'></div></div></div>"""
    elif k == "text":
        body = f"""<div style="position:absolute;left:64px;right:64px;top:260px">
          <span class="kicker {'red' if sl.get('red') else ''}">{esc(sl.get('kicker',''))}</span>
          <div class=h style="font-size:{sl.get('size',120)}px;margin-top:36px">{esc(sl['headline'])}</div>
          <div class=sub style="margin-top:34px">{esc(sl.get('body',''))}</div></div>"""
    elif k == "cta":
        body = f"""<div style="position:absolute;left:64px;right:64px;top:300px">
          <div class=h style="font-size:{sl.get('size',140)}px">{esc(sl.get('headline','See it *live*.'))}</div>
          <div class=sub style="margin-top:34px">{esc(sl.get('sub','Free 5-day trial. A simulated incident with fake data. Nothing to install.'))}</div>
          <div style="margin-top:60px"><span class=cta>Link in bio · firegroundos.com</span></div></div>"""
    return page(1080, 1350, BRAND + counter + body)

def reel_frame_html(fr, shots, tmp, i):
    shot = ""
    if fr.get("shot"):   # optional: text-only frames are fine (no screenshot = no fake UI)
        p = crop_img(shots, fr["shot"], fr.get("crop"), f"{tmp}/reel{i}.png")
        shot = f"<div class=slot style='align-items:center'><div class=shot><img src='{data_uri(p)}'></div></div>"
    body = f"""{BRAND}
    <div class=stack style="top:230px;bottom:170px;{'' if shot else 'justify-content:center'}">
      <div class=h style="font-size:{fr.get('size',150 if shot else 200)}px">{esc(fr.get('word',''))}</div>
      {shot}
    </div>"""
    return page(1080, 1920, body)

def photo_html(ph, shots, tmp):
    if ph.get("kind") == "shot":
        return slide_html(dict(ph, kind="shot", title=ph.get("headline")), shots, tmp, 1, 1).replace("01 / 01", "")
    body = f"""{BRAND}<div style="position:absolute;left:64px;right:64px;top:300px">
      <span class="kicker {'red' if ph.get('red') else ''}">{esc(ph.get('kicker',''))}</span>
      <div class=h style="font-size:{ph.get('size',190 if ph.get('kind')=='stat' else 130)}px;margin-top:40px">{esc(ph['headline'])}</div>
      <div class=sub style="margin-top:36px;font-size:38px">{esc(ph.get('sub',''))}</div></div>"""
    return page(1080, 1350, body)

async def shoot(pw, htmls):
    b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for h, w, hh, out in htmls:
        pg = await b.new_page(viewport={"width": w, "height": hh})
        await pg.set_content(h, wait_until="load")
        await pg.evaluate("document.fonts.ready")
        await pg.wait_for_timeout(200)
        png = out.replace(".jpg", ".png")
        await pg.screenshot(path=png)
        Image.open(png).convert("RGB").save(out, "JPEG", quality=92)
        os.remove(png)
        await pg.close()
    await b.close()

def make_reel(frames, out_dir):
    # 0.6 s per clip with a slow push-in, 30 fps, silent AAC track (Instagram needs >= 3 s)
    inputs, filters = [], []
    for i, f in enumerate(frames):
        inputs += ["-loop", "1", "-t", "0.6", "-i", f]
        filters.append(f"[{i}:v]scale=1188:2112,zoompan=z='min(1+0.0035*on,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=18:s=1080x1920:fps=30,trim=duration=0.6,setpts=PTS-STARTPTS[v{i}]")
    n = len(frames)
    fc = ";".join(filters) + ";" + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,format=yuv420p[v]"
    cmd = ["ffmpeg", "-y", *inputs, "-f", "lavfi", "-t", str(0.6 * n), "-i", "anullsrc=r=44100:cl=stereo",
           "-filter_complex", fc, "-map", "[v]", "-map", f"{n}:a", "-c:v", "libx264", "-profile:v", "high",
           "-r", "30", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(out_dir / "reel.mp4")]
    subprocess.run(cmd, check=True, capture_output=True)

def audio_seconds(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       check=True, capture_output=True, text=True)
    return float(r.stdout.strip())

def make_voiced_reel(frames, weights, audio, out_dir):
    total = audio_seconds(audio) + 0.4          # small tail so the voice isn't clipped
    if not 3 <= total <= 90:
        raise SystemExit(f"audio is {total:.1f}s; voiced reels should be 3-90 s")
    durs = [total * w / sum(weights) for w in weights]
    inputs, filters = [], []
    for i, (f, d) in enumerate(zip(frames, durs)):
        n = max(1, round(d * 30))
        inputs += ["-loop", "1", "-t", f"{d:.3f}", "-i", f]
        filters.append(f"[{i}:v]scale=1188:2112,zoompan=z='min(1+0.0008*on,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30,trim=duration={d:.3f},setpts=PTS-STARTPTS[v{i}]")
    k = len(frames)
    fc = ";".join(filters) + ";" + "".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,format=yuv420p[v]"
    cmd = ["ffmpeg", "-y", *inputs, "-i", str(audio), "-filter_complex", fc + f";[{k}:a]apad,atrim=0:{total:.3f}[a]",
           "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-r", "30",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_dir / "reel.mp4")]
    subprocess.run(cmd, check=True, capture_output=True)

async def main(spec_path, shots, out):
    spec = json.loads(Path(spec_path).read_text())
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    tmp = out / "_tmp"; tmp.mkdir(exist_ok=True)
    jobs = []
    if spec.get("story"):
        jobs.append((story_html(spec["story"], shots, tmp), 1080, 1920, str(out / "story.jpg")))
    feed = spec.get("feed") or {}
    t = feed.get("type")
    if t == "carousel":
        sl = feed["slides"]
        for i, s in enumerate(sl, 1):
            jobs.append((slide_html(s, shots, tmp, i, len(sl)), 1080, 1350, str(out / f"slide_{i:02d}.jpg")))
    elif t == "photo":
        jobs.append((photo_html(feed, shots, tmp), 1080, 1350, str(out / "photo.jpg")))
    elif t in ("reel", "voiced"):
        for i, fr in enumerate(feed["frames"]):
            jobs.append((reel_frame_html(fr, shots, tmp, i), 1080, 1920, str(tmp / f"frame_{i}.jpg")))
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        await shoot(pw, jobs)
    if t == "reel":
        frames = [str(tmp / f"frame_{i}.jpg") for i in range(len(feed["frames"]))]
        make_reel(frames, out)
    if t == "voiced":
        frames = [str(tmp / f"frame_{i}.jpg") for i in range(len(feed["frames"]))]
        make_voiced_reel(frames, [fr.get("weight", 1) for fr in feed["frames"]], Path(shots) / feed["audio"], out)
    if t in ("reel", "voiced"):
        Image.open(frames[0]).save(out / "reel_cover.jpg", quality=92)
    if feed.get("caption"):
        (out / "caption.txt").write_text(feed["caption"])
    for f in sorted(out.iterdir()):
        if f.is_file():
            print(f.name, f.stat().st_size)

if __name__ == "__main__":
    asyncio.run(main(*sys.argv[1:4]))
