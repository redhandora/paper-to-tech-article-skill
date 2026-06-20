#!/usr/bin/env python3
"""Render an article markdown (+ its figures) into a clean reading PDF via Chrome print-to-pdf.
Usage: python3 build_preview.py <article.md>   (image paths in the md are resolved relative to it)
Output: <article>-preview.pdf next to the markdown."""
import re, os, html, subprocess, sys

MD = os.path.abspath(sys.argv[1])
MDDIR = os.path.dirname(MD)
md = open(MD).read()
md = re.sub(r"<!--.*?-->", "", md, flags=re.S)

def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    return s

def img(alt, path):
    ap = os.path.normpath(os.path.join(MDDIR, path))   # image path is relative to the markdown
    return f'<figure><img src="file://{ap}"/><figcaption>{html.escape(alt)}</figcaption></figure>'

out = []
for block in re.split(r"\n\s*\n", md.strip()):
    b = block.strip()
    if not b:
        continue
    m = re.match(r"!\[(.*?)\]\((.*?)\)$", b)
    if m:
        out.append(img(m.group(1), m.group(2))); continue
    if b == "---":
        out.append("<hr/>"); continue
    if b.startswith("### "):
        out.append(f"<h3>{inline(b[4:])}</h3>"); continue
    if b.startswith("## "):
        out.append(f"<h2>{inline(b[3:])}</h2>"); continue
    if b.startswith("# "):
        out.append(f"<h1>{inline(b[2:])}</h1>"); continue
    if all(l.strip().startswith(">") for l in b.splitlines()):
        inner = " ".join(l.strip().lstrip(">").strip() for l in b.splitlines())
        out.append(f"<blockquote>{inline(inner)}</blockquote>"); continue
    if all(re.match(r"^\d+\.\s", l.strip()) for l in b.splitlines()):
        lis = []
        for l in b.splitlines():
            txt = re.sub(r"^\d+\.\s", "", l.strip())
            lis.append("<li>" + inline(txt) + "</li>")
        out.append("<ol>" + "".join(lis) + "</ol>"); continue
    if all(l.strip().startswith("- ") for l in b.splitlines()):
        items = "".join(f"<li>{inline(l.strip()[2:])}</li>" for l in b.splitlines())
        out.append(f"<ul>{items}</ul>"); continue
    out.append(f"<p>{inline(' '.join(l.strip() for l in b.splitlines()))}</p>")

body = "\n".join(out)
doc = f"""<!doctype html><html lang=zh><head><meta charset=utf-8><style>
@page {{ margin: 20mm 18mm; }}
body {{ font-family:-apple-system,'PingFang SC','Helvetica Neue',Arial,sans-serif; color:#1B2533;
  line-height:1.85; font-size:15.5px; max-width:720px; margin:0 auto; }}
h1 {{ font-size:25px; line-height:1.4; margin:0 0 .3em; }}
h2 {{ font-size:21px; margin:1.9em 0 .6em; padding-top:.5em; border-top:1px solid #E7EAEF; }}
h3 {{ font-size:17px; margin:1.5em 0 .4em; color:#1E3A6B; }}
p {{ margin:.8em 0; }}
strong {{ font-weight:650; }}
code {{ font-family:'SF Mono',Menlo,monospace; font-size:.88em; background:#F1F3F6; padding:1px 5px; border-radius:4px; }}
ol,ul {{ margin:.7em 0 .7em 1.4em; }} li {{ margin:.35em 0; }}
blockquote {{ border-left:3px solid #C9D2DE; margin:1.2em 0; padding:.2em 1em; color:#5A6675; }}
hr {{ border:0; border-top:1px solid #E7EAEF; margin:1.6em 0; }}
figure {{ margin:1.4em 0; text-align:center; break-inside:avoid; }}
figure img {{ width:100%; border:1px solid #ECEEF2; border-radius:8px; }}
figcaption {{ font-size:12.5px; color:#8A93A1; margin-top:.5em; }}
</style></head><body>{body}</body></html>"""

base = os.path.splitext(MD)[0]
html_path, pdf = base + "-preview.html", base + "-preview.pdf"
open(html_path, "w").write(doc)
chrome = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
cmd = [chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=4000",
       "--run-all-compositor-stages-before-draw", f"--print-to-pdf={pdf}", f"file://{html_path}"]
try:
    subprocess.run(cmd, timeout=40, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
except subprocess.TimeoutExpired:
    pass
print((f"OK {pdf}  ({os.path.getsize(pdf)//1024}KB)") if os.path.exists(pdf) else "FAIL: no pdf")
