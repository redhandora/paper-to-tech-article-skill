# paper-to-tech-article

A Claude Code / [superpowers](https://github.com/obra/superpowers) skill that turns a **research paper (PDF or URL) into a published, engineering-blog-style technical article with hand-designed figures.**

It drives the whole thing through the superpowers process for quality, and bakes in the five things an agent gets wrong by default:

1. **superpowers process** (brainstorming → writing-plans → executing-plans), not free-styling.
2. **Voice from research + rules** — studies real engineering exemplars (CockroachDB blog, Phil Eaton, RocksDB, the morning paper) + applies explicit dry/"HN" voice rules, instead of inventing a "hardcore" tone (which drifts into marketing copy).
3. **Figures are hand-authored *designed* SVG**, not draw.io boxes; evaluation/benchmark charts are **extracted from the paper**, never redrawn with fake data. An [occlusion linter](scripts/lint_svg.py) + human high-res QC catch covered text.
4. **Batch terminology audit** with the user, propagated into the figures too (text/figure consistency).
5. **Hard error gates** — download failure or upload failure → STOP and report, never silently degrade.

## Install

```bash
cp -r paper-to-tech-article ~/.claude/skills/
```

Then hand Claude a paper and ask it to "写成一篇技术文章并发布" — the skill triggers.

## Contents

- **`SKILL.md`** — the 6-step workflow (input → style → write → figures → term audit → publish).
- **`figure-design-system.md`** — the hand-SVG figure design system, rendering toolchain, and the occlusion / QC / polish lessons.
- **`scripts/`** — drop these into a project's `figures/`:
  - `fetch_fonts.py` — download Google Fonts → base64 `fonts_b64.css` (embed so headless Chrome renders them).
  - `build.py` — inject fonts into a `<name>.svg` and render `<name>.png` (2×) via headless Chrome.
  - `build_preview.py` — render the article markdown + figures into a reading PDF.
  - `lint_svg.py` — static occlusion / out-of-bounds pre-screen (transform- & inheritance-aware).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
