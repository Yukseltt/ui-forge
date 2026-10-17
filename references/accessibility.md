# Accessibility reference (WCAG 2.2)

As of 2026-10-17. Target: WCAG 2.2 Level AA. AAA items below are marked and are optional goals.

- WCAG 2.2 is a W3C Recommendation, published 5 Oct 2023; the TR page resolves to the 12 Dec 2024 version. Errata are editorial only [N1][N3][N4].
- No WCAG 2.3 was found (unverified). WCAG 3 is still a Working Draft (updated 25 Sep 2026), not a replacement [N7].
- Source tags like [N8] point to the Sources list. Items marked "unverified" were not confirmed against the W3C pages.

## Contrast and colour

| SC | Name | Level | Exact threshold | What to do in code |
|---|---|---|---|---|
| 1.4.3 | Contrast (Minimum) | AA | Text 4.5:1; large text 3:1; compared unrounded (4.499:1 fails) | Check every text/background pair. Logos, disabled/incidental text and text in photos are exempt [N8] |
| 1.4.6 | Contrast (Enhanced), reference | AAA | Text 7:1; large text 4.5:1 | Use only if aiming for AAA [N8] |
| 1.4.11 | Non-text Contrast | AA | 3:1 against adjacent colours | Borders of inputs, icons, focus rings, checkbox ticks, toggle knobs need 3:1. Disabled and unmodified browser-default controls are exempt [N8] |
| 1.4.1 | Use of Colour | A | Colour must not be the only cue | Add text, icon, underline or shape to error, required and selected states [N12] |

Large text: at least 18 pt (about 24 CSS px) regular, or at least 14 pt bold (about 18.66 CSS px; the spec note says "about 18.5px"). Spec conversion: 1 pt = 1.333 CSS px [N8].

### Contrast formula (Understanding 1.4.3) [N8]

- Channel: `Rs = R8bit / 255` (same for G, B).
- Linearise: if `Rs <= 0.04045` then `R = Rs / 12.92`, else `R = ((Rs + 0.055) / 1.055) ^ 2.4`.
- Luminance: `L = 0.2126*R + 0.7152*G + 0.0722*B`.
- Ratio: `(L1 + 0.05) / (L2 + 0.05)`, L1 the lighter colour. Range 1:1 to 21:1.
- The cutoff was 0.03928 before May 2021; the spec says no practical effect.

Compute it with `python3 "$S/contrast.py" FG BG` (define `S` as in SKILL.md). Other forms: `--css FILE --pairs "a:b,..."`, plus `--level` and `--json`.

## Text and reflow

| SC | Name | Level | Exact threshold | What to do in code |
|---|---|---|---|---|
| 1.4.4 | Resize Text | AA | Text resizable to 200% without assistive tech | Use relative units (rem/em); nothing clips or loses function at 200%. Captions and images of text excluded [N9] |
| 1.4.10 | Reflow | AA | 320 CSS px wide (vertical scroll); 256 CSS px tall (horizontal scroll); equals 400% zoom at 1280/1024 px | Single column at 320 px, no two-direction scrolling. Exceptions: maps, diagrams, video, games, data tables, toolbars [N10] |
| 1.4.12 | Text Spacing | AA | Line height 1.5x font size; paragraph spacing 2x; letter spacing 0.12x; word spacing 0.16x | Layout must survive a user forcing these values; do not block overrides, no fixed-height text boxes [N11] |
| 1.4.13 | Content on Hover or Focus | AA | Dismissible, hoverable, persistent | Tooltips/popovers: close with Esc without moving pointer/focus, pointer can enter them, they stay until dismissed. Native `title` and non-obscuring errors excepted [N12] |

## Keyboard and focus

