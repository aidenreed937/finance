# Create market research anchor skill

## Goal

Create a project-local Codex skill for repeatable A-share market research using a dynamic anchor-line framework. The skill should guide future agents to analyze a user-specified market, sector, or index over a user-specified time window without hardcoding stale market data.

The user value is a reusable research workflow that separates stable method from volatile facts: each run must refresh or request current data, then evaluate market state through external drivers and internal confirmations.

## Requirements

- Create the skill at `.agents/skills/market-research-anchor-lines/`.
- The skill must focus on framework, indicators, scoring, data freshness, and report structure.
- The skill must not bake in historical example values, dated conclusions, or fixed market facts from the discussion.
- The framework must include six anchors:
  - macro / policy / liquidity
  - turnover / volume
  - margin financing / leverage sentiment
  - style rotation
  - capital flows
  - technicals + valuation
- Indicator rules must prefer dynamic baselines such as rolling averages, percentiles, relative returns, consecutive flow days, and historical valuation percentiles instead of fixed absolute thresholds.
- The skill must warn that "main capital", northbound, ETF, and financing data are evidence lines with source-specific definitions, not infallible "smart money" facts.
- The skill must provide a standard output format with conclusion, market phase, anchor analysis, evidence table, score table, contradiction checks, watchlist, and data-source uncertainty.
- The skill must include a delivery self-check that verifies date boundaries, data freshness, evidence binding, scoring consistency, uncertainty, and investment-advice boundaries before final output.
- Provide a local sync script in the current repository that can copy the skill into WindClaw's active local workspace and update WindClaw's `.windclaw-skills.json` metadata.
- Keep the sync script logic separate from configurable defaults such as source skill path, target workspace or skills directory, user scope, runtime prefix, copy mode, and copy exclude rules.
- The sync script must validate WindClaw target paths, verify configured user scope when possible, and refuse to overwrite non-local existing skills unless explicitly forced.
- Keep implementation small and reviewable: `SKILL.md` plus focused `references/` files are enough unless a script is clearly necessary.

## Acceptance Criteria

- [x] `SKILL.md` has valid skill frontmatter and clear trigger description.
- [x] `SKILL.md` instructs agents to refresh or request current data before analysis and forbids reusing examples as facts.
- [x] Reference files define the anchor framework, indicator taxonomy, scoring logic, and output template.
- [x] Reference files include a delivery self-check for generated market research reports.
- [x] No concrete market values from the original example are presented as current facts.
- [x] The skill validates with the available skill validation script.
- [x] A local sync script can dry-run the WindClaw target detection and planned writes without modifying WindClaw.
- [x] Sync script configurable defaults, including target destination, are stored outside the script body.
- [x] Sync script validates target path shape and protects existing non-local skills from accidental overwrite.

## Notes

- This is a lightweight task; PRD-only planning is sufficient.
