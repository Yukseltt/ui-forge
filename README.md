# ui-forge

A Claude Code skill that helps an agent design and build good user interfaces: pick a direction, choose libraries from verified facts, set design tokens, build accessible responsive components, and verify the result.

It pairs a workflow (`SKILL.md`) with sourced references and two stdlib-only scripts that run without any model call: a WCAG contrast calculator and a heuristic static UI auditor. Research is as of 2026-10-17; library versions drift, so re-check with `npm view <pkg> version` before pinning.

## Install

Copy or symlink the folder into a skills directory. Personal (all projects):

```bash
ln -s "$(pwd)" ~/.claude/skills/ui-forge
```

Project (shared with the repo):

```bash
mkdir -p .claude/skills && ln -s "$(pwd)" .claude/skills/ui-forge
```

In a project or plugin install, point `S` (below) at that folder's `scripts/`.

## Layout

```
SKILL.md                    entry point: workflow, checklist, anti-patterns
references/libraries.md     components, styling, charts, icons, fonts + decision guide
references/design-tokens.md token tiers, scales, colour roles, light/dark CSS
references/patterns.md      layout, forms, tables, empty/loading/error, dark mode
references/accessibility.md WCAG 2.2 AA criteria with exact thresholds
references/existing-skills.md  other UI skills and what ui-forge defers to
scripts/contrast.py         contrast ratios (colours or CSS custom properties)
scripts/uiaudit.py          static audit of .html .htm .css .jsx .tsx .vue .svelte
tests/                      unittest suites for both scripts
```

## Scripts

```bash
S="${CLAUDE_SKILL_DIR:-$HOME/.claude/skills/ui-forge}/scripts"   # or <install folder>/scripts

python3 "$S/contrast.py" "#1d4ed8" "#ffffff"
python3 "$S/contrast.py" --css tokens.css --pairs="--text:--bg" --level AA --json

python3 "$S/uiaudit.py" src
python3 "$S/uiaudit.py" src --strict --exclude "node_modules/*" --exclude "dist/*"
```

Use `py -3` instead of `python3` on Windows.

Exit codes: 0 pass, 1 fail (for `uiaudit.py`, errors, or warnings with `--strict`), 2 bad input or path. `contrast.py` checks light (`:root`) and dark contexts separately. `contrast.py` accepts hex, `rgb()`, `hsl()`, named colours, `oklch()` and `oklab()`; `light-dark()` only with `--css`. `uiaudit.py` scans .html .htm .css .jsx .tsx .vue .svelte, warns on stderr when it finds no files, is heuristic (component children and dynamic props are not resolved) and does not replace axe or manual testing.

## Tests

```bash
python3 -m unittest discover -s tests
```

Requires Python 3.9+; standard library only.

## License

MIT, see `LICENSE`.
