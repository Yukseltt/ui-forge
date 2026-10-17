# Libraries reference: components, styling, charts, icons, fonts

Use this file to pick a stack when the repo has no decision yet. Read the comparison tables, then the decision guide. Every fact that can go stale carries a source tag (`[R n]` = React-library sources, `[T n]` = styling/charts/icons/fonts sources; see Sources) and an as-of date.

**Versions drift.** All figures below are as of 2026-10-17. Before pinning, run `npm view <pkg> version` (and `npm view <pkg> license peerDependencies`) and compare. Star counts and push dates are omitted or approximate on purpose. "unverified" means the research could not confirm it from a fetched primary source; do not treat it as a negative either.

## React component libraries (as of 2026-10-17)

| Name | Package | Version (date) | License | Maintenance signal | Accessibility story | Best fit |
|---|---|---|---|---|---|---|
| shadcn/ui | `shadcn` CLI; source copied into repo | 4.22.0 (2026-10-16) | MIT | Repo pushed 2026-10-17 [R1][R2]; Base UI became default Jul 2026 per changelog [R3] | Inherits from Radix or Base UI; docs claim accessible, no detail [R1] | Own-the-code systems on Tailwind |
| Radix Primitives | `radix-ui` or `@radix-ui/react-*` | 1.8.1 (2026-10-12) | MIT | Pushed 2026-10-14 [R4][R5] | WAI-ARIA APG, keyboard, focus; screen-reader tested; you still supply labels [R6][R7] | Unstyled behaviour layer |
| Radix Themes | `@radix-ui/themes` | 3.3.0 (2026-01-31) | MIT | Last push 2026-04-11, oldest of active kits; check first [R5][R8] | Built on Radix primitives [R8] | Pre-styled app UI without Tailwind |
| Mantine | `@mantine/core` | 9.7.3 (2026-10-17) | MIT | Pushed 2026-10-17 [R9][R10] | Tagline claim only, no detail [R11] | Full styled kit with hooks; needs React 19.2+ |
| MUI Material | `@mui/material` | 9.5.0 (2026-10-09) | MIT | Pushed 2026-10-17 [R12][R13] | unverified | Material Design apps; largest community |
| Base UI | `@base-ui/react` | 1.9.0 (2026-10-09) | MIT | Pushed 2026-10-17 [R14][R15] | WAI-ARIA patterns, cross-browser testing claimed [R17] | Unstyled base for custom systems |
| Chakra UI | `@chakra-ui/react` | 3.37.0 (2026-08-28) | MIT | Pushed 2026-10-17 [R18][R19] | unverified | Props-based theming; Emotion runtime today [R20] |
| Ant Design | `antd` | 6.6.6 (2026-10-12) | MIT | Pushed 2026-10-17 [R21][R22] | unverified (no a11y notes on fetched page) | Enterprise admin, data-heavy UIs |
| Headless UI | `@headlessui/react` | 2.2.10 (2026-04-07) | MIT | Last push 2026-04-13 [R24][R25] | "Fully accessible" claim only [R26] | Tailwind menus, dialogs, comboboxes |
| React Aria | `react-aria-components` | 1.22.1 (2026-10-09) | Apache-2.0 | Pushed 2026-10-16 [R27][R28] | Follows WAI-ARIA APG; tested with many screen readers [R29] | Accessibility-first custom systems |
| React Spectrum | `@react-spectrum/provider` (v3) | 3.11.1 (2026-05-28) | Apache-2.0 | Same repo as React Aria [R28] | unverified | Adobe Spectrum look |
| Ark UI | `@ark-ui/react` | 5.39.3 (2026-10-05) | MIT | Pushed 2026-10-17 [R33][R34] | unverified (docs 404 at fetch) | Headless, framework-agnostic |
| Park UI | `@park-ui/cli` (copies components) | 1.0.1 (2025-11-20) | MIT | Last push 2026-04-10; low activity [R30][R31] | Inherits from Ark UI; not verified | Starter on Ark + Panda CSS |
| HeroUI | `@heroui/react` | 3.2.6 (2026-09-17) | CONFLICT: MIT on npm, Apache-2.0 on GitHub [R35][R36] | Pushed 2026-10-17 [R36] | unverified; v2 used React Aria [R37] | Tailwind v4 kit, React 19 only |

