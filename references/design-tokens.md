# Design tokens

Reference for `ui-forge`. Values come from the public sources listed at the end (read 2026-10-17); contrast numbers were measured with ui-forge's `contrast.py`. Items marked **unverified** could not be confirmed from a primary page. Items marked "(practice, not from sources)" are general convention.

## 1. Token tiers and naming

| Tier | Job | Example | Rule |
|---|---|---|---|
| Primitive | Raw value, no meaning | `--blue-600: #1d4ed8` | Never used directly in components |
| Semantic | Role in the UI | `--color-primary` -> `--blue-600` | Switched per theme; components read these |
| Component | One component's decisions | `--button-bg: var(--color-primary)` | Optional; add only when a component needs its own knob |

- Name by role, not by value: `--color-text-muted`, not `--color-gray`. Pair every fill with an `on-` token (`primary` / `on-primary`), as Material 3 does [5][6].
- Radix gives each of its 12 steps a fixed job, which is a good model for primitives [7]. Primer groups semantic names as `fgColor-*`, `bgColor-*`, `borderColor-*` [9].
- **DTCG format status:** the W3C Design Tokens Community Group format is a Draft Community Group Report dated 8 September 2026. It is not a W3C Standard; latest published version is 2025.10; it asks not to be cited as authoritative [19]. If you emit JSON tokens, use `$value`, `$type`, `$description`, aliases like `{color.primary}`; label the file as an unstable draft format. Types: color, dimension, fontFamily, fontWeight, duration, cubicBezier, number, plus composites (shadow, typography, border, transition) [19].
- Default output for web work: CSS custom properties (section 8). Emit DTCG JSON only when asked.

## 2. Type scale

| Token | Size / line height | Backing |
|---|---|---|
| `--text-xs` | 12px / 16px | Tailwind text-xs; M3 Body Small 12/16; Carbon label-01 12/16 [1][3][5] |
| `--text-sm` | 14px / 20px | Tailwind text-sm; M3 Body Medium 14/20; Carbon body-01 14/20 [1][3][5] |
| `--text-base` | 16px / 24px | Tailwind text-base (line-height 1.5); M3 Body Large 16/24; Carbon body-02 16/24 [1][3][5] |
| `--text-lg` | 18px / 28px | Tailwind text-lg (1.75rem line) [1] |
| `--text-xl` | 20px / 28px | Tailwind text-xl; Carbon heading-03 20/28 [1][3] |
| `--text-2xl` | 24px / 32px | Tailwind text-2xl; M3 Headline Small 24/32 [1][5] |
| `--text-3xl` | 30px / 36px | Tailwind text-3xl [1] |
| `--text-4xl` | 36px / 40px | Tailwind text-4xl; M3 Display Small is 36/44 [1][5] |

- Body default is 16px / 24px; all three systems agree [1][3][5]. Use rem so user font-size settings scale.
- Smallest sizes seen in the systems: 11px (M3 Label Small), 12px (Tailwind, Carbon, M3 Body Small) [3][5]. Use 12px only for labels and helper text, never primary reading text (practice, not from sources). Apple's 17pt body and 11pt floor are **unverified** (snippet only).
- M3 role names (display, headline, title, body, label; large/medium/small) are a good naming vocabulary for a Material-style design [5]. Carbon's productive set (14px body) suits dense product UI, its expressive set (16px body) suits editorial pages [3]. M3 values are the `v0_192` snapshot; current M3 Expressive values are **unverified**.
- Line-length guidance: not sourced. Do not cite a character count.
- Text must survive WCAG text-spacing overrides and 200% resize; see `accessibility.md`.

## 3. Spacing

Base unit 4px (`0.25rem`, Tailwind `--spacing`) [1]; Carbon uses multiples of 2/4/8 up to 160px: 2, 4, 8, 12, 16, 24, 32, 40, 48, 64, 80, 96, 160 [2].

| Token | Value | Token | Value |
|---|---|---|---|
| `--space-1` | 4px | `--space-6` | 24px |
| `--space-2` | 8px | `--space-8` | 32px |
| `--space-3` | 12px | `--space-12` | 48px |
| `--space-4` | 16px | `--space-16` | 64px |

The subset is my inference from Tailwind and Carbon; no source mandates it. Minimum pointer target: 24 x 24 CSS px (WCAG 2.2 SC 2.5.8, AA) [18]. Apple's 44pt is **unverified**.

