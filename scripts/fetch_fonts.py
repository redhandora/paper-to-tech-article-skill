#!/usr/bin/env python3
"""Download latin-subset woff2 for the figure type system and emit base64 @font-face CSS."""
import urllib.request, re, base64, os, sys

FAMILIES = {
    "Space Grotesk": ("Space+Grotesk", [600, 700]),
    "Inter": ("Inter", [400, 500, 600]),
    "JetBrains Mono": ("JetBrains+Mono", [400, 500, 600, 700]),
}
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=30).read()

out = []
for fam, (spec, weights) in FAMILIES.items():
    css = fetch(f"https://fonts.googleapis.com/css2?family={spec}:wght@{';'.join(map(str,weights))}&display=swap").decode()
    # split into @font-face blocks, each preceded by a /* subset */ comment
    parts = re.split(r"/\*\s*([\w-]+)\s*\*/", css)
    # parts = ['', subset, block, subset, block, ...]
    for i in range(1, len(parts) - 1, 2):
        subset, block = parts[i], parts[i + 1]
        if subset != "latin":
            continue
        m_w = re.search(r"font-weight:\s*(\d+)", block)
        m_u = re.search(r"src:\s*url\(([^)]+\.woff2)\)", block)
        if not (m_w and m_u):
            continue
        weight = m_w.group(1)
        woff2 = fetch(m_u.group(1))
        b64 = base64.b64encode(woff2).decode()
        out.append(
            f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{weight};"
            f"font-display:block;src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
        )
        print(f"  {fam} {weight}: {len(woff2)//1024}KB", file=sys.stderr)

os.makedirs(os.path.join(os.path.dirname(__file__)), exist_ok=True)
with open(os.path.join(os.path.dirname(__file__), "fonts_b64.css"), "w") as f:
    f.write("\n".join(out))
print(f"wrote {len(out)} @font-face rules -> figures/fonts_b64.css", file=sys.stderr)