Licence is the npm `license` field unless noted. Do not recommend HeroUI where licence matters until someone reads the repo LICENSE.

### React peer ranges (npm, as of 2026-10-17)

| Library | React peer range | RSC / Next.js |
|---|---|---|
| Mantine 9 | `^19.2.0` [R9] | Next.js templates; SSR needs `ColorSchemeScript` [R11] |
| MUI Material 9 | `^17 \|\| ^18 \|\| ^19` [R12] | unverified |
| Base UI | `^17 \|\| ^18 \|\| ^19` [R14] | unverified |
| Chakra UI 3 | `>=18` [R18] | Next.js guides exist [R20] |
| Ant Design 6 | `>=18` [R21]; React 16/17 dropped [R23] | unverified |
| Headless UI 2 | `^18 \|\| ^19` [R24] | unverified |
| Ark UI | `>=18` [R33] | unverified |
| HeroUI 3 | `>=19` [R35] | unverified |
| Radix, Radix Themes, React Aria | 16.8+ through 19 [R5][R8][R27] | unverified |

Notes: shadcn follows the chosen primitive and supports Tailwind v4 [R3]. Park UI requirement unverified [R32]. `@mui/base` last published 5.0.0-beta.70 on 2025-03-17 [R38]; Base UI as its successor is unverified.

## Styling approaches (as of 2026-10-17)

| Name | Package | Version (date) | License | Maintenance signal | Accessibility story | Best fit |
|---|---|---|---|---|---|---|
| Tailwind CSS | `tailwindcss` | 4.3.3 (2026-07-16) | MIT | Active; v4.0 on 2025-01-22; CSS-first `@theme` [T1][T2] | None built in; baseline Chrome 111, Safari 16.4, Firefox 128 [T3] | Utility-first apps |
| daisyUI | `daisyui` | 5.7.50 (2026-10-13) | MIT per npm | Active; 68 components; Tailwind v4 plugin [T1][T22] | unverified | Themed component classes on Tailwind |
| Open Props | `open-props` | 1.7.23 (2026-01-31) | MIT | Stable cadence [T1][T23] | Tokens only; n/a | Token-only CSS custom properties |
| Bootstrap | `bootstrap` | 5.3.8 (2025-08-26) | MIT | Slower cadence; no v6 seen [T1] | unverified | Classic component framework, non-Tailwind teams |
| Custom properties + modern CSS | none | n/a (MDN, 2026-10-17) | n/a | Baseline, see below [T4-T8] | You own it | Zero-dependency projects, tokens on `:root` |
| vanilla-extract | `@vanilla-extract/css` | 1.21.3 (2026-10-08) | MIT | Active [T1] | n/a | Typed zero-runtime styles |
| Panda CSS | `@pandacss/dev` | 2.2.0 (2026-10-09) | MIT | Active; major 2 [T1] | n/a | Build-time type-safe styling |
| CSS Modules | n/a | not checked | n/a | unverified | n/a | Scoped classes in a bundler |

Modern CSS Baseline per MDN (read 2026-10-17; re-check the badge before shipping): `@layer` widely available since Mar 2022 [T6]; `:has()` Dec 2023 [T8]; `color-mix()` May 2023 [T7]; `oklch()` May 2023 [T4]; `light-dark()` only newly available (May 2024) [T5]; container queries unverified [T9].

### Non-React options (as of 2026-10-17)

