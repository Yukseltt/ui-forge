# Existing UI / frontend skills

What already exists, what ui-forge defers to, and what it adds. All facts as of 2026-10-17 from the survey; stars and push dates go stale fast, so re-check before relying on them. Source tags `[S n]` point to the Sources list. "unverified" means seen only in search snippets, directory listings or local catalog names.

## What exists

| Name | Source | What it does | License / maintenance | As of |
|---|---|---|---|---|
| frontend-design | Anthropic, `anthropics/claude-plugins-official` [S1][S4] | Aesthetic direction: subject-driven look, 1-2 typefaces, compact token plan, quality floor (responsive, focus, reduced motion). No token format, contrast math or audit script | Apache-2.0; repo pushed 2026-10-17 [S4] | 2026-10-17 |
| webapp-testing | Anthropic, `anthropics/skills` [S5] | Playwright toolkit: verify behaviour, screenshots, browser logs | Apache-2.0 (LICENSE.txt); pushed 2026-10-09 [S5] | 2026-10-17 |
| web-artifacts-builder | `anthropics/skills` [S5] | HTML artifacts with React, Tailwind, shadcn/ui | Apache-2.0 | 2026-10-17 |
| theme-factory | `anthropics/skills` [S5] | 10 preset themes or generated theme; no contrast checks | Apache-2.0 (LICENSE.txt returned 200) | 2026-10-17 |
| brand-guidelines, canvas-design | `anthropics/skills` [S5] | Anthropic brand styling; static art. Not general product UI | Apache-2.0 | 2026-10-17 |
| skill-creator | `claude-plugins-official` [S6] | Create, test, benchmark skills | Apache-2.0 [S4] | 2026-10-17 |
| playwright MCP plugin | Microsoft, listed in `external_plugins` [S7] | Browser automation: navigate, screenshot, click | Licence unverified | 2026-10-17 |
| ui-ux-pro-max-skill | Community [S9][S10] | Design-system generator: 192 palettes, 22 stacks, 119 UX guidelines incl. contrast rule. Palettes not formula-checked (unverified) | MIT; pushed 2026-10-15 | 2026-10-17 |
| impeccable | Community [S11][S12] | 24 commands: `audit`, `critique`, `polish`, `distill`, `extract` | Apache-2.0; pushed 2026-10-17 | 2026-10-17 |
| taste-skill | Community [S13][S14] | Aesthetic variants (redesign, soft, minimalist, brutalist, brandkit); README warns of large token cost | MIT; pushed 2026-10-14 | 2026-10-17 |
| web-interface-guidelines | Vercel Labs [S15][S16] | Fetches current rule file, checks named files, outputs file:line. Rules not pinned | MIT; pushed 2026-10-05 | 2026-10-17 |
| shadcn MCP server | shadcn [S17][S18] | Browse, search, install from registries (`pnpm dlx shadcn@latest mcp init --client claude`). No design or contrast judgement | MIT; pushed 2026-10-17 | 2026-10-17 |
| Superdesign skill | Community [S19] | Canvas-based design via superdesign.dev (external service) | MIT; pushed 2026-08-21 | 2026-10-17 |
| accesslint-audit | `sickn33/agentic-awesome-skills` [S21] | WCAG 2.2 audit with report and fix modes. Skill-level stats unverified | MIT (repo); pushed 2026-10-17 | 2026-10-17 |
| accessibility-auditor | OneWave-AI [S22] | WCAG 2.1 AA; bundled checklist, fixes, ARIA pattern references | MIT; pushed 2026-10-02 | 2026-10-17 |
| accessibility-agents | Community-Access [S23] | GitHub scanning, mobile, Playwright tests, compliance reports | MIT; pushed 2026-09-23 | 2026-10-17 |
| wcag-accessibility-audit | mastepanoski [S24] | WCAG 2.1/2.2 audit by POUR | unverified (directory listing) | 2026-10-17 |
| Claude-Code-Frontend-Design-Toolkit | wilwaldon [S25] | Curated idea list; stale | Licence unverified; pushed 2026-04-11 | 2026-10-17 |
| claude-code-frontend-skills | JaimeJunr [S26] | Bundles frontend-design, impeccable, ui-ux-pro-max, taste | NOASSERTION licence; 2 stars | 2026-10-17 |
| LibreUIUX-Claude-Code, vercel-labs/claude-skills | [S27][S28] | Large claimed bundle; duplicate copy of the Vercel guidelines | unverified (API lookup failed) | 2026-10-17 |
| modern-web-guidance | Google [S29] | Keeps agents current on web best practice | Licence unverified | 2026-10-17 |
| liquid-skills | Shopify [S30] | Shopify theme standards and WCAG patterns | Licence unverified | 2026-10-17 |

Third-party pages still cite `anthropics/claude-code` for frontend-design; treat as stale (unverified) [S8].

