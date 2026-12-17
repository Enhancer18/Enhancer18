# Changelog

## 1.0.0 — 2026-12-17

First version of the profile.

### Added
- **Telemetry design**: dark-first dashboard look with matching light theme; every panel ships as a light/dark SVG pair.
- **Hero** with name, tagline and Unit-18, plus a links row (LinkedIn, IEEE paper, email).
- **Signal**: six verified impact metrics, each labelled professional / research / publication / leadership / open source.
- **Trajectory** timeline from GNITS to UW GIX, with what each step added rather than a résumé copy.
- **Research, credentials & recognition**: IEEE ICAITPR 2024 paper, AWS / Microsoft certifications with verification links, five awards.
- **Expertise** matrix in three honest tiers: used professionally, shown in projects, learning now.
- **Activity** panel from real GitHub data: 12-month heatmap, streaks, yearly totals, language mix (notebooks excluded), and Unit-18's daily mood.
- **Now & next** and closing quote: “Engineer for the human in the loop, not the demo on the stage.”
- **Unit-18**, an original mascot drawn in code with five moods.
- `profile.toml` as the single source of truth; `scripts/` renderer with no dependencies.
- `refresh.yml` (nightly, least privilege, pinned action, commits only on change) and `check.yml` (PR validation).

### Design decisions
- **No project cards in the README** — pinned repositories carry the project showcase, so the README stays about the person and ages well.
- **Static SVGs, not third-party stat widgets** — nothing breaks if an external service goes down; nothing loads from outside GitHub.
- **No skill percentages** — tiers of evidence instead of made-up proficiency bars.
- **Language bar excludes notebooks** — saved outputs made Jupyter look like 87% of all code.