| Name | Package | Version (date) | License | Maintenance signal | Accessibility story | Best fit |
|---|---|---|---|---|---|---|
| shadcn-vue | `shadcn-vue` | 2.8.2 (2026-08-08) | MIT per npm | Copy-paste source; underlying headless lib not confirmed [T1][T24] | unverified | Vue, own-the-code |
| Vuetify | `vuetify` | 4.2.6 (2026-10-14) | MIT per npm | Active [T1] | unverified | Vue, Material Design |
| PrimeVue | `primevue` | 5.0.2 (2026-09-29) | "SEE LICENSE IN LICENSE.md" (read repo first) | Active release [T1][T25] | unverified | Vue component suite, after licence check |
| Bits UI | `bits-ui` | 2.19.5 (2026-10-03) | MIT per npm | Active [T1][T26] | Headless primitives; details unverified | Svelte 5, unstyled, works with Tailwind |

## Charts (as of 2026-10-17)

| Name | Package | Version (date) | License | Maintenance signal | Accessibility story | Best fit |
|---|---|---|---|---|---|---|
| Recharts | `recharts` | 3.10.1 (2026-07-25) | MIT | Active [T1] | unverified (docs 404) | React dashboards, SVG |
| Chart.js | `chart.js` | 4.5.1 (2025-10-13) | MIT | No newer release seen [T1] | Canvas `role="img"` + `aria-label`; nested HTML fallback is read, plain text is not [T20] | Simple 2D, framework-agnostic |
| Apache ECharts | `echarts` | 6.1.0 (2026-05-19) | Apache-2.0 | Active [T1] | `aria` option exists; details unverified [T27] | Large interactive, many types |
| Nivo | `@nivo/core` | 0.99.0 (2025-05-23) | MIT | No newer release seen [T1] | unverified | React on D3, declarative |
| Visx | `@visx/visx` | 4.0.0 (2026-06-11) | MIT | Active [T1] | unverified | Low-level custom charts |
| Observable Plot | `@observablehq/plot` | 0.6.17 (2025-02-14) | ISC | No newer release seen [T1] | unverified | Exploratory viz |
| Tremor | `@tremor/react` | 3.18.7 (2025-01-13) | Apache-2.0 | Last npm release 2025-01; activity unconfirmed [T1][T21] | unverified | Dashboard components; check activity first |

## Icons (as of 2026-10-17)

| Name | Package | Version (date) | License | Maintenance signal | Accessibility story | Best fit |
|---|---|---|---|---|---|---|
| Lucide | `lucide-react`, `lucide` | 1.59.0 (2026-10-17) | ISC | Active; 1,891 icons [T1][T10] | unverified | Default pick for shadcn-style stacks (fit is a judgement, not sourced) |
| Heroicons | `@heroicons/react` | 2.2.0 (2024-11-18) | MIT | Release about 2 years old; 316 icons, 4 styles [T1][T11] | unverified | Small Tailwind-adjacent set |
| Phosphor | `@phosphor-icons/react` | 2.1.10 (2025-05-22) | MIT | ~1,248 icons (inferred, not stated) [T1][T14] | unverified | Multi-weight sets |
| Tabler Icons | `@tabler/icons-react` | 3.49.0 (2026-10-05) | MIT (free set) | Most active in npm terms; 6,238 icons [T1][T12] | unverified | Large coverage |
| Material Symbols | Google Fonts / font | n/a | Apache-2.0 | Variable axes: weight 100-700, fill 0-100, grade -50..200, optical size 20-48 [T13] | unverified | Material look, variable weight |
| Radix Icons | `@radix-ui/react-icons` | 1.3.2 (2024-11-14) | MIT | Release about 2 years old; count unverified [T1][T28] | unverified | Small UI set with Radix |

## Fonts (as of 2026-10-17)

| Name | Package | Version (date) | License | Maintenance signal | Accessibility story | Best fit |
|---|---|---|---|---|---|---|
| Inter | `@fontsource/inter` or `next/font/google` | 5.3.0 (2026-07-19) | OFL-1.1 | Variable per next/font docs [T1][T18] | n/a | General UI text |
| Geist | `@fontsource/geist` or `next/font/google` | 5.3.0 (2026-07-19) | SIL OFL | Variable; Sans, Mono, Pixel [T1][T15] | n/a | Modern UI/code pairing |
| IBM Plex | `@fontsource/ibm-plex-sans` | 5.3.0 (2026-07-19) | SIL OFL 1.1 | Variable status unverified [T1][T16] | n/a | Sans, Serif, Mono, Condensed family |
| Source Sans 3 | `@fontsource/source-sans-3` | 5.3.1 (2026-10-11) | OFL-1.1 | Variable files in release [T1][T17] | n/a | Neutral text face |
| System stack | none | n/a | n/a | No download; stack is standard practice (inferred, no source) | n/a | Zero-request fallback |

