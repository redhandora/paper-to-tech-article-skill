#!/usr/bin/env python3
"""Embed base64 fonts into <name>.svg -> <name>.full.svg, then screenshot -> <name>.png.
Usage: python3 figures/build.py <name> <width> <height>"""
import sys, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
name = sys.argv[1]
w = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
h = int(sys.argv[3]) if len(sys.argv) > 3 else 700

svg = open(os.path.join(HERE, f"{name}.svg")).read()
fonts = open(os.path.join(HERE, "fonts_b64.css")).read()
if "/*@FONTS@*/" not in svg:
    print("WARN: no /*@FONTS@*/ placeholder found; fonts not injected", file=sys.stderr)
full = svg.replace("/*@FONTS@*/", fonts)
full_path = os.path.join(HERE, f"{name}.full.svg")
open(full_path, "w").write(full)

png_path = os.path.join(HERE, f"{name}.png")
if os.path.exists(png_path):
    os.remove(png_path)
chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
cmd = [chrome, "--headless", "--disable-gpu", "--hide-scrollbars",
       "--force-device-scale-factor=2", f"--window-size={w+10},{h+12}",
       "--virtual-time-budget=2500", "--run-all-compositor-stages-before-draw",
       "--default-background-color=FFFFFFFF", f"--user-data-dir=/tmp/cr-{name}",
       f"--screenshot={png_path}", f"file://{full_path}"]
try:
    subprocess.run(cmd, timeout=30, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
except subprocess.TimeoutExpired:
    pass
ok = os.path.exists(png_path)
print(f"{'OK' if ok else 'FAIL'}: {png_path}" + (f"  ({os.path.getsize(png_path)//1024}KB)" if ok else ""))
