# Security & quality-assurance notes

## Security posture

| Area | Decision |
|---|---|
| Workflow permissions | Top-level `permissions: {}`; `refresh` job gets only `contents: write` (to commit SVGs); `check` job is `contents: read` with `persist-credentials: false`. |
| Third-party code | One action only — `actions/checkout`, pinned to commit `3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1). No other actions, no `pip install`, no external scripts or services. |
| Tokens | Uses the short-lived built-in `github.token`. Optional `PROFILE_STATS_TOKEN` should be fine-grained with no repository access. Tokens are never printed; error messages are truncated and contain no headers. |
| Untrusted input | All config and API values pass through `esc()` (XML-escaped, control characters stripped). API data is validated (`validate()`): dates parsed, counts coerced to non-negative ints, names length-capped. |
| Generated SVGs | `check.py` rejects any SVG containing `<script>`, `foreignObject`, `javascript:` or external `href`/`url()`; requires `<title>` and `<desc>`. |
| Loops | Commits made with the built-in token do not trigger further workflow runs; the commit message also carries `[skip ci]`. |
| Personal data | No phone number, address, references or IDs appear anywhere. Email and LinkedIn are published with the owner's approval. The resume PDF is withheld until an updated, contact-trimmed version is supplied. |
| Employer confidentiality | No client names, internal systems or the Deccan AI acquisition are mentioned; metrics are limited to what the owner's resume states. |
| Contribution data | Read-only. Nothing generates, backdates or alters commits. |

## QA checklist (run for this release)

| Check | Result |
|---|---|
| All 8 panels render in light and dark | ✅ rasterised with librsvg and reviewed |
| SVG validity / accessibility (`check.py`) | ✅ 16/16 pass |
| Workflow YAML parses | ✅ |
| Fetch failure keeps previous assets | ✅ tested with missing and invalid token |
| Mood rules | ✅ tested: celebrate, building, learning, resting, idle |
| Mobile (narrow) rendering | ✅ panels are `width="100%"`, scale proportionally; smallest text ≈ 10px at 900px → still legible at 1:2 on retina phones |
| Links | ✅ LinkedIn, DOI, Credly and Microsoft Learn URLs checked |
| Facts vs resume / owner confirmation | ✅ every metric traced to resume or owner messages |
| Text never overflows | ✅ wrap widths are deliberately conservative; reviewed visually |

## Known limitations

* README images aren't clickable inside the SVG, so links sit in HTML rows under the hero and recognition panels.
* Fonts in SVGs use the viewer's system fonts (Segoe UI / SF / Helvetica fallback), since GitHub blocks web fonts in images; layout leaves slack for that.
* Only public contributions are counted unless the private-contributions setting is on (see MAINTENANCE.md).