| SC | Name | Level | Exact threshold | What to do in code |
|---|---|---|---|---|
| 2.1.1 | Keyboard | A | All functionality by keyboard (freehand path input excepted) | Use native controls; custom widgets handle Enter/Space/arrows [N13] |
| 2.1.2 | No Keyboard Trap | A | Focus that enters can leave by keyboard alone; non-standard exit keys must be explained | Modals and embeds release focus on Tab or Esc [N13] |
| 2.4.1 | Bypass Blocks | A | A way to skip repeated blocks | Add a "skip to main content" link and/or landmarks [N19] |
| 2.4.3 | Focus Order | A | Order preserves meaning and operability | Tab order follows visual/logical order; avoid positive `tabindex` [N15] |
| 2.4.7 | Focus Visible | AA | A visible keyboard focus indicator exists | Never remove `outline` without a replacement style [N16] |
| 2.4.11 | Focus Not Obscured (Minimum) | AA, new | Focused item at least partly visible, not fully covered by author content | Sticky headers, cookie banners, chat widgets must not hide the focused element (e.g. `scroll-margin`/`scroll-padding`) [N17] |
| 2.4.13 | Focus Appearance | AAA, new | Indicator area at least a 2 CSS px thick perimeter of the unfocused component; 3:1 between focused and unfocused pixels | Good target: solid 2 px outline at 3:1. Inset indicators must be thicker than 2 px. No other pixel-area numbers were seen [N18] |

## Target size and pointer

| SC | Name | Level | Exact threshold | What to do in code |
|---|---|---|---|---|
| 2.5.8 | Target Size (Minimum) | AA, new | 24x24 CSS px. Exceptions: spacing (24 px circle centred on target touches no other target), equivalent control elsewhere, inline in a sentence or line-height sized, unmodified browser-controlled size, essential presentation | Icon buttons and close "x" get `min-width/min-height: 24px` or enough spacing [N23] |
| 2.5.5 | Target Size (Enhanced) | AAA | 44x44 CSS px; same exception types | Use 44x44 for primary touch targets when aiming higher [N24] |
| 2.5.7 | Dragging Movements | AA, new | Any drag function also works with a single pointer without dragging. Exceptions: essential dragging, user-agent dragging (scrollbars) | Add buttons or click-on-track beside drag-and-drop and sliders [N25] |
| 2.5.3 | Label in Name | A | Accessible name includes the visible label text | `aria-label` must contain the visible text so voice control works [N26] |

## Motion and time

| SC | Name | Level | Exact threshold | What to do in code |
|---|---|---|---|---|
| 2.3.1 | Three Flashes or Below Threshold | A | At most 3 general and/or 3 red flashes in any 1 s, unless below thresholds (area limit 0.006 steradians in a 10-degree field) | Never blink content faster than 3 per second [N27] |
| 2.2.2 | Pause, Stop, Hide | A | Auto-starting moving/blinking/scrolling content running over 5 s beside other content is pausable, stoppable or hideable; auto-updating content likewise or with controllable frequency | Carousels and tickers get a pause button; the 5 s limit applies to motion, not auto-updating [N29] |
| 2.3.3 | Animation from Interactions | AAA | Interaction-triggered motion can be disabled unless essential. Colour/opacity changes that keep size, shape, position are not motion | Honour `prefers-reduced-motion` in CSS and JS; offer a site control. Browser-support details not researched [N28] |

## Forms and errors