## 4. Radius and elevation

| Token | Value | Backing |
|---|---|---|
| `--radius-sm` | 4px | Tailwind sm 0.25rem; M3 extra-small 4px [1][5] |
| `--radius-md` | 8px | Tailwind lg 0.5rem; M3 small 8px [1][5] |
| `--radius-lg` | 12px | Tailwind xl 0.75rem; M3 medium 12px [1][5] |
| `--radius-xl` | 16px | Tailwind 2xl 1rem; M3 large 16px [1][5] |
| `--radius-full` | 9999px | M3 full [5] |

M3 extra-large is 28px; Tailwind goes to 3xl 24px and 4xl 32px [1][5]. A separate M3 docs example showed different values; the `v0_192` file may lag current M3 (**unverified**).

Elevation levels (M3 `v0_192`): level0 0dp, level1 1dp, level2 3dp, level3 6dp, level4 8dp, level5 12dp [5]. Shadow CSS for them was not read. Primer names its shadows `resting-xsmall/small/medium`, `floating-small/medium/large/xlarge`, `inset` [9]. Recommended: 3 or 4 levels (flat, resting, floating, overlay); in dark themes express elevation with a lighter surface (`surface` -> `surface-raised`) rather than only shadow. That dark-theme advice is an inference; the M2 overlay percentages (5% to 16%) are **unverified** (search snippet only).

## 5. Motion

| Token | Value | Use | Backing |
|---|---|---|---|
| `--duration-fast` | 100ms | Hover, press, toggles | Carbon fast-01/02 70/110ms; Atlassian xshort 100ms [4][14] |
| `--duration-base` | 200ms | Menus, small expansions, toasts | Carbon moderate 150/240ms; Atlassian medium 200ms [4][14] |
| `--duration-slow` | 400ms | Large expansions, page-level | Carbon slow-01 400ms; Atlassian xlong 400ms [4][14] |

- Ranges 50-150 / 150-250 / 400-600ms are my cross-system inference, not a single source statement.
- Entrances ease-out, exits ease-in, in-place moves ease-in-out; exits 50-100ms shorter than entrances [14].
- Curves (Carbon productive) [4]: standard `cubic-bezier(0.2, 0, 0.38, 0.9)`, entrance `(0, 0, 0.38, 0.9)`, exit `(0.2, 0, 1, 0.9)`. M3 `v0_192`: standard `(0.2, 0, 0, 1)`, emphasized-decelerate `(0.05, 0.7, 0.1, 1)`, emphasized-accelerate `(0.3, 0, 0.8, 0.15)` [5]. M3 duration token-name mapping is **unverified**.
- **Reduced motion:** keep the default animation and override it inside `@media (prefers-reduced-motion: reduce)` placed later in the cascade; remove or replace non-essential motion [15]. The CSS block zeroes the duration tokens; also swap large slides/parallax for a fade.

## 6. Color roles

| Role token | Job | Radix step (light / dark follow the same steps) | M3 analogue |
|---|---|---|---|
| `--color-bg` | Page background | 1 | `background` / `surface` |
| `--color-surface` | Cards, sidebars, striped rows | 2 | `surface-container-low` |
| `--color-surface-raised` | Popovers, dialogs, elevated cards | 3 (UI element background) | `surface-container-high` |
| `--color-text` | Primary text | 12 | `on-surface` |
| `--color-text-muted` | Secondary text, helper text | 11 | `on-surface-variant` |
| `--color-border` | Control borders (needs 3:1) | 7-8 (interactive borders) | `outline` |
| `--color-primary` / `-on-primary` | Main action fill and its label | 9 | `primary` / `on-primary` |
| `--color-focus-ring` | Focus indicator | 7 per Radix; here a solid accent for 3:1 | n/a |
| `--color-danger` / `-on-danger` | Errors, destructive | 9 of a red scale | `error` / `on-error` |
| `--color-success`, `--color-warning` (+ `on-`) | Status | 9 of green / amber scales | no M3 base role (tertiary is generic) |

Radix steps: 1-2 backgrounds, 3-5 component states, 6-8 borders, 9-10 solid, 11-12 text [7]. M3 role names from [6]; the M3 usage descriptions for `surface-container-*` and `outline` were not readable (**unverified**), so the M3 column is name-level mapping only. Radix step 6 is a subtle separator and will fail 3:1; a control border must come from step 7-8 or darker [7] and be verified.

