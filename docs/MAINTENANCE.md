# Maintaining the profile

Everything visible on the profile is generated. **Edit `profile.toml`, never the SVGs.**

## Repository layout

```
profile.toml                 ← the only file you normally edit
README.md                    ← stitches the panels together (light/dark <picture> pairs)
assets/svg/{dark,light}/     ← generated panels (hero, impact, timeline, recognition,
                               skills, activity, now, quote)
data/activity.json           ← last good snapshot of public GitHub activity
scripts/
  build.py                   ← renders the static panels from profile.toml
  activity.py                ← fetches activity, picks Unit-18's mood, renders activity panel
  mascot.py                  ← Unit-18, drawn in code (5 moods)
  common.py                  ← themes, text wrapping, XML escaping
  check.py                   ← validates every SVG (used in CI)
.github/workflows/
  refresh.yml                ← nightly + on config change: rebuild, refresh, commit if changed
  check.yml                  ← pull requests: render, validate, make sure assets are committed
docs/                        ← this guide, security & QA notes
CHANGELOG.md
```

## Common updates

| You want to… | Do this |
|---|---|
| Change the tagline, quote, links | Edit `[identity]`, `[quote]` or `[links]` in `profile.toml` |
| Add a job, degree or milestone | Add a `[[timeline]]` block (newest first) |
| Add an award or certification | Add an `[[awards]]` or `[[certifications]]` block (`featured = true` puts it in the card row) |
| Move a skill from "learning" to "projects" | Move the string between arrays in the matching `[[skills]]` block |
| Update what you're learning / looking for | Edit `[now]` |
| Change a metric | Edit the `[[metrics]]` block — **only verified numbers**; every one is public |

Push to `main` and the **Refresh profile** workflow rebuilds within a minute or two.
To preview locally first:

```bash
python3 scripts/build.py                     # static panels
python3 scripts/activity.py --from-cache     # activity panel from the saved snapshot
python3 scripts/check.py                     # validate
```

Python 3.11+ only — there are no dependencies to install.

## How the activity panel works

* Runs daily at 02:17 UTC, and whenever `profile.toml` or `scripts/` change on `main`.
* Reads your **public** contribution calendar, yearly totals and the languages of your
  own non-fork public repos via the GitHub GraphQL API, using the workflow's built-in token.
* Unit-18's mood, in priority order:
  1. **celebrating** — current streak hits 7, 14, 30, 50, 100, 200 or 365 days
  2. **building** — contributions in the last 24 hours
  3. **learning** — you created a new public repo this week
  4. **resting** — no contributions for 3+ days
  5. **idle** — otherwise
  Thresholds live under `[activity]` in `profile.toml`.
* Notebook, HTML/CSS and build-script bytes are left out of the language bar because saved
  outputs and markup inflate them (`ignore_languages`).
* If GitHub is down, rate-limited or returns anything unexpected, the script keeps the previous
  snapshot and images and exits cleanly — the profile never shows a broken panel.
* It commits only when an asset actually changed, so quiet days create no commits.

### Showing private work in the heatmap (optional)

By default only public contributions count. To include private ones:

1. GitHub → Settings → Public profile → *Contributions & activity* → tick
   **Include private contributions on my profile** (shows counts only, never repo names).
2. Optional, if the calendar still looks low: create a fine-grained personal access token with
   **no repository access** and no extra permissions, and save it as the repository secret
   `PROFILE_STATS_TOKEN`. The workflow uses it automatically; otherwise it falls back to the
   built-in token.

## Rolling back

* **Undo the whole redesign:** on GitHub, open the merged pull request and click **Revert**,
  then merge the revert PR. The profile returns to its previous state.
* **Undo one bad nightly refresh:** `git revert <commit>` on the `chore: refresh profile panels` commit.
* **Pause automation:** Actions tab → *Refresh profile* → ⋯ → *Disable workflow*.
* **Hide the profile README entirely:** rename `README.md` (or make the repo private).
