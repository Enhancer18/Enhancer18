"""Live activity panel: contribution heatmap, streaks, yearly totals, languages,
and Unit-18's mood — all from real GitHub data.

Usage:
  GITHUB_TOKEN=... python3 scripts/activity.py          # fetch, cache, render
  python3 scripts/activity.py --from-cache              # render data/activity.json only

Failure policy: if fetching fails for any reason, nothing is overwritten —
the previous data/activity.json and SVGs stay in place and the script exits 0
with a workflow warning, so the profile never shows a broken image.
No commits are ever created or altered; only public contribution data is read.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))

import mascot  # noqa: E402
from common import ROOT, THEMES, WIDTH, card, doc, lines, load_profile, section, t, write  # noqa: E402

CACHE = ROOT / "data" / "activity.json"
API = "https://api.github.com/graphql"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
WEEKDAYS = "Mondays Tuesdays Wednesdays Thursdays Fridays Saturdays Sundays".split()

Q_MAIN = """query($login:String!){ user(login:$login){ createdAt
  contributionsCollection{ contributionCalendar{ weeks{ contributionDays{ date contributionCount } } } }
  repositories(ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC, first:100){
    nodes{ createdAt languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name } } } } } } }"""


# ── fetching ────────────────────────────────────────────────────────────
def gql(query: str, variables: dict, token: str, attempts: int = 4) -> dict:
    body = json.dumps({"query": query, "variables": variables}).encode()
    for i in range(attempts):
        req = urllib.request.Request(API, data=body, method="POST", headers={
            "Authorization": f"bearer {token}", "Content-Type": "application/json",
            "User-Agent": "enhancer18-profile-activity"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
            if data.get("errors"):
                raise RuntimeError(f"GraphQL errors: {[e.get('message') for e in data['errors']]}")
            return data["data"]
        except urllib.error.HTTPError as e:
            retry = e.code in (429, 500, 502, 503, 504) or (e.code == 403 and e.headers.get("x-ratelimit-remaining") == "0")
            if not retry or i == attempts - 1:
                raise
            reset = e.headers.get("retry-after") or e.headers.get("x-ratelimit-reset")
            wait = min(60, int(reset) - int(time.time()) if reset and len(reset) > 6 else int(reset or 2 ** (i + 1)))
            time.sleep(max(2, wait))
        except (urllib.error.URLError, TimeoutError):
            if i == attempts - 1:
                raise
            time.sleep(2 ** (i + 1))
    raise RuntimeError("unreachable")


def fetch(login: str, token: str) -> dict:
    u = gql(Q_MAIN, {"login": login}, token)["user"]
    days = [{"date": d["date"], "count": int(d["contributionCount"])}
            for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    first_year = int(u["createdAt"][:4])
    this_year = dt.date.today().year
    parts = [f'y{y}: contributionsCollection(from:"{y}-01-01T00:00:00Z", to:"{y}-12-31T23:59:59Z")'
             '{ contributionCalendar{ totalContributions } }' for y in range(first_year, this_year + 1)]
    yq = "query($login:String!){ user(login:$login){ " + " ".join(parts) + " } }"
    yu = gql(yq, {"login": login}, token)["user"]
    years = {k[1:]: int(v["contributionCalendar"]["totalContributions"]) for k, v in yu.items()}
    langs: dict[str, int] = {}
    week_ago = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)).isoformat()
    new_repos = 0
    for r in u["repositories"]["nodes"]:
        if r["createdAt"] >= week_ago:
            new_repos += 1
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + int(e["size"])
    return {"generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "login": login,
            "days": days, "years": years, "languages": langs, "new_repos_7d": new_repos}


# ── stats & mood ────────────────────────────────────────────────────────
def stats(data: dict, cfg: dict) -> dict:
    days = sorted(data["days"], key=lambda d: d["date"])
    counts = [d["count"] for d in days]
    today = dt.date.fromisoformat(days[-1]["date"])
    # current streak: today may still be empty, so start from yesterday in that case
    i = len(counts) - 1
    if counts[i] == 0:
        i -= 1
    cur = 0
    while i >= 0 and counts[i] > 0:
        cur += 1
        i -= 1
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    last_active = next((dt.date.fromisoformat(d["date"]) for d in reversed(days) if d["count"]), None)
    quiet = (today - last_active).days if last_active else 999
    by_wd = [0] * 7
    for d in days:
        by_wd[dt.date.fromisoformat(d["date"]).weekday()] += d["count"]
    best_wd = WEEKDAYS[by_wd.index(max(by_wd))] if any(by_wd) else "—"
    recent = sum(counts[-2:])
    if cur in cfg["celebrate_streaks"]:
        mood, why = "celebrate", f"{cur}-day streak reached"
    elif recent > 0:
        mood, why = "code", "committed in the last 24 hours"
    elif data.get("new_repos_7d", 0) > 0:
        mood, why = "learn", "started a new repository this week"
    elif quiet >= cfg["rest_after_quiet_days"]:
        mood, why = "rest", f"{quiet} quiet days — recharging"
    else:
        mood, why = "idle", "online, nothing new today"
    return {"total": sum(counts), "current": cur, "longest": longest, "weekday": best_wd,
            "mood": mood, "why": why, "today": today}


# ── render ──────────────────────────────────────────────────────────────
MOOD_LABEL = {"idle": "idle", "code": "building", "learn": "learning", "celebrate": "celebrating", "rest": "resting"}


def level(c, mx):
    if c == 0:
        return 0
    return min(4, 1 + int(3 * c / max(1, mx)))


IGNORE: set = set()


def render(data: dict, st: dict, th: dict) -> str:
    days = sorted(data["days"], key=lambda d: d["date"])[-371:]
    first = dt.date.fromisoformat(days[0]["date"])
    offset = first.isoweekday() % 7          # Sunday-first columns, like GitHub
    mx = max([d["count"] for d in days] + [1])
    b = section(20, "05", "Activity", th)
    y0 = 34
    # heatmap card
    ncols = (len(days) + offset + 6) // 7
    step = min(16.0, (WIDTH - 48) / ncols)
    cell, gx, gy = round(step * 0.76, 1), 24, y0 + 62
    b += card(0.5, y0 + 0.5, WIDTH - 1, 222, th)
    b += t(24, y0 + 32, "CONTRIBUTIONS · LAST 12 MONTHS", 11, th["muted"], mono=True, spacing=0.6)
    b += t(WIDTH - 24, y0 + 32, f'updated {data["generated"][:10]}', 11, th["muted"], mono=True, anchor="end")
    last_month = None
    for k, d in enumerate(days):
        idx = k + offset
        wk, wd = divmod(idx, 7)
        x, y = round(gx + wk * step, 1), round(gy + wd * step, 1)
        if x + cell > WIDTH - 20:
            continue
        date = dt.date.fromisoformat(d["date"])
        if wd == 0 and date.month != last_month and date.day <= 7:
            b += t(x, gy - 8, MONTHS[date.month - 1], 10, th["faint"], mono=True)
            last_month = date.month
        b += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{th["heat"][level(d["count"], mx)]}"/>'
    ly = round(gy + 7 * step + 12)
    b += t(24, ly + 9, "less", 10, th["faint"], mono=True)
    for i, c in enumerate(th["heat"]):
        b += f'<rect x="{58 + i * 15}" y="{ly}" width="11" height="11" rx="2" fill="{c}"/>'
    b += t(58 + 5 * 15 + 4, ly + 9, "more", 10, th["faint"], mono=True)
    # stat cards
    sy = y0 + 234
    sw = (WIDTH - 36) / 4
    for i, (v, lab) in enumerate([(f'{st["total"]:,}', "contributions, last 12 months"),
                                  (f'{st["current"]} d', "current streak"),
                                  (f'{st["longest"]} d', "longest streak (12 months)"),
                                  (st["weekday"], "most active day")]):
        x = i * (sw + 12)
        b += card(x + 0.5, sy + 0.5, sw - 1, 78, th, r=10)
        b += t(x + 16, sy + 38, v, 24, th["text"], weight=600)
        b += t(x + 16, sy + 60, lab, 12, th["muted"])
    # mood + years + languages
    my = sy + 92
    mw = 300
    b += card(0.5, my + 0.5, mw - 1, 200, th)
    b += mascot.svg(st["mood"], 130, x=14, y=my + 26)
    b += t(160, my + 34, "UNIT-18 TODAY", 11, th["muted"], mono=True, spacing=0.6)
    b += t(160, my + 72, MOOD_LABEL[st["mood"]], 24, th["teal"], weight=600)
    b += lines(160, my + 100, _wrap(st["why"], 124, 12.5), 12.5, th["soft"], 18)
    b += t(160, my + 180, "mood set nightly", 10, th["faint"], mono=True)
    # yearly bars
    yx, yw = mw + 12, (WIDTH - mw - 24) / 2
    b += card(yx + 0.5, my + 0.5, yw - 1, 200, th)
    b += t(yx + 18, my + 30, "CONTRIBUTIONS BY YEAR", 11, th["muted"], mono=True, spacing=0.6)
    years = sorted(data["years"].items())[-5:]
    ymax = max([v for _, v in years] + [1])
    bw = (yw - 36 - 10 * (len(years) - 1)) / max(1, len(years))
    for i, (yr, v) in enumerate(years):
        h = max(3, 100 * v / ymax)
        bx = yx + 18 + i * (bw + 10)
        latest = i == len(years) - 1
        b += f'<rect x="{bx:.1f}" y="{my + 158 - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="4" fill="{th["teal"] if latest else th["heat"][2]}"/>'
        b += t(bx + bw / 2, my + 152 - h, f"{v:,}", 11, th["soft"], mono=True, anchor="middle")
        b += t(bx + bw / 2, my + 180, yr, 11, th["teal"] if latest else th["muted"], mono=True, anchor="middle")
    # languages
    lx = yx + yw + 12
    b += card(lx + 0.5, my + 0.5, yw - 1, 200, th)
    b += t(lx + 18, my + 30, "CODE IN MY OWN PUBLIC REPOS", 11, th["muted"], mono=True, spacing=0.6)
    langs = sorted(((k, v) for k, v in data["languages"].items() if k not in IGNORE), key=lambda kv: -kv[1])
    top = langs[:4]
    rest = sum(v for _, v in langs[4:])
    if rest:
        top.append(("Other", rest))
    tot = sum(v for _, v in top) or 1
    bx, bwid = lx + 18, yw - 36
    for i, (name, v) in enumerate(top):
        w = bwid * v / tot
        b += f'<rect x="{bx:.1f}" y="{my + 48}" width="{max(1.5, w - 2):.1f}" height="10" rx="3" fill="{th["lang"][i % 5]}"/>'
        bx += w
    for i, (name, v) in enumerate(top):
        ry = my + 84 + i * 18
        b += f'<rect x="{lx + 18}" y="{ry - 9}" width="9" height="9" rx="2" fill="{th["lang"][i % 5]}"/>'
        b += t(lx + 34, ry, name, 12, th["soft"])
        b += t(lx + yw - 18, ry, f"{100 * v / tot:.0f}%", 11, th["muted"], mono=True, anchor="end")
    b += t(lx + 18, my + 174, "by bytes · forks & notebooks excluded", 10, th["faint"])
    b += t(lx + 18, my + 189, "a picture of recent code, not a skill rating", 10, th["faint"])
    H = my + 202
    desc = (f'{st["total"]} contributions in the last 12 months; current streak {st["current"]} days; '
            f'longest {st["longest"]} days; most active on {st["weekday"]}. Mascot mood: {MOOD_LABEL[st["mood"]]} '
            f'({st["why"]}). Yearly: ' + ", ".join(f"{y} {v}" for y, v in years) + ". Languages by bytes: " +
            ", ".join(f"{n} {100 * v / tot:.0f}%" for n, v in top) + ".")
    return doc(int(H), b, "GitHub activity", desc)


def _wrap(s, w, size):
    from common import wrap
    return wrap(s, w, size)


def validate(data: dict) -> dict:
    """Keep only well-formed numbers/dates from the API before caching."""
    days = [{"date": str(dt.date.fromisoformat(d["date"])), "count": max(0, int(d["count"]))} for d in data["days"]]
    if len(days) < 300:
        raise ValueError(f"calendar too short ({len(days)} days)")
    years = {str(int(k)): max(0, int(v)) for k, v in data["years"].items()}
    langs = {str(k)[:40]: max(0, int(v)) for k, v in data["languages"].items()}
    return {"generated": str(data["generated"])[:20], "login": str(data["login"])[:39], "days": days,
            "years": years, "languages": langs, "new_repos_7d": max(0, int(data.get("new_repos_7d", 0)))}


def main():
    prof = load_profile()
    cfg = prof["activity"]
    IGNORE.update(cfg.get("ignore_languages", []))
    if "--from-cache" not in sys.argv:
        token = os.environ.get("GITHUB_TOKEN", "")
        if not token:
            print("::warning::GITHUB_TOKEN not set; keeping previous activity assets")
            return
        try:
            data = validate(fetch(cfg["login"], token))
        except Exception as e:  # never break the profile on a bad night
            print(f"::warning::activity fetch failed, keeping previous assets: {type(e).__name__}: {e}"[:300])
            return
        CACHE.parent.mkdir(exist_ok=True)
        new = json.dumps(data, indent=1, sort_keys=True) + "\n"
        old = CACHE.read_text() if CACHE.exists() else ""
        # ignore the timestamp when deciding whether anything really changed
        strip = lambda s: "\n".join(x for x in s.splitlines() if '"generated"' not in x)
        if strip(new) == strip(old):
            print("activity unchanged")
            return
        CACHE.write_text(new)
    data = validate(json.loads(CACHE.read_text()))
    st = stats(data, cfg)
    for theme, th in THEMES.items():
        write("activity", theme, render(data, st, th))
    print(f'activity rendered: {st["total"]} contributions, streak {st["current"]}, mood {st["mood"]}')


if __name__ == "__main__":
    main()
