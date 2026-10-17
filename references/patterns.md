# UI patterns

Reference for `ui-forge`. Grounded in the public sources listed at the end (read 2026-10-17). Anything marked **unverified** has no primary source; "(practice, not from sources)" is general convention, kept minimal. Numbers in brackets point to Sources at the end.

## 1. Layout and breakpoints

Breakpoints (mobile-first: write base styles for the smallest screen, add `min-width` queries upward) [1][2]:

| Name | Tailwind min-width | Carbon width | Carbon columns | Carbon margin |
|---|---|---|---|---|
| base / small | none (below 640px) | 320px | 4 | 0 |
| sm / medium | 640px (40rem) | 672px | 8 | 16px |
| md | 768px (48rem) | n/a | n/a | n/a |
| lg / large | 1024px (64rem) | 1056px | 16 | 16px |
| xl / x-large | 1280px (80rem) | 1312px | 16 | 16px |
| 2xl / max | 1536px (96rem) | 1584px | 16 | 24px |

Carbon gutter is 32px total (16px padding each side) [2]. Rows in this table are matched by order for comparison only; the two systems do not align exactly.

| Item | Do | Avoid | Source |
|---|---|---|---|
| Queries | Start with Tailwind's 640/768/1024/1280/1536 `min-width` set; style the smallest screen first | `max-width` desktop-first overrides as the default | [1] |
| Grid | 4 columns on small, 8 on medium, 16 from large (Carbon), 4px-based spacing inside | Inventing a column count per page | [2] |
| Container queries | Set `container-type: inline-size` on the parent, then `@container (width > 700px) { ... }`; name containers with `container-name`; use `cqi`/`cqw` units. Use for components that live in sidebars and main areas alike | Viewport media queries for a reusable card that is placed in different widths | [3] |
| Container max width | Cap content width on large screens (Carbon's max breakpoint is 1584px) | Full-bleed text lines on wide screens; no specific px for a prose max-width is sourced | [2] |
| Other systems | Treat M3 window classes, Primer and Atlassian breakpoints as unverified | Quoting them | n/a |

MDN Baseline status for container queries was not captured (**unverified**); check before relying on it for old browsers [3].

## 2. Navigation

| Do | Avoid | Source |
|---|---|---|
| Test labels and structure with tree tests and card sorts; separate IA problems from placement problems with click tests | Assuming a navigation label is clear because it is clear to the team | [10] |
| Put key links where users look for navigation | Low-placed related links that read as ads and go unnoticed | [10] |
| Pick the mobile pattern (hamburger, tab bar, drawer) deliberately and test it | Citing a rule for hamburger vs tab bar: there is no verified source for it (**unverified**) | n/a |

Keep a visible current-page indicator and a "skip to main" link (practice, not from sources; see `accessibility.md` for bypass blocks).

## 3. Forms

| Do | Avoid | Source |
|---|---|---|
| Visible label above the input; short, sentence case, no trailing colon | Placeholder as label or hint (disappears on typing, poor contrast) | [4] |
| Full-width inputs by default; fixed character widths (20, 10, 5, 4, 3, 2) for known-length data such as postcodes | One width for every field | [4] |
| Error message specific to the state (empty, too long, not a number), placed after the label and hint and before the input; link it with `aria-describedby` | "Invalid input" for every case | [4] |
| Error summary at the top of `main`, below breadcrumbs/back link and above the `<h1>`, for any error even a single one; heading "There is a problem"; move focus to it; each item links to its field (first option for radios/checkboxes) | Summary only, with no message at the field | [5] |
| Prefix the page `<title>` with "Error:" when the summary shows | Unchanged title on a failed submit | [5] |
| Validate a field after the user finishes it; show the error next to or directly below it and keep it visible while fixing | Errors while the user is still typing; error text far from the field | [6] |
| Required/optional marking: pick one convention and apply it to every field | Marking only one kind inconsistently. No source says which to mark (**unverified**); common practice is to mark the minority case (practice, not from sources) | n/a |
| Controls: 24 x 24 CSS px minimum target | Tiny checkboxes with no spacing | [7] |

## 4. Tables

| Do | Avoid | Source |
|---|---|---|
| Size columns for legibility: two columns for wordy content, more for numeric | Equal-width columns regardless of content | [8] |
| Keep column headers sticky; lock the leftmost column; signal horizontal scroll with arrows or a cut-off column | Dots as scroll cue; hidden overflow with no hint | [8] |
| Let users filter or show/hide attributes; group detail into accordions; shrink headers on mobile | Rotating the table (last resort only) | [8] |
| Right-align numbers, left-align text (practice, not from sources) | Centered numeric columns | n/a |
| Sorting: use real `<th>` headers and expose sort state with `aria-sort` (practice, not from sources) | Treating sorting rules as sourced: the NN/g article has none and stacking/priority-column strategies are **unverified** | n/a |

## 5. Empty states

| Do | Avoid | Source |
|---|---|---|
| Show system status: separate loading, error and genuinely empty | "No records" while data is still loading | [9] |
| Explain what the area is for with contextual cues | Forced tutorials | [9] |
| Give a direct path: button or link to the task that fills the space (for example load demo data) | A dead end with only a sad illustration | [9] |

## 6. Loading

Response-time limits [11]: 0.1s feels instant (no feedback needed); 1s keeps the flow of thought (show something such as a changed cursor if slower); 10s is the limit of attention (longer tasks need a progress indicator and a way to interrupt).

| Wait | Do | Avoid | Source |
|---|---|---|---|
| Under ~1s | No skeleton, no spinner | Flashing a loader that disappears at once | [12] |
| ~2-10s, one module (a card) | Spinner | Full-page spinner for one slow widget | [12] |
| Under ~10s, full page | Skeleton that mirrors the real layout | Frame-only skeletons (header/footer only) | [12] |
| Over 10s | Progress bar with a time estimate (downloads, uploads, conversions); allow cancel | Indeterminate spinner for long tasks | [11][12] |

## 7. Error states

| Do | Avoid | Source |
|---|---|---|
| Field errors as in section 3 | Relying on the summary alone | [5][6] |
| Distinguish "error" from "empty" and "loading" in the UI | Showing an empty state when a request failed | [9] |
| Say what happened and what to do next, in plain words, near the point of failure (practice, not from sources) | Error codes only | n/a |
| Do not rely on color alone for errors (pair with icon/text; see `accessibility.md`) | Red border as the only signal | [13] |

## 8. Toasts and status messages

| Do | Avoid | Source |
|---|---|---|
| Expose status messages programmatically without moving focus: `role="status"` or `aria-live="polite"` for toasts and "saved" confirmations (WCAG 2.2 SC 4.1.3, AA) | A toast that appears visually only, unseen by screen readers | [13] |
| Keep the live region present in the DOM, update its text (practice, not from sources) | Injecting a live region and its text in the same tick | n/a |
| Use motion tokens for toasts: about 240ms in Carbon's moderate-02 [14]; honor `prefers-reduced-motion` | Auto-hiding a toast that carries essential error info (practice, not from sources) | [14][15] |

Errors that block progress belong inline (section 3), not in a toast.

## 9. Dark mode switching

| Do | Avoid | Source |
|---|---|---|
| Default to the OS setting via `prefers-color-scheme` and `color-scheme: light dark` on `:root` | Forcing one theme with no choice | [16][17] |
| Offer a user override (system / light / dark) that sets `data-theme` on `<html>`, and persist it, for example in `localStorage` (practice, not from sources) | Persisting only in memory so it resets on reload | n/a |
| Apply the stored theme before first paint (small inline script in `<head>`) (practice, not from sources) | Flash of the wrong theme | n/a |
| Offer dark mode as a choice: light mode tends to read better for normal-vision users at small text, dark can help some low-vision users | Making dark the only option | [18] |
| `color-scheme: only light` only to opt out of browser auto-darkening | Using it as a substitute for a real dark theme | [17] |

Token blocks that implement this (`@media` plus `[data-theme]` selectors) are in `design-tokens.md` section 8.

## Sources

1. Tailwind CSS v4.3, responsive design. https://tailwindcss.com/docs/responsive-design . As of 2026-10-17.
2. Carbon, 2x grid overview. https://carbondesignsystem.com/guidelines/2x-grid/overview/ . Updated Sep 25, 2026.
3. MDN, container queries. https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_containment/Container_queries . Modified 2026-07-08.
4. GOV.UK Design System, text input. https://design-system.service.gov.uk/components/text-input/ . Read 2026-10-17.
5. GOV.UK Design System, error summary. https://design-system.service.gov.uk/components/error-summary/ . Latest item June 2026 (Frontend v6.2.0).
6. NN/g, errors in forms design guidelines. https://www.nngroup.com/articles/errors-forms-design-guidelines/ . Published 2019-02-03, reviewed 2024-12-12.
7. W3C, Understanding SC 2.5.8 Target Size (Minimum). https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html . Updated 11 May 2026.
8. NN/g, mobile tables. https://www.nngroup.com/articles/mobile-tables/ . Published 2017-09-17.
9. NN/g, empty states in complex applications. https://www.nngroup.com/articles/empty-state-interface-design/ . Published 2021-09-19.
10. NN/g, navigation IA tests. https://www.nngroup.com/articles/navigation-ia-tests/ . Published 2014-07-06, reviewed 2019-09-09.
11. NN/g, response times: 3 important limits. https://www.nngroup.com/articles/response-times-3-important-limits/ . 1993 excerpt, 2014 update.
12. NN/g, skeleton screens. https://www.nngroup.com/articles/skeleton-screens/ . Published 2023-06-04, reviewed 2026-09-02.
13. W3C, Understanding SC 4.1.3 Status Messages (and 1.4.1 for color-only signals). https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html . Read 2026-10-17.
14. Carbon, motion overview. https://carbondesignsystem.com/elements/motion/overview/ . Updated Aug 12, 2026.
15. MDN, prefers-reduced-motion. https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion . Modified 2026-06-10.
16. MDN, prefers-color-scheme. https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-color-scheme . Modified 2026-08-04.
17. MDN, color-scheme. https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme . Modified 2026-07-21.
18. NN/g, dark mode. https://www.nngroup.com/articles/dark-mode/ . Published 2020-02-02.
