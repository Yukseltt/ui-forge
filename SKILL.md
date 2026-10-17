---
name: ui-forge
description: Use when building or restyling a user interface, web page, dashboard, landing page, component, form, design system, theme or dark mode; when choosing a UI, component, chart, icon library or font; when fixing accessibility, colour contrast or responsiveness; or when reviewing a frontend for UI quality. Covers React, Vue, Svelte, plain HTML/CSS and Tailwind. Gives a workflow (brief, direction, library choice from verified facts, design tokens, accessible responsive components, verification) plus scripts that compute WCAG contrast and statically audit HTML/CSS/JSX without a model call.
---

# ui-forge

Design and build interfaces that are accessible, responsive and verified. Facts live in `references/`; read the file named in each step instead of answering from memory.

Script path (define once per shell; use `py -3` instead of `python3` on Windows):

```bash
S="${CLAUDE_SKILL_DIR:-$HOME/.claude/skills/ui-forge}/scripts"
```
If the skill is installed elsewhere (project `.claude/skills/ui-forge`, or a plugin), set `S` to that folder's `scripts/` (the skill's base directory is shown when the skill loads).

## Workflow

### 1. Brief
Write down: users, their main tasks, the content (real copy and data shapes, not lorem), constraints (browsers, WCAG target, performance), and the existing stack. Detect it before deciding anything: `package.json` dependencies, `tailwind.config.*` or CSS `@theme`, existing CSS variables, any component folder. Reuse what exists; extend its tokens.

### 2. Direction
State one sentence: aesthetic direction, density (dense product UI or airy editorial), tone. If Anthropic's `frontend-design` skill is available, defer to it for aesthetics and keep ui-forge for tokens, accessibility and verification (see `references/existing-skills.md`). Do not invent taste rules here.

### 3. Library choice
Only when the repo has no decision yet. Source: the Decision guide in `references/libraries.md` (it also holds versions, licences, peer ranges and an "unverified" list).

| Situation | Choice (per libraries.md) |
|---|---|
| Repo already has a design system or kit | Use it; do not add a second kit |
| React + Tailwind, owned editable code | shadcn/ui |
| Strongest a11y primitives, custom look | React Aria Components or Radix; Base UI (a11y per its docs, unverified) |
| Enterprise, data-heavy admin | Ant Design or MUI (a11y unverified: test) |
| Styled kit with hooks | Mantine (React 19.2+) |
| No framework | Vanilla CSS custom properties |
| Vue | shadcn-vue or Vuetify (check PrimeVue licence first) |
| Svelte | Bits UI + Tailwind or own CSS |
| Charts | Recharts or Chart.js (simple); ECharts (large); give a data-table alternative |
| Icons | Lucide or Tabler; icon-only buttons still need names |
| Fonts | `next/font/google` in Next.js, else Fontsource |

Versions drift: before pinning, run `npm view <pkg> version license peerDependencies`. Never state a version from memory. Say "unverified" where the reference does.

### 4. Tokens
Follow `references/design-tokens.md`: primitive, semantic, optional component tiers; name by role with `on-` pairs; 4px spacing base; type scale with 16px/24px body in rem; radius, motion and colour roles; light and dark values; CSS custom properties by default. Verify colour pairs with the script (use `--fg:--bg` after `=` when names start with `--`):

```bash
python3 "$S/contrast.py" "#1d4ed8" "#ffffff"
python3 "$S/contrast.py" --css tokens.css --pairs="--text:--bg,--on-primary:--primary" --level AA
python3 "$S/contrast.py" --css tokens.css --pairs="--border:--bg" --level non-text
```
Colours may be hex, `rgb()`, `hsl()`, named, `oklch()` or `oklab()` (out-of-gamut values are clipped with a note); `light-dark(A, B)` works only with `--css`. Exit 0 pass, 1 fail, 2 error. Light (`:root`) and dark contexts are checked separately.

### 5. Components
Native elements first, ARIA only to fill gaps. Build every state: default, hover, `:focus-visible`, active, disabled, loading, empty, error, selected. Define keyboard behaviour (Tab order, Enter/Space, arrows for composite widgets, Esc closes overlays). Forms, tables, empty, loading, error, toast and navigation patterns are in `references/patterns.md`; WCAG detail in `references/accessibility.md`.

