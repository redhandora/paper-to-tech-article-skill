---
name: paper-to-tech-article
description: Use when a user hands you a research paper (PDF or a URL to one) and wants it turned into a published technical / engineering-blog-style intro article with custom figures. Triggers — "把这篇论文写成技术文章/介绍文", "write this paper up as a tech blog post", systems / database / ML / distributed-systems paper walkthroughs for an engineer audience, hardcore-technical write-ups with diagrams to publish online.
---

# Paper → Technical Article

把一篇论文（PDF 或网址）做成一篇**工程博客级**的技术介绍文 + 配图，并发布。

## Overview

五个被实战验证过、且默认行为最容易做错的点，本 skill 就是为它们而写：
1. **走 superpowers 流程**保证质量，不要自由发挥。
2. **声音靠"调研真实范文 + 既定规则"得来，不靠拍脑袋**（拍脑袋会漂成营销/公众号腔）。
3. **结构图是手写的"被设计过"的 SVG，不是 draw.io 的盒子图**；evaluation 图从论文里直接摘。
4. **术语要一个个和用户过一遍**保证一致（含图里的术语）。
5. **下载失败 / 上传失败 → 报错停下，不要"悄悄降级交付"**。

## Prerequisites（建立在这些 skill 之上）

- **REQUIRED SUB-SKILL:** `superpowers:using-superpowers` —— 全程用 superpowers 流程把关质量。
- **REQUIRED SUB-SKILL:** `superpowers:brainstorming` → `superpowers:writing-plans` → `superpowers:executing-plans` —— 设计稿 → 实现计划 → 逐段执行 + 检查点。
- **REQUIRED SUB-SKILL:** `frontend-design:frontend-design` —— 给配图"被设计过"的审美方向。
- **REQUIRED SUB-SKILL:** `drawio-academic-skills` —— 只作学术配图的"设计感参考"；**真正产出是手写 SVG**（见下）。
- 配图设计系统与渲染工具链：见本目录 [figure-design-system.md](figure-design-system.md)；脚本在 [scripts/](scripts/)。
- 发布：`gh` CLI（GitHub）。

## Workflow

> 用 `superpowers:brainstorming` 开场（设计稿），`writing-plans` 出计划，`executing-plans` 逐 task 执行、每步给用户过目。下面是 task 内容。

**1 · 论文输入（下载失败则报错）**
- PDF：`Read` 带 `pages` 分批读（≤20 页/次），**读全文**（技术文章靠细节，不靠摘要）。
- URL：先定位 PDF 直链 → `curl` 下到本地绝对路径。**下载失败（404/超时/拿不到 PDF）→ 立即停下报错，不要硬着头皮往下走。** HTML-only 落地页用 `defuddle` 抽正文。
- 边读边建**结构索引**：问题动机 / 核心 idea / 架构 / 关键机制 / 评测设置 / 主要数字 / 每张 figure 的编号+是架构图还是实验图。

**2 · 写作风格（调研 + 既定规则，别拍脑袋）**
- **调研 2–3 篇真实工程范文**取句子级写法：CockroachDB blog、Phil Eaton(notes.eatonphil)、RocksDB/TiKV 工程文、the morning paper。提炼它们的腔调。
- 叠加 **HN 干腔硬规则**（这是默认行为最容易漂掉的地方）：机制优先、先定义后展开；数字当语境不当胜利；**不写喜报/不堆形容词/不渲染顶会光环**；砍掉俏皮比喻与口语；局限单独成节、摆明面；第一人称平实。
- 选**文章架构**：默认"问题 → 一个核心洞察 → 因果机制/红利 → 数据底座 → 局限反思"，**一个 key idea 贯穿**，不要拼成"三大创新"的盘子。
- 把声音 + 架构 + 篇幅写进设计稿（brainstorming 产出的 spec），后续所有写作都照它。

**3 · 写正文**
- `writing-plans` → `executing-plans`，逐节写、每节给用户过目。
- **所有数字/baseline/实验配置回查论文原文，绝不编造**；引用时标 figure/table 出处。

**4 · 配图（并行生成 → 统一查一致性）**
- 结构/机制图：按 [figure-design-system.md](figure-design-system.md) **手写设计过的 SVG**（不是 draw.io 盒子图）。
- evaluation/benchmark 图：**从论文 PDF 直接提取**（`pdftoppm` + PIL crop），不手画伪数据。
- **并行**：用 `Workflow`（一个 agent 画一张图）或并行 subagent 同时生成；每个 agent 先读 figure-design-system + 项目 CLAUDE.md，渲染后自查。
- **生成后统一查一致性**（两步）：① 先跑 `python3 figures/lint_svg.py *.svg` 自动预筛遮挡/出框（这个坑人眼也常漏，先机器筛一遍）；② 你在主线程把每张图**高分裁图 + Read 人眼复核**（字体真加载、防遮挡、设计令牌一致、跨图风格统一、间距/对齐/边距）。发现问题改 SVG 重渲。

**5 · 术语审计（批量过一遍）**
- 写完后，列出文中**不属于该论文领域基础背景**的术语（领域常识如 WAL/MVCC/LSM 不算）。
- **一次性整理成一张表**：每个术语一行——是什么 / 出现次数 / 建议（保留 · 首现加一句解释 · 换成通俗说法）。用户**批量一次拍板**（哪些保留、哪些换、哪些加解释）。
- 按裁定**在正文和图里同步改**——**改了某个术语，对应 SVG 里的标注也要改并重渲**（保证文图一致）。

**6 · 发布到 GitHub（上传失败则报错）**
- 建干净发布目录：文章作 `README.md`（图片路径从 `../figures/` 改成 `figures/`）+ 图的 PNG。
- `git init` → commit → `gh repo create <name> --public --source=. --push`。
- 验证 raw 图片 URL 返回 200（README 在仓库首页带图渲染）。
- **任何 git/gh 步骤失败（无权限/冲突/auth/4xx-5xx）→ 停下，把确切错误报给用户**，不要"降级成本地产物"假装完成。

## Hard gates（这几条是纪律，别绕过）

- **下载失败 → 报错停下。** 没拿到论文就不往下做。
- **上传失败 → 报错停下，贴确切错误。** 不要悄悄"降级交付"——用户要的是报错。
- **数字/实验图不编造**：回查原文，或从 PDF 提取原图。
- **术语改动必须传导到图里**（文图一致），不是只改正文。
- **配图必须人眼高分裁图复核**：自动 QC 漏遮挡/压字，每次都漏。

## Common mistakes（来自无 skill 时的默认行为）

| 默认会做 | 应该做 |
|---|---|
| 凭感觉定"硬核"语气 | 调研真实范文 + 套 HN 干腔规则，否则漂成营销/公众号腔 |
| 用 `drawio` 重画 → 盒子图 | 手写设计过的 SVG（draw.io/frontend-design 只作审美参考） |
| benchmark 图也想"重画" | 从论文 PDF 提取原图，绝不画伪数据 |
| 只渲染、信自动 QC | 主线程逐张高分裁图人眼复核（自动 QC 漏遮挡） |
| 术语只在正文内联处理 | 批量列表和用户一次审、并同步改到图里 |
| 发布失败就降级交付 | 报错停下（下载/上传都一样） |
| 一把梭自己画所有图 | 图并行生成（workflow/subagent），完成后统一查一致性 |