Loading: `next/font/google` downloads at build time and self-hosts, with no browser requests to Google; `display` defaults to `swap` [T18]. Fontsource packages self-host in any bundler [T1]. `font-display: optional` avoids late swaps [T19]. Prefer variable fonts to cut file count [T18].

## Decision guide

| Situation | Recommended choice | Why | Watch out |
|---|---|---|---|
| Repo already has a design system or component library | Use it; extend its tokens | Consistency beats a fresh pick (project rule, not sourced) | Do not add a second kit alongside it |
| React + Tailwind, want owned, editable code | shadcn/ui | Source is copied into the repo; themes via CSS variables; Tailwind v4 supported [R1][R3] | You own upkeep; backend (Radix vs Base UI) now defaults to Base UI [R3] |
| Strongest accessibility primitives, custom look | React Aria Components or Radix; Base UI (a11y per its docs, unverified) | Documented WAI-ARIA APG conformance [R6][R17][R29] | Radix still needs labels from you [R6]; Base UI a11y depth beyond the docs claim unverified |
| Enterprise, data-heavy admin | Ant Design or MUI | Ant targets enterprise sets [R23]; MUI has the largest community [R12] | Ant and MUI a11y and styling engine unverified; confirm against your WCAG target |
| Batteries-included styled kit with hooks | Mantine | Components plus hooks, Styles API [R11] | Requires React 19.2+ [R9] |
| Styled kit without Tailwind | Radix Themes or Mantine | One global CSS import, theme props [R8] | Radix Themes push cadence slowed (2026-04-11) |
| Tailwind plugin for quick themed components | daisyUI | Class-based components on Tailwind v4 [T22] | Accessibility not documented in the sources; test it |
| No framework, plain HTML/CSS | Vanilla CSS + custom properties (optionally Open Props tokens) | Zero dependency; `@layer`, `:has`, `color-mix`, `oklch` are widely available [T4-T8] | `light-dark()` only newly available [T5]; verify browser targets |
| Vue | shadcn-vue (owned code) or Vuetify (Material) | Copy-paste model [T24]; Material framework [T1] | Check PrimeVue licence before use [T25] |
| Svelte | Bits UI + Tailwind or own CSS | Headless Svelte 5 primitives [T26] | A11y details unverified |
| Charts in React, simple | Recharts or Chart.js | Both MIT, active or stable [T1] | Recharts a11y unverified; Chart.js needs ARIA fallback you write [T20] |
| Charts, large/interactive | ECharts | Broadest chart set, Apache-2.0 [T1] | `aria` details unverified [T27]; provide a data table alternative |
| Icons | Lucide or Tabler | Permissive licences, actively released [T1][T10][T12] | Icon-only buttons still need accessible names (WCAG practice, not sourced) |
| Fonts, Next.js | `next/font/google` | Self-hosted at build, no Google requests [T18] | Pick `swap` for body, `optional` for decorative [T18][T19] |
| Fonts, other bundlers | Fontsource | npm-installed, self-hosted [T1] | Check variable availability per family |

## Not verified / to check

- MUI and Ant Design styling engine and accessibility; Chakra, Ark, HeroUI accessibility.
- RSC support for most libraries.
- HeroUI licence conflict; PrimeVue licence; Tremor activity after 2025-01.
- Container queries Baseline; ECharts aria details; chart libraries other than Chart.js on accessibility.
- Park UI React requirement; Base UI as MUI Base successor; shadcn-vue headless base.

## Sources

React-library sources (all as of 2026-10-17):