Dark mode guidance: offer it as a user choice and respect the OS setting; light mode reads better for most users with small text [13]. Use a dark grey base rather than `#000` (inference; primary source **unverified**). Colors are never the only signal: pair danger/success with an icon or text (see `accessibility.md`).

## 7. Mechanics for themes

| Mechanism | Note | Source |
|---|---|---|
| `@media (prefers-color-scheme: dark)` | Baseline widely available since Jan 2020 | [10] |
| `color-scheme: light dark` on `:root` | Native controls, scrollbars and default colors adapt | [11] |
| `color-scheme: only light` | Opts out of browser forced dark (e.g. Chrome Auto Dark) | [11] |
| `light-dark(a, b)` | Baseline 2024 (since May 2024); needs `color-scheme` set | [12] |

Optional `light-dark()` variant: `:root { color-scheme: light dark; --color-bg: light-dark(#ffffff, #12151a); }` halves the declarations but cannot express a user override that differs from the OS unless you also set `color-scheme: light` / `dark` on `[data-theme]`. `contrast.py` reads `oklch()`, `oklab()`, `hsl()`, `rgb()`, hex and named colours, and evaluates `light-dark(A, B)` as A in the light context and B in dark contexts, but only in `--css` mode (single-colour mode rejects it). The explicit blocks below are the ones whose numbers were measured.

## 8. Complete example

```css
:root,
[data-theme="light"] {
  color-scheme: light dark;   /* both schemes supported; UA controls follow the OS */
  --color-bg: #ffffff;
  --color-surface: #f4f5f7;
  --color-surface-raised: #ffffff;
  --color-text: #14171c;
  --color-text-muted: #4a5160;
  --color-border: #7a8294;
  --color-primary: #1d4ed8;
  --color-on-primary: #ffffff;
  --color-focus-ring: #1d4ed8;
  --color-danger: #b42318;
  --color-on-danger: #ffffff;
  --color-success: #0b6b3a;
  --color-on-success: #ffffff;
  --color-warning: #8a5300;
  --color-on-warning: #ffffff;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --color-bg: #12151a;
    --color-surface: #1a1e25;
    --color-surface-raised: #232833;
    --color-text: #eceef2;
    --color-text-muted: #aab1bf;
    --color-border: #7b8599;
    --color-primary: #8ab4ff;
    --color-on-primary: #0b1220;
    --color-focus-ring: #8ab4ff;
    --color-danger: #ff8f85;
    --color-on-danger: #1a0606;
    --color-success: #5fd08f;
    --color-on-success: #04150b;
    --color-warning: #f0b44c;
    --color-on-warning: #1f1400;
  }
}
[data-theme="dark"] {
  color-scheme: dark;
  --color-bg: #12151a;
  --color-surface: #1a1e25;
  --color-surface-raised: #232833;
  --color-text: #eceef2;
  --color-text-muted: #aab1bf;
  --color-border: #7b8599;
  --color-primary: #8ab4ff;
  --color-on-primary: #0b1220;
  --color-focus-ring: #8ab4ff;
  --color-danger: #ff8f85;
  --color-on-danger: #1a0606;
  --color-success: #5fd08f;
  --color-on-success: #04150b;
  --color-warning: #f0b44c;
  --color-on-warning: #1f1400;
}
[data-theme="light"] { color-scheme: light; }   /* user override beats the OS */

/* Non-color tokens (scheme independent) */
:root {
  --space-1: 0.25rem; --space-2: 0.5rem; --space-3: 0.75rem; --space-4: 1rem;
  --space-6: 1.5rem; --space-8: 2rem; --space-12: 3rem; --space-16: 4rem;
  --radius-sm: 4px; --radius-md: 8px; --radius-lg: 12px; --radius-xl: 16px; --radius-full: 9999px;
  --font-size-body: 1rem;  --line-height-body: 1.5rem;
  --duration-fast: 100ms; --duration-base: 200ms; --duration-slow: 400ms;
  --ease-enter: cubic-bezier(0, 0, 0.38, 0.9);   /* Carbon productive entrance */
  --ease-exit: cubic-bezier(0.2, 0, 1, 0.9);     /* Carbon productive exit */
  --ease-standard: cubic-bezier(0.2, 0, 0.38, 0.9);
}
@media (prefers-reduced-motion: reduce) {
  :root { --duration-fast: 0ms; --duration-base: 0ms; --duration-slow: 0ms; }
}
```