## Checking what is installed

- Personal skills: `ls ~/.claude/skills`. Project skills: `ls .claude/skills`. Plugins: `ls ~/.claude/plugins`.
- `frontend-design` ships in the `claude-plugins-official` marketplace (`plugins/frontend-design`; `external_plugins/playwright` is the Playwright MCP plugin) [S2][S3].
- A plugin being present on disk does not mean it is enabled in the live session; check before relying on it.

## Reuse, do not duplicate

| Need | ui-forge defers to | Note |
|---|---|---|
| Aesthetic direction (palette, type, layout feel) | `frontend-design` [S1] | Pick the direction through it; do not reinvent taste guidance |
| Screenshots, browser checks, console logs | `webapp-testing` [S5] or Playwright plugin [S7] | Visual verification only, not design decisions |
| Component install from registries | shadcn MCP server [S17] | Install only; judge design and contrast elsewhere |
| Broad critique and polish | `impeccable` `audit` / `critique` if installed [S11] | Do not rewrite its 24 commands |
| Review named files against current rules | Vercel web-interface-guidelines pattern [S15] | Reuse the pattern: rule file in, file:line out |
| A11y checklists and ARIA patterns | OneWave-AI [S22] and accesslint [S21] as input | Both MIT; adapt structure, do not copy text |
| Design-system rule ideas | `ui-ux-pro-max-skill` rule list [S9] | Use as input; MIT |

## Gaps ui-forge fills

1. A verified library choice with a source per claim (see `libraries.md`); none of the surveyed skills records why a library was chosen.
2. Colour tokens with WCAG 2.x contrast ratios computed by a script, not by the model (thresholds cited: 4.5:1 body text, 3:1 large text and UI components; SC 1.4.3, 1.4.11).
3. Scripts that run without a model call: a WCAG contrast calculator and a heuristic static audit (alt text, accessible names, input labels, viewport meta, `outline: none`, minimum font size, hard-coded colours, dark-mode support, fixed widths, unverified icon names). Most surveyed skills are model-only.
4. Contrast results with exact ratios and thresholds, so results are reproducible. The audit reports rule ids, not success-criterion numbers; the mapping is in `accessibility.md`.
5. A pinned, versioned rule set, unlike the fetch-at-runtime Vercel design. This is a design choice, not a fact about other skills.

## Not verified / to check

- Licences of the Playwright MCP, modern-web-guidance and liquid-skills plugins.
- Whether `frontend-design` is enabled in the live session.
- Cursor UI rules, v0 guidelines as an open skill, and any design-token contrast validator skill: nothing found.

## Sources (all checked 2026-10-17 unless noted)

- S1 https://github.com/anthropics/skills/tree/main/skills/frontend-design
- S2 Local: ~/.claude/plugins/marketplaces/claude-plugins-official/plugins/frontend-design/skills/frontend-design/SKILL.md
- S3 Local: .../plugins/frontend-design/.claude-plugin/plugin.json
- S4 https://api.github.com/repos/anthropics/claude-plugins-official
- S5 https://github.com/anthropics/skills (pushed 2026-10-09)
- S6 https://github.com/anthropics/claude-plugins-official/tree/main/plugins/skill-creator
- S7 https://github.com/microsoft/playwright-mcp
- S8 https://www.truefoundry.com/skills-registry/skill/anthropics-skills-frontend-design (third-party, unverified)
- S9 https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
- S10 https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/main/LICENSE
- S11 https://github.com/pbakaus/impeccable
- S12 https://api.github.com/repos/pbakaus/impeccable
- S13 https://github.com/Leonxlnx/taste-skill
- S14 https://api.github.com/repos/Leonxlnx/taste-skill
- S15 https://github.com/vercel-labs/web-interface-guidelines
- S16 https://mcpservers.org/de/agent-skills/vercel/claude-skills/web-design-guidelines (mirror, unverified)
- S17 https://ui.shadcn.com/docs/mcp
- S18 https://github.com/shadcn-ui/ui
- S19 https://github.com/superdesigndev/superdesign-skill
- S21 https://github.com/sickn33/agentic-awesome-skills
- S22 https://github.com/OneWave-AI/claude-skills
- S23 https://github.com/Community-Access/accessibility-agents
- S24 https://claudemarketplaces.com/skills/mastepanoski/claude-skills/wcag-accessibility-audit (directory, unverified)
- S25 https://github.com/wilwaldon/Claude-Code-Frontend-Design-Toolkit
- S26 https://github.com/JaimeJunr/claude-code-frontend-skills
- S27 https://github.com/HermeticOrmus/LibreUIUX-Claude-Code (unverified)
- S28 https://github.com/vercel-labs/claude-skills (unverified)
- S29 https://github.com/GoogleChrome/modern-web-guidance (local marketplace entry)
- S30 https://github.com/Shopify/liquid-skills (local marketplace entry)
