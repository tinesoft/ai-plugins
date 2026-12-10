#!/usr/bin/env python3
# concept-infographic tools v3
"""Export an animated SVG infographic to MP4 and GIF.

Usage:
  python3 export_svg_video.py input.svg out_basename [--seconds 12] [--fps 25] [--scale 2] [--keep-entrance]

Loads the SVG in headless Chromium, pauses every CSS and SMIL animation, seeks
frame by frame, screenshots each frame, then encodes with ffmpeg:
  out_basename.mp4  (H.264, yuv420p, plays on LinkedIn, X, Slack)
  out_basename.gif  (palette-optimised, loops forever)

By default the one-time entrance animation (class "ly") is turned off so the
clip loops seamlessly; pass --keep-entrance to record it.
"""
import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

SEEK_JS = """
(t) => {
  const svg = document.querySelector('svg');
  document.getAnimations().forEach(a => { a.pause(); a.currentTime = t * 1000; });
  if (svg && svg.pauseAnimations) { svg.pauseAnimations(); svg.setCurrentTime(t); }
}
"""

NO_ENTRANCE_CSS = ".ly{animation:none!important;opacity:1!important;transform:none!important}"


def find_chrome():
    for name in ("google-chrome", "chromium", "chromium-browser"):
        path = shutil.which(name)
        if path:
            return path
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("out")
    ap.add_argument("--seconds", type=float, default=None)
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--keep-entrance", action="store_true")
    ap.add_argument("--formats", default="mp4,gif", help="comma list: mp4, gif")
    ap.add_argument("--sheet", default=None, help="comma list of seconds: write <out>-sheet.png with those frames instead of encoding")
    args = ap.parse_args()

    svg_path = pathlib.Path(args.svg).resolve()
    svg_text = svg_path.read_text(encoding="utf-8")
    vb = svg_text.split('viewBox="', 1)[1].split('"', 1)[0].split()
    width, height = int(float(vb[2])), int(float(vb[3]))

    extra = "" if args.keep_entrance else NO_ENTRANCE_CSS
    html = (
        "<!doctype html><html><head><meta charset='utf-8'><style>"
        "html,body{margin:0;background:#FBF7F0}svg{display:block;width:%dpx;height:%dpx}%s"
        "</style></head><body>%s</body></html>" % (width, height, extra, svg_text)
    )

    if args.seconds is None:
        m = svg_text.split('data-loop="', 1)
        args.seconds = float(m[1].split('"', 1)[0]) if len(m) > 1 else 12.0
    if args.sheet:
        times = [float(t) for t in args.sheet.split(",")]
        shots = []
        with sync_playwright() as p:
            chrome = find_chrome()
            browser = p.chromium.launch(**({"executable_path": chrome} if chrome else {}))
            page = browser.new_page(viewport={"width": width, "height": height})
            page.set_content(html)
            page.wait_for_timeout(300)
            t = 0.0
            for target in sorted(times):
                while t < target:  # step forward so SMIL chains resolve
                    t = min(target, t + 0.1)
                    page.evaluate(SEEK_JS, t)
                shots.append(page.locator("svg").first.screenshot())
            browser.close()
        from io import BytesIO
        from PIL import Image
        ims = [Image.open(BytesIO(b)) for b in shots]
        tw = 340
        th = int(ims[0].height * tw / ims[0].width)
        cols = min(4, len(ims))
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (tw * cols, th * rows), "white")
        for k, im in enumerate(ims):
            sheet.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
        out = pathlib.Path(f"{args.out}-sheet.png")
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out)
        print(f"wrote {out} ({len(ims)} frames)")
        return
    frames = int(round(args.seconds * args.fps))
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="svgframes_"))
    chrome = find_chrome()
    with sync_playwright() as p:
        launch = {"executable_path": chrome} if chrome else {}
        browser = p.chromium.launch(**launch)
        page = browser.new_page(viewport={"width": width, "height": height},
                                device_scale_factor=args.scale)
        page.set_content(html)
        page.wait_for_timeout(300)
        svg = page.locator("svg").first
        for i in range(frames):
            page.evaluate(SEEK_JS, i / args.fps)
            svg.screenshot(path=str(tmp / f"f{i:05d}.png"), animations="allow")
        browser.close()

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pattern = str(tmp / "f%05d.png")
    formats = {f.strip().lower() for f in args.formats.split(",") if f.strip()}
    base = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(args.fps), "-i", pattern]
    if "mp4" in formats:
        subprocess.run(base + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                               "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-movflags", "+faststart",
                               f"{out}.mp4"], check=True)
    if "gif" in formats:
        gif_w = min(width * 2, 1200)
        subprocess.run(base + ["-vf", f"fps={min(args.fps, 20)},scale={gif_w}:-1:flags=lanczos,split[a][b];"
                                      "[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a",
                               "-loop", "0", f"{out}.gif"], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("wrote " + ", ".join(f"{out}.{f}" for f in sorted(formats)) + f" ({frames} frames, {args.seconds}s, {width}x{height} @ {args.scale}x)")


if __name__ == "__main__":
    sys.exit(main())