### Measured contrast

| Pair | Light | Dark |
|---|---|---|
| text / bg | 17.96 | 15.75 |
| text-muted / bg | 7.96 | 8.49 |
| text / surface | 16.47 | 14.39 |
| text-muted / surface | 7.30 | 7.76 |
| text-muted / surface-raised | 7.96 | 6.85 |
| on-primary / primary | 6.70 | 8.96 |
| on-danger / danger | 6.57 | 8.88 |
| on-success / success | 6.61 | 9.76 |
| on-warning / warning | 6.33 | 9.79 |
| danger / bg | 6.57 | 8.29 |
| border / bg (non-text) | 3.85 | 4.93 |
| border / surface (non-text) | 3.53 | 4.50 |
| border / surface-raised (non-text) | 3.85 | 3.98 |
| focus-ring / bg (non-text) | 6.70 | 8.76 |
| focus-ring / surface-raised (non-text) | 6.70 | 7.07 |

All text pairs are at least 4.5:1 (WCAG 1.4.3) and all border and focus-ring pairs at least 3:1 (1.4.11) [W1]. Pairs with `success`, `warning`, `primary`, `text` on `surface-raised`, and `focus-ring` on `surface` were also run and pass; they are omitted from the table for length.

### Check it yourself

Save the block as `tokens.css` (define `S` as in SKILL.md), then both must exit 0:

```bash
python3 "$S/contrast.py" --css tokens.css --pairs "color-text:color-bg,color-text-muted:color-bg,color-text:color-surface,color-text-muted:color-surface,color-text:color-surface-raised,color-text-muted:color-surface-raised,color-on-primary:color-primary,color-on-danger:color-danger,color-on-success:color-success,color-on-warning:color-warning,color-primary:color-bg,color-danger:color-bg,color-success:color-bg,color-warning:color-bg"
python3 "$S/contrast.py" --css tokens.css --level non-text --pairs "color-border:color-bg,color-border:color-surface,color-border:color-surface-raised,color-focus-ring:color-bg,color-focus-ring:color-surface,color-focus-ring:color-surface-raised"
```

Run it again after changing any color. Opacity, hover/disabled states and text over images are not covered by these pairs.

## Sources

All sources read 2026-10-17.

1. Tailwind CSS v4.3 docs (theme, font-size, responsive-design). https://tailwindcss.com/docs/theme . As of 2026-10-17.
2. Carbon, spacing. https://carbondesignsystem.com/guidelines/spacing/overview/ . Updated Sep 30, 2026.
3. Carbon, type sets. https://carbondesignsystem.com/elements/typography/type-sets/ . Updated Sep 29, 2026.
4. Carbon, motion. https://carbondesignsystem.com/elements/motion/overview/ . Updated Aug 12, 2026.
5. Material Web tokens `versions/v0_192` (typescale, shape, elevation, motion). https://github.com/material-components/material-web/tree/main/tokens/versions/v0_192 . Snapshot 2023-era; read 2026-10-17.
6. Material Web `_md-sys-color.scss`. https://github.com/material-components/material-web/blob/main/tokens/_md-sys-color.scss . Read 2026-10-17.
7. Radix Colors, understanding the scale. https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale . Undated; read 2026-10-17.
9. GitHub Primer, color primitives. https://primer.style/product/primitives/color/ . Undated; read 2026-10-17.
10. MDN prefers-color-scheme. https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-color-scheme . Modified 2026-08-04.
11. MDN color-scheme. https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme . Modified 2026-07-21.
12. MDN light-dark(). https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/light-dark . Modified 2026-04-18.
13. NN/g, dark mode. https://www.nngroup.com/articles/dark-mode/ . Published 2020-02-02.
14. Atlassian, applying motion. https://atlassian.design/foundations/motion/applying-motion . Copyright 2026, undated.
15. MDN prefers-reduced-motion. https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion . Modified 2026-06-10.
18. W3C, Understanding SC 2.5.8. https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html . Updated 11 May 2026.
19. W3C DTCG, Format draft. https://www.designtokens.org/TR/drafts/format/ . Draft 8 September 2026; latest published 2025.10.
W1. WCAG 2.2 Understanding 1.4.3 and 1.4.11 (thresholds 4.5:1 and 3:1). https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html ; https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html . Read 2026-10-17.

Reference numbers 1-19 follow the research file; 8, 16, 17 and 20-27 are unused here.