| SC | Name | Level | Exact threshold | What to do in code |
|---|---|---|---|---|
| 1.3.1 | Info and Relationships | A | Visual structure is available programmatically or as text | `<label for>`, `<fieldset>/<legend>`, real table headers, lists, headings [N30] |
| 1.3.5 | Identify Input Purpose | AA | Purpose of user-data inputs is programmatically determinable | Set `autocomplete` tokens: `name`, `email`, `tel`, `street-address` [N31] |
| 3.3.1 | Error Identification | A | Automatically detected error: identify the field and describe it in text | Put error text next to the field, tie it with `aria-describedby`; not only a red border [N32] |
| 3.3.2 | Labels or Instructions | A | Data inputs have labels or instructions | Visible label on every field; a placeholder is not a label [N33] |
| 3.3.3 | Error Suggestion | AA | Show known corrections unless it harms security or purpose | Message like "Use format DD/MM/YYYY" [N34] |
| 3.3.7 | Redundant Entry | A, new | Previously entered info in the same process is pre-filled or selectable (exceptions: essential, security, invalid earlier data) | Prefill billing from shipping [N35] |
| 3.3.8 | Accessible Authentication (Minimum) | AA, new | No cognitive test in login unless alternative, assistive mechanism, or object/personal-content test | Allow paste and password managers; no memory/transcription-only steps [N36] |
| 3.2.6 | Consistent Help | A, new | Repeated help mechanisms keep the same relative position across pages | Help link in the same place on every page [N37] |
| 4.1.2 | Name, Role, Value | A | Name and role determinable; states and values settable and exposed to AT | Prefer native elements; custom widgets keep ARIA role/state/name in sync [N39] |
| 4.1.3 | Status Messages | AA | Status messages exposed by role/properties without moving focus | `role="status"` or `aria-live="polite"` for toasts and "saved" messages. Live-region behaviour not researched [N40] |

Level unverified (not read): 3.3.4 Error Prevention (confirm/undo for legal, financial, data changes) and 3.2.1/3.2.2 (no context change on focus or input without warning) [N1].

## Semantics

| SC / guide | Name | Level | Exact threshold | What to do in code |
|---|---|---|---|---|
| 1.3.1 | Info and Relationships | A | See Forms table | Use real headings, lists, tables, landmarks [N30] |
| 1.3.2 | Meaningful Sequence | A | Reading order determinable by software | DOM order matches visual order [N41] |
| 2.4.2 | Page Titled | A | Title describes topic or purpose | Unique `<title>` per page/route [N20] |
| 2.4.4 | Link Purpose (In Context) | A | Purpose determinable from link text or context | No bare "click here" [N21] |
| 2.4.6 | Headings and Labels | AA | Describe topic or purpose | Descriptive headings and labels; one `h1`, sequential levels [N22] |
| 3.1.1 | Language of Page | A | Default language machine-readable | `<html lang="...">` [N42] |
| Landmarks | APG landmark regions | Guidance | One top-level `main`; same-role landmarks need unique labels | `<header>`, `<nav>`, `<main>`, `<footer>`; label a second `nav` [N43] |
| First rule of ARIA | Native HTML first | Guidance | Use a native element if it has the needed semantics and behaviour | `<button>`, not `<div role="button">` [N45] |

Unverified: 3.1.2 Language of Parts level, 2.4.10 Section Headings (AAA).

## New in 2.2 (9 SCs) [N3]

2.4.11 Focus Not Obscured (Minimum) AA; 2.4.12 Focus Not Obscured (Enhanced) AAA; 2.4.13 Focus Appearance AAA; 2.5.7 Dragging Movements AA; 2.5.8 Target Size (Minimum) AA; 3.2.6 Consistent Help A; 3.3.7 Redundant Entry A; 3.3.8 Accessible Authentication (Minimum) AA; 3.3.9 Accessible Authentication (Enhanced) AAA.

4.1.1 Parsing was removed in 2.2; do not cite it as a requirement. Parsing problems fall under 1.3.1 and 4.1.2 [N38].

## Builder checklist

