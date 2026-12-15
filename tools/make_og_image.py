#!/usr/bin/env python3
"""Build assets/og-image.jpg (1200x630) via HTML + headless Chrome.
Sources: assets/icon-512.png and assets/shot-now-playing.webp in this repo.
Colours: bg #0A1428, brand blue #2F68C0 / #5AA2EC, aluminium #CFD3D9 (from the app icon and UI).
Usage: python3 tools/make_og_image.py
"""
import base64, pathlib, io
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
A = ROOT / "assets"
OUT = A / "og-image.jpg"
SCALE = 2
FONT = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"

def uri(p, fmt="PNG"):
    im = Image.open(p).convert("RGBA" if fmt == "PNG" else "RGB")
    b = io.BytesIO(); im.save(b, fmt); return f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode()

HTML = f"""<!doctype html><html><head><style>
@font-face {{ font-family:'InterOG'; src:url('file://{FONT}'); font-weight:100 900; }}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1200px;height:630px;overflow:hidden;background:#0A1428}}
body{{font-family:'InterOG','Inter','DejaVu Sans',sans-serif;color:#F2F5F9;position:relative;
 background:radial-gradient(760px 640px at 86% 12%,rgba(47,104,192,.55),transparent 62%),linear-gradient(180deg,#0C1A38,#0A1428)}}
.left{{position:absolute;left:64px;top:60px;bottom:60px;width:640px;display:flex;flex-direction:column;justify-content:center}}
.brand{{display:flex;align-items:center;gap:22px;margin-bottom:34px}}
.brand img{{width:104px;height:104px;border-radius:24px;box-shadow:0 0 0 1px rgba(207,211,217,.4),0 10px 30px rgba(0,0,0,.5)}}
.brand span{{font-size:46px;font-weight:800;letter-spacing:-.01em}}
h1{{font-size:64px;line-height:1.06;font-weight:800;letter-spacing:-.025em}}
h1 em{{font-style:normal;color:#CFD3D9}}
.sub{{margin-top:28px;font-size:27px;font-weight:500;color:#AAB7CB}}
.shot{{position:absolute;left:792px;top:46px;width:330px;border-radius:30px;overflow:hidden;border:2px solid #2C4470;box-shadow:0 30px 80px rgba(0,0,0,.6)}}
.shot img{{width:100%;display:block}}
</style></head><body>
<div class="left">
 <div class="brand"><img src="{uri(A/'icon-512.png')}"><span>Classic Control</span></div>
 <h1>The classic controller, <em>back</em></h1>
 <div class="sub">Free speaker remote for iPhone &amp; Android</div>
</div>
<div class="shot"><img src="{uri(A/'shot-now-playing.webp')}"></div>
</body></html>"""

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=SCALE)
        pg.set_content(HTML); pg.wait_for_timeout(400)
        png = pg.screenshot(); b.close()
    im = Image.open(io.BytesIO(png)).convert("RGB").resize((1200, 630), Image.LANCZOS)
    im.save(OUT, quality=88, optimize=True); print("wrote", OUT, OUT.stat().st_size)

if __name__ == "__main__":
    main()
