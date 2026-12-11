# DESIGN.md — House brand (ui-kit)

> Contratto di design per ogni artifact della casa: tool interni, dashboard,
> explainer, deck, poster. Formato Stitch DESIGN.md (9 sezioni), la sorgente
> di verità dei valori è `tokens/tokens.css` (generato da `build.py` da
> `base.json` + `semantic.json`): se un valore qui e lì divergono, vince
> tokens.css e va rigenerato questo file.

## 1. Visual Theme & Atmosphere

Quiet operational density. Pages read as working tools, not landing pages:
ink-forward, generous tables, zero decoration. Light theme is the default;
dark follows `prefers-color-scheme` and the in-page theme switch
(`auto/light/dark` on `[data-theme]`). The emotional register is "control
room": everything measurable, nothing shouting.

## 2. Color Palette & Roles

Semantic roles only — components never hardcode hex, always `var(--*)`.

| Role | Light | Dark | Usage |
|---|---|---|---|
| `--color-bg` | `#f8fafc` | ink-950 family | page canvas |
| `--color-surface` | `#ffffff` | ink-900 family | panels, cards |
| `--color-surface2` | `#f1f5f9` | ink-800 family | nested areas, table headers |
| `--color-border` | `#e2e8f0` | ink-200 family | hairlines |
| `--color-border-strong` | `#7c8b9f` | ink-400 family | control borders |
| `--color-text` | `#0f172a` | light neutral | primary text |
| `--color-text-muted` | `#475569` | — | secondary text |
| `--color-text-faint` | `#64748b` | — | timestamps, captions |
| `--color-accent` | `#0f172a` (ink) | — | primary action — **ink, not color** |
| `--color-accent-hover` | `#1e293b` | — | action hover |
| `--color-focus` | `#1d4ed8` | — | focus ring only |
| `--color-ok / warn / fail / info` | `#15803d / #b45309 / #b91c1c / #1d4ed8` (+400 tints) | — | state only, never decoration |

## 3. Typography Rules

- Sans: **Inter** (self-hosted variable, OFL). Mono: **JetBrains Mono** for IDs,
  commits, timestamps, metrics — always `tabular-nums`.
- Scale: 12 (xs) · 13 (sm, table cells) · 14 (base, body) · 16 (md) · 20 (lg).
  Column headers: 11px uppercase.
- Line height: 1.45 body, 1.25 tight. No font below 11px anywhere.

## 4. Component Stylings

- Buttons: ink accent, white fg, radius 3–6px, flat; hover = `--color-accent-hover`.
- Tables: rows ~34px, 13px cells, ≥12 visible rows at 1280×800; borders hairline.
- Panels (`.ui-panel`): surface bg, explicit `color: var(--color-text)` (frameworks
  repaint otherwise), surface2 headers.
- Forms: semantic `<form>`+`<label>`+`<dialog>`; states via ok/warn/fail/info.
- Iconography: Tabler sprite (19 icons, MIT), single `tabler-sprite.svg`.

## 5. Layout Principles

Spacing scale (px): 0 · 2 · 4 · 6 · 8 · 12 · 16 · 24 · 32. Two layouts own the
house: `dashboard` (metrics top, filterable table, log+form aside) and
`list-detail` (list left, card+log right). Density beats air: a page that
looks like a landing page is wrong.

## 6. Depth & Elevation

**No shadows, no gradients** — the only elevation is the focus ring
(`--color-focus`). Separation comes from border + surface steps.

## 7. Do's and Don'ts

- Do: only `var(--*)` from tokens; verify contrast **4.5:1** text, **3:1** for
  ≥18px/bold and control borders, both themes, measured not eyeballed
  (`demo.py` → `audit.html`, 12 bases × 2 temi).
- Do: fix kit defects in the kit and regenerate with `demo.py`, not with
  project overrides.
- Don't: mix two component frameworks in one project ("un progetto, una base");
  don't let footer chrome compete with content; don't use CDN fonts.
- Don't: color as decoration — saturated color is state, primary action is ink.

## 8. Responsive Behavior

Desktop-first internal tools: 1280×800 is the reference. Tables scroll
horizontally rather than reflow; no mobile reflow of operational layouts.
Slides-like artifacts (frontend-slides) use their own fixed 1920×1080 stage
instead — that rule lives there, not here.

## 9. Agent Prompt Guide

"Build an internal page with the house brand": install via
`bash ~/.agents/ui-kit/install.sh <base> <progetto>`, read the project's
`DESIGN.md` (this file is the fallback), copy `tokens.css` + `base.css` in
order (framework → tokens → base), keep states semantic, action in ink,
measure at 1280×800 both themes before calling it done. For artifacts outside
internal tools (deck, poster, HTML slides), map from these tokens per the
`ui` skill's "il brand viaggia" table.