- [ ] Text contrast 4.5:1 (3:1 for large text); borders, icons and focus rings 3:1.
- [ ] State is never colour-only (errors, required, selected, links).
- [ ] Every interactive element has a visible focus ring, at least 2 px, 3:1.
- [ ] Focused elements are not hidden under sticky headers, banners or chat widgets.
- [ ] All functions work by keyboard; no traps; modals close with Esc.
- [ ] Skip link or landmarks; sensible Tab order; no positive `tabindex`.
- [ ] Hit areas at least 24x24 CSS px (or spaced); 44x44 for primary touch targets.
- [ ] Drag and sliders have a single-click alternative.
- [ ] Layout holds at 320 px width, 200% text, and forced text spacing.
- [ ] Labels are real `<label>`s, not placeholders; `autocomplete` set on personal fields.
- [ ] Errors are text, tied with `aria-describedby`, with a suggestion where known.
- [ ] Toasts and "saved" messages use `role="status"` / `aria-live`.
- [ ] Nothing flashes more than 3 per second; carousels pause; `prefers-reduced-motion` honoured.
- [ ] `<html lang>`, unique `<title>`, one `h1`; native elements before ARIA.
- [ ] Login allows paste and password managers.

## Sources

As of 2026-10-17 (W3C pages, from the research file).

- [N1] WCAG 2.2: https://www.w3.org/TR/WCAG22/
- [N3] What's New in WCAG 2.2: https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/
- [N4] Errata: https://www.w3.org/WAI/WCAG22/errata/
- [N7] WCAG 3 introduction: https://www.w3.org/WAI/standards-guidelines/wcag/wcag3-intro/
- [N8] Understanding 1.4.3, 1.4.6, 1.4.11: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html , .../contrast-enhanced.html , .../non-text-contrast.html
- [N9] 1.4.4: https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html
- [N10] 1.4.10: https://www.w3.org/WAI/WCAG22/Understanding/reflow.html
- [N11] 1.4.12: https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html
- [N12] 1.4.13 and 1.4.1: https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html , .../use-of-color.html
- [N13] 2.1.1 and 2.1.2: https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html , .../no-keyboard-trap.html
- [N15] 2.4.3: https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html
- [N16] 2.4.7: https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html
- [N17] 2.4.11: https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html
- [N18] 2.4.13: https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html
- [N19] 2.4.1: https://www.w3.org/WAI/WCAG22/Understanding/bypass-blocks.html
- [N20] 2.4.2: https://www.w3.org/WAI/WCAG22/Understanding/page-titled.html
- [N21] 2.4.4: https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-in-context.html
- [N22] 2.4.6: https://www.w3.org/WAI/WCAG22/Understanding/headings-and-labels.html
- [N23] 2.5.8: https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- [N24] 2.5.5: https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html
- [N25] 2.5.7: https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html
- [N26] 2.5.3: https://www.w3.org/WAI/WCAG22/Understanding/label-in-name.html
- [N27] 2.3.1: https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- [N28] 2.3.3: https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- [N29] 2.2.2: https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html
- [N30] 1.3.1: https://www.w3.org/WAI/WCAG22/Understanding/info-and-relationships.html
- [N31] 1.3.5: https://www.w3.org/WAI/WCAG22/Understanding/identify-input-purpose.html
- [N32] 3.3.1: https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html
- [N33] 3.3.2: https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html
- [N34] 3.3.3: https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html
- [N35] 3.3.7: https://www.w3.org/WAI/WCAG22/Understanding/redundant-entry.html
- [N36] 3.3.8: https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html
- [N37] 3.2.6: https://www.w3.org/WAI/WCAG22/Understanding/consistent-help.html
- [N38] 4.1.1 (removed): https://www.w3.org/WAI/WCAG22/Understanding/parsing.html
- [N39] 4.1.2: https://www.w3.org/WAI/WCAG22/Understanding/name-role-value.html
- [N40] 4.1.3: https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html
- [N41] 1.3.2: https://www.w3.org/WAI/WCAG22/Understanding/meaningful-sequence.html
- [N42] 3.1.1: https://www.w3.org/WAI/WCAG22/Understanding/language-of-page.html
- [N43] APG landmark regions: https://www.w3.org/WAI/ARIA/apg/practices/landmark-regions/
- [N45] Using ARIA, first rule: https://www.w3.org/TR/using-aria/
