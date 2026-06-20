#!/usr/bin/env python3
"""Heuristic occlusion / out-of-bounds linter for hand-authored figure SVGs.

Catches the #1 recurring pitfall (CLAUDE.md 防遮挡): a <text> declared BEFORE a later
<rect> whose box covers it -> the text is painted over (half a character silently
vanishes, no error). Also flags text whose box falls outside the canvas.

Transform- and inheritance-aware (handles <g transform=translate>, inherited
text-anchor / font-size). text-width is still ESTIMATED from char count, so it is a
PRE-SCREEN, not a replacement for the human high-res-crop review. Treat every hit as
"go look at this region in the rendered PNG."

Usage: python3 lint_svg.py <figure.svg> [...]   (exit 1 if any warning)
"""
import re, sys, os

TOL = 3.0  # ignore overlaps thinner than this (px) — adjacent boxes touch at the edge

def class_font_sizes(svg):
    sizes = {}
    style = re.search(r"<style>(.*?)</style>", svg, re.S)
    if style:
        for cls, body in re.findall(r"\.([\w-]+)\s*\{([^}]*)\}", style.group(1)):
            m = re.search(r"font-size:\s*([\d.]+)", body)
            if m: sizes[cls] = float(m.group(1))
    return sizes

def A(tag, name, d=None):
    m = re.search(rf'\b{name}="([^"]*)"', tag)
    return m.group(1) if m else d

def text_width(s, fs):
    return sum(fs * (1.0 if ord(c) > 0x2E80 else 0.58) for c in s)

def lint(path):
    svg = open(path).read()
    cfs = class_font_sizes(svg)
    root = re.search(r"<svg[^>]*>", svg).group(0)
    vb = A(root, "viewBox")
    CW, CH = (map(float, vb.split()[2:]) if vb else (float(A(root,"width",1000)), float(A(root,"height",1000))))
    CW, CH = float(CW), float(CH)

    def fs_of(tag, ctx):
        f = A(tag, "font-size")
        if f: return float(f)
        for c in (A(tag, "class", "") or "").split():
            if c in cfs: return cfs[c]
        return ctx["fs"]

    stack = [{"dx": 0.0, "dy": 0.0, "anchor": "start", "fs": 12.0}]
    texts, rects = [], []
    token = re.compile(r"<g\b[^>]*>|</g>|<text\b[^>]*>.*?</text>|<rect\b[^>]*/?>", re.S)
    for m in token.finditer(svg):
        s = m.group(0); ctx = stack[-1]
        if s.startswith("<g"):
            tx = ty = 0.0
            tm = re.search(r"translate\(\s*([-\d.]+)[ ,]+([-\d.]+)", s)
            if tm: tx, ty = float(tm.group(1)), float(tm.group(2))
            stack.append({"dx": ctx["dx"]+tx, "dy": ctx["dy"]+ty,
                          "anchor": A(s, "text-anchor", ctx["anchor"]), "fs": fs_of(s, ctx)})
        elif s.startswith("</g"):
            if len(stack) > 1: stack.pop()
        elif s.startswith("<text"):
            inner = re.sub(r"<[^>]+>", "", re.sub(r"^<text[^>]*>", "", s)[:-7]).strip()
            if not inner: continue
            x = float(A(s,"x",0)) + ctx["dx"]; y = float(A(s,"y",0)) + ctx["dy"]
            fs = fs_of(s, ctx); anc = A(s, "text-anchor", ctx["anchor"]); w = text_width(inner, fs)
            x0 = {"start": x, "middle": x-w/2, "end": x-w}.get(anc, x)
            texts.append((m.start(), inner, (x0, y-fs*0.78, x0+w, y+fs*0.22)))
        else:  # rect
            fill = A(s, "fill", "")
            if fill in ("none", "") or fill.startswith("url("): continue
            try: x, y, w, h = (float(A(s,"x",0))+ctx["dx"], float(A(s,"y",0))+ctx["dy"], float(A(s,"width")), float(A(s,"height")))
            except (TypeError, ValueError): continue
            if x <= 2 and w >= CW*0.9: continue   # full-canvas background
            rects.append((m.start(), (x, y, x+w, y+h)))

    warns = []
    for ts, txt, tb in texts:
        for rs, rb in rects:
            if rs <= ts: continue                 # rect must be drawn AFTER the text
            iw = min(tb[2], rb[2]) - max(tb[0], rb[0])
            ih = min(tb[3], rb[3]) - max(tb[1], rb[1])
            if iw >= TOL and ih >= TOL:
                warns.append(f"  OCCLUSION  {txt!r}  covered by a later rect")
                break
        if tb[0] < -2 or tb[2] > CW+2 or tb[1] < -2 or tb[3] > CH+2:
            warns.append(f"  OUT-OF-BOUNDS  {txt!r}  exceeds canvas {CW:.0f}x{CH:.0f}")
    name = os.path.basename(path)
    print((f"⚠ {name}: {len(warns)} issue(s)\n" + "\n".join(warns)) if warns
          else f"✓ {name}: no occlusion / out-of-bounds detected")
    return len(warns)

if __name__ == "__main__":
    sys.exit(1 if sum(lint(p) for p in sys.argv[1:]) else 0)