### 6. Accessibility essentials (WCAG 2.2 AA)
- Text contrast 4.5:1, large text 3:1 (SC 1.4.3).
- Borders of inputs, icons, focus rings 3:1 (SC 1.4.11).
- Colour is never the only cue (SC 1.4.1).
- Visible keyboard focus (SC 2.4.7), not hidden by sticky UI (SC 2.4.11).
- Pointer targets at least 24x24 CSS px (SC 2.5.8).
- Reflow at 320 CSS px wide without two-way scroll (SC 1.4.10); text resizes to 200% (SC 1.4.4).
- Every input has a visible label, not a placeholder (SC 3.3.2); name, role, value exposed (SC 4.1.2).
- Status messages via `role="status"` or `aria-live` (SC 4.1.3).

### 7. Responsive and dark mode
Mobile-first: base styles for the smallest screen, then `min-width` queries at 640, 768, 1024, 1280, 1536 px (Tailwind set, `references/patterns.md`). Use container queries (`container-type: inline-size`) for components placed at varying widths; check browser support first (Baseline status unverified in the references). Dark mode: default to `prefers-color-scheme` with `color-scheme: light dark`, add a user override via `data-theme` on `<html>`, persist it, apply it before first paint. Honour `prefers-reduced-motion`. Token blocks: `references/design-tokens.md` section 8.

### 8. Verification
Run both scripts, fix errors, then review warnings. `uiaudit.py` scans `.html`, `.htm`, `.css`, `.jsx`, `.tsx`, `.vue` and `.svelte` (markup rules plus `<style>` blocks):

```bash
python3 "$S/uiaudit.py" src
python3 "$S/uiaudit.py" src --json --exclude "node_modules/*" --exclude "dist/*"
python3 "$S/uiaudit.py" src --strict
```
Rules: errors are img-alt, button-name, link-name, input-label, viewport-meta, outline-none (also Tailwind `outline-none`/`outline-0` with no `focus:`/`focus-visible:` token on the element); warnings are viewport-zoom, font-size-min (also Tailwind `text-[..]` under 12px), hardcoded-colors, no-dark-mode, fixed-width (also `w-[Npx]`/`min-w-[Npx]` over 1000), icon-name-unverified (button or link holding only components or `aria-hidden` elements, with no `aria-label`, `aria-labelledby` or `title`). `--exclude` is repeatable. Zero matching files prints a stderr warning (exit 0, or 1 with `--strict`). Exit 1 on errors (and on warnings with `--strict`), 2 for a bad path. Limits: heuristic; component children and dynamic props are not resolved. Not a substitute for axe or manual testing.

Visual check: if Playwright, the `webapp-testing` skill or the Playwright MCP is available, screenshot at 375, 768 and 1280 px wide in light and dark, and tab through the page by keyboard. If none is available, tell the user visual verification was not done; never claim it.

## Quality checklist
1. Brief and direction written down; existing stack reused.
2. Library choice backed by `references/libraries.md`; versions checked with `npm view`.
3. Colours come from semantic tokens, with light and dark values.
4. `contrast.py` passes for every text and UI-component pair, in both themes.
5. `uiaudit.py` reports no errors.
6. All states exist, including empty, loading and error.
7. Everything works by keyboard; focus is visible and never obscured.
8. Targets are at least 24x24 CSS px.
9. Layout holds at 320 px and at 200% text size.
10. Labels, names and status messages are programmatic, not visual only.
11. Motion respects `prefers-reduced-motion`.
12. Dark mode follows the system and offers an override.
13. Screenshots taken, or the gap reported honestly.

## Anti-patterns
- Placeholder used as the label.
- `outline: none` with no replacement focus style.
- Status shown by colour alone (red border only).
- Hard-coded hex values scattered through components.
- Fixed 1200px widths instead of fluid or container-based layout.
- A spinner for every wait (see loading table in `references/patterns.md`).
- Quoting library versions or licences from memory.
- Adding a second component library on top of an existing one.
- Disabling zoom in the viewport meta tag.
- Icon-only buttons without an accessible name.
- Toasts for errors that block progress (use inline errors).
- Claiming accessibility or visual verification that was not run.