- R1 https://ui.shadcn.com/docs
- R2 https://registry.npmjs.org/shadcn ; https://api.github.com/repos/shadcn-ui/ui
- R3 https://ui.shadcn.com/docs/changelog
- R4 https://registry.npmjs.org/radix-ui
- R5 https://api.github.com/repos/radix-ui/primitives
- R6 https://www.radix-ui.com/primitives/docs/overview/introduction
- R7 https://www.radix-ui.com/primitives/docs/overview/accessibility
- R8 https://www.radix-ui.com/themes/docs/overview/getting-started ; npm `@radix-ui/themes` ; https://api.github.com/repos/radix-ui/themes
- R9 https://registry.npmjs.org/@mantine/core
- R10 https://api.github.com/repos/mantinedev/mantine
- R11 https://mantine.dev/getting-started/
- R12 https://registry.npmjs.org/@mui/material ; https://mui.com/material-ui/getting-started/
- R13 https://api.github.com/repos/mui/material-ui
- R14 https://registry.npmjs.org/@base-ui/react
- R15 https://api.github.com/repos/mui/base-ui
- R16 https://base-ui.com/react/overview/quick-start
- R17 https://base-ui.com/react/overview/about
- R18 https://registry.npmjs.org/@chakra-ui/react
- R19 https://api.github.com/repos/chakra-ui/chakra-ui
- R20 https://chakra-ui.com/docs/get-started/installation
- R21 https://registry.npmjs.org/antd
- R22 https://api.github.com/repos/ant-design/ant-design
- R23 https://ant.design/docs/react/introduce
- R24 https://registry.npmjs.org/@headlessui/react
- R25 https://api.github.com/repos/tailwindlabs/headlessui
- R26 https://headlessui.com/
- R27 https://registry.npmjs.org/react-aria-components
- R28 https://api.github.com/repos/adobe/react-spectrum ; https://registry.npmjs.org/@react-spectrum/provider
- R29 https://react-aria.adobe.com/
- R30 https://api.github.com/repos/chakra-ui/park-ui
- R31 https://registry.npmjs.org/@park-ui/cli
- R32 https://park-ui.com/
- R33 https://registry.npmjs.org/@ark-ui/react
- R34 https://api.github.com/repos/chakra-ui/ark (ark-ui.com docs 404 at fetch)
- R35 https://registry.npmjs.org/@heroui/react
- R36 https://api.github.com/repos/heroui-inc/heroui
- R37 https://heroui.com/docs/react/getting-started
- R38 https://registry.npmjs.org/@mui/base

Styling/charts/icons/fonts sources (all as of 2026-10-17):

- T1 npm registry metadata, https://registry.npmjs.org/<pkg> for every package named in the tables above
- T2 https://tailwindcss.com/blog/tailwindcss-v4
- T3 https://tailwindcss.com/docs/compatibility
- T4 https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/oklch
- T5 https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/light-dark
- T6 https://developer.mozilla.org/en-US/docs/Web/CSS/@layer
- T7 https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/color-mix
- T8 https://developer.mozilla.org/en-US/docs/Web/CSS/:has
- T9 https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_containment/Container_queries (truncated)
- T10 https://lucide.dev/
- T11 https://heroicons.com/
- T12 https://tabler.io/icons
- T13 https://github.com/google/material-design-icons
- T14 https://github.com/phosphor-icons/core
- T15 https://vercel.com/font
- T16 https://github.com/IBM/plex
- T17 https://github.com/adobe-fonts/source-sans
- T18 https://nextjs.org/docs/app/api-reference/components/font (updated 2026-09-24)
- T19 https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/font-display
- T20 https://www.chartjs.org/docs/latest/general/accessibility.html
- T21 https://github.com/tremorlabs/tremor
- T22 https://daisyui.com/
- T23 https://open-props.style/
- T24 https://www.shadcn-vue.com/docs/introduction
- T25 https://primevue.org/ (redirects to primevue.dev, not fetched)
- T26 https://www.bits-ui.com/docs/getting-started
- T27 https://echarts.apache.org/handbook/en/best-practices/accessibility/ (404 at fetch)
- T28 https://www.radix-ui.com/icons
