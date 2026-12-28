"""Films the site's own 3D scenes into looping WebP images for the README.

python capture.py data.json outdir dial            the live panel (run by the workflow)
python capture.py data.json outdir globe projects  the rest (run by hand after a change)
"""
import base64
import functools
import http.server
import io
import os
import re
import shutil
import sys
import tempfile
import threading

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 12
PROJECTS = [("gpu-systems", 5.2), ("fixcrew", 5 / .55), ("satellite-landcover", 6.283185 / .7), ("turktok", 7), ("name-that-llm", 10.2), ("timetable", 11)]


def save(frames, path, quality, radius=16):
    m = Image.new("L", (frames[0].width * 4, frames[0].height * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), radius * 4, fill=255)
    m = m.resize(frames[0].size, Image.LANCZOS)
    for f in frames:
        f.putalpha(m)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=round(1000 / FPS), loop=0, quality=quality, method=4)
    print(os.path.basename(path), len(frames), "frames", os.path.getsize(path) // 1024, "KB", flush=True)


def backdrop(w, h):
    """The soft grey light behind each project scene."""
    im = Image.radial_gradient("L").resize((int(w * 1.5), int(h * 1.7)))
    im = im.crop((int(w * .3), int(h * .45), int(w * .3) + w, int(h * .45) + h))
    return Image.composite(Image.new("RGB", (w, h), "#18181b"), Image.new("RGB", (w, h), "#606068"), im)


def main(data, out, what):
    os.makedirs(out, exist_ok=True)
    site = tempfile.mkdtemp()
    shutil.copytree(os.path.join(HERE, "..", "docs"), site, dirs_exist_ok=True)
    shutil.copy(data, os.path.join(site, "data.json"))

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=site))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        g = b.new_page(viewport={"width": 1100, "height": 900})
        g.on("pageerror", lambda e: sys.exit(f"page error: {e}"))
        local = os.environ.get("THREE_DIR")          # optional offline copy of three.js
        if local:
            g.route("**/npm/three@*/**", lambda r: r.fulfill(path=local + "/" + re.sub(r".*?three@[^/]+/", "", r.request.url), content_type="text/javascript"))
        g.goto(f"http://127.0.0.1:{srv.server_port}/index.html#capture")
        g.wait_for_function("window.ready", timeout=120000)
        g.evaluate("document.fonts.ready.then(()=>1)")
        g.wait_for_timeout(1500)
        for name, sel, fn, n, q in (("globe", ".hero", "capGlobe", 96, 72), ("dial", ".dial", "capDial", 84, 74)):
            if name in what:
                el, fr = g.locator(sel), []
                for i in range(n):
                    g.evaluate(f"{fn}({i / n})")
                    fr.append(Image.open(io.BytesIO(el.screenshot(type="png"))).convert("RGB"))
                save(fr, os.path.join(out, {"globe": "hero", "dial": "panel"}[name] + ".webp"), q)
        if "projects" in what:
            bg = backdrop(720, 450)
            for i, (name, T) in enumerate(PROJECTS):
                fr, n = [], round(T * FPS)
                for k in range(n):
                    im = Image.open(io.BytesIO(base64.b64decode(g.evaluate(f"capProject({i},{T * k / n})").split(",")[1])))
                    f = bg.copy(); f.paste(im, mask=im.split()[3]); fr.append(f.resize((600, 375), Image.LANCZOS))
                save(fr, os.path.join(out, name + ".webp"), 74, 12)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
