"""Render the live SVG panels for the profile README.

Writes:
  assets/mission-control.svg  - activity feed, current focus (data/focus.json), signal log
  assets/galaxy.svg           - the last year of contributions drawn as a star field

Uses only the standard library. Needs a GitHub token in GH_TOKEN or GITHUB_TOKEN
(the Actions token is enough). Run from the repository root:
    python scripts/generate.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USER = os.environ.get("PROFILE_USER", "ShravanKapoor")
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SIGNALS = ROOT / "data" / "signals.json"
FOCUS = ROOT / "data" / "focus.json"
IST = timezone(timedelta(hours=5, minutes=30))

FONT_MONO = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Liberation Mono',monospace"
FONT_SANS = "'Segoe UI','Inter',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"


# --------------------------------------------------------------------------- data
def _request(url: str, body: dict | None = None):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GH_TOKEN or GITHUB_TOKEN")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-readme-generator",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch():
    query = """query($login:String!){ user(login:$login){
      contributionsCollection{ contributionCalendar{ totalContributions
        weeks{ contributionDays{ date contributionCount } } } } } }"""
    cal = _request("https://api.github.com/graphql",
                   {"query": query, "variables": {"login": USER}})
    if "errors" in cal:
        sys.exit(f"GraphQL error: {cal['errors']}")
    calendar = cal["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    events = _request(f"https://api.github.com/users/{USER}/events/public?per_page=100")
    return {
        "total": calendar["totalContributions"],
        "weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in calendar["weeks"]],
        "feed": activity_feed(events),
    }


def activity_feed(events, limit=5):
    """Group public events into one line per repo per day, newest first."""
    groups: dict[tuple[str, str], dict] = {}
    order: list[tuple[str, str]] = []
    for e in events:
        repo = e["repo"]["name"].split("/", 1)[-1]
        if repo == USER:  # skip this profile repo's own housekeeping
            continue
        day = datetime.fromisoformat(e["created_at"].replace("Z", "+00:00")).astimezone(IST).date()
        key = (day.isoformat(), repo)
        if key not in groups:
            groups[key] = {"day": day, "repo": repo, "push": 0, "pr_open": 0, "pr_merged": 0,
                           "branch": 0, "new_repo": False, "star": 0, "issue": 0}
            order.append(key)
        g = groups[key]
        kind, p = e["type"], e.get("payload", {})
        if kind == "PushEvent":
            g["push"] += 1
        elif kind == "PullRequestEvent" and p.get("action") == "opened":
            g["pr_open"] += 1
        elif kind == "PullRequestEvent" and (p.get("action") == "merged"
                                             or (p.get("action") == "closed" and p.get("pull_request", {}).get("merged"))):
            g["pr_merged"] += 1
        elif kind == "CreateEvent" and p.get("ref_type") == "repository":
            g["new_repo"] = True
        elif kind == "CreateEvent" and p.get("ref_type") == "branch":
            g["branch"] += 1
        elif kind == "WatchEvent":
            g["star"] += 1
        elif kind == "IssuesEvent" and p.get("action") == "opened":
            g["issue"] += 1

    def plural(n, word):
        return f"{n} {word}{'' if n == 1 else 's'}"

    feed = []
    for key in order:
        g = groups[key]
        parts = []
        if g["new_repo"]:
            parts.append("launched the repo")
        if g["pr_merged"]:
            parts.append(plural(g["pr_merged"], "PR") + " merged")
        if g["pr_open"]:
            parts.append(plural(g["pr_open"], "PR") + " opened")
        if g["push"]:
            parts.append(plural(g["push"], "push") .replace("pushs", "pushes"))
        if g["branch"] and not parts:
            parts.append(plural(g["branch"], "new branch").replace("branchs", "branches"))
        if g["issue"]:
            parts.append(plural(g["issue"], "issue") + " opened")
        if g["star"] and not parts:
            parts.append("starred it")
        if parts:
            feed.append({"day": g["day"], "repo": g["repo"], "what": " · ".join(parts)})
        if len(feed) == limit:
            break
    return feed


def load_signals():
    try:
        return json.loads(SIGNALS.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def load_focus():
    try:
        return json.loads(FOCUS.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []


# --------------------------------------------------------------------------- svg helpers
def t(x, y, text, size=12, fill="#e0f2fe", font=FONT_MONO, anchor="start", weight=400, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}" {extra}>{escape(str(text))}</text>')


def panel(x, y, w, h, title):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#0b1726" '
            f'stroke="#22d3ee" stroke-opacity="0.25"/>'
            f'<path d="M{x + 14} {y} h40" stroke="#22d3ee" stroke-width="2"/>'
            + t(x + 16, y + 26, title, 11, "#67e8f9", extra='letter-spacing="2.5"'))


def clip(text, n):
    text = str(text)
    return text if len(text) <= n else text[:n - 1] + "\u2026"


def when(day, today):
    delta = (today - day).days
    if delta <= 0:
        return "today"
    if delta == 1:
        return "yesterday"
    if delta < 7:
        return f"{delta} days ago"
    return day.strftime("%d %b")


# --------------------------------------------------------------------------- mission control
def mission_control(d, signals, focus, now):
    W, H = 1000, 360
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'role="img" aria-label="Mission control for {USER}: recent activity, current focus and visitor signals">',
           '<style>.pulse{animation:p 2.2s ease-in-out infinite}@keyframes p{50%{opacity:.25}}'
           '.fade{animation:f .9s ease-out both}@keyframes f{from{opacity:0;transform:translateX(-8px)}}'
           '.ping{animation:ping 2.4s ease-out infinite;transform-box:fill-box;transform-origin:center}'
           '@keyframes ping{0%{transform:scale(1);opacity:.7}100%{transform:scale(3.2);opacity:0}}'
           '.caret{animation:c 1s steps(1) infinite}@keyframes c{50%{opacity:0}}</style>',
           f'<rect width="{W}" height="{H}" rx="18" fill="#050b14"/>',
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#22d3ee" stroke-opacity=".35"/>',
           '<circle cx="30" cy="30" r="5" fill="#4ade80" class="pulse"/>',
           t(44, 35, "MISSION CONTROL", 15, "#e0f2fe", FONT_SANS, weight=700, extra='letter-spacing="3"'),
           t(W - 28, 35, f"LIVE \u00b7 synced {now.strftime('%d %b %Y, %H:%M')} IST", 11, "#7dd3fc", anchor="end")]

    # activity feed: a timeline of what I actually shipped recently
    out.append(panel(24, 56, 420, 280, "ACTIVITY FEED"))
    feed = d["feed"]
    if feed:
        x0, y0, step = 52, 100, 46
        out.append(f'<line x1="{x0}" y1="{y0 - 6}" x2="{x0}" y2="{y0 + step * (len(feed) - 1)}" '
                   f'stroke="#22d3ee" stroke-opacity=".25" stroke-dasharray="3 4"/>')
        for i, item in enumerate(feed):
            y = y0 + i * step
            color = "#4ade80" if i == 0 else "#22d3ee"
            ping = f'<circle cx="{x0}" cy="{y - 4}" r="5" fill="{color}" class="ping"/>' if i == 0 else ""
            out.append(f'<g class="fade" style="animation-delay:{i * .15:.2f}s">{ping}'
                       f'<circle cx="{x0}" cy="{y - 4}" r="5" fill="#0b1726" stroke="{color}" stroke-width="2"/>'
                       + t(70, y, clip(item["repo"], 30), 14, "#ecfeff", FONT_SANS, weight=700)
                       + t(424, y, when(item["day"], now.date()), 10.5, "#7dd3fc", anchor="end")
                       + t(70, y + 18, clip(item["what"], 46), 11, "#94a3b8") + '</g>')
    else:
        out.append(t(44, 110, "Quiet week \u2014 something is cooking.", 13, "#e0f2fe"))

    # current focus: edit data/focus.json to change these lines
    out.append(panel(460, 56, 290, 280, "CURRENT FOCUS"))
    for i, item in enumerate(focus[:4]):
        y = 104 + i * 58
        out.append(f'<g class="fade" style="animation-delay:{.2 + i * .15:.2f}s">'
                   + t(480, y, clip(item.get("label", ""), 22).upper(), 10, "#a78bfa", extra='letter-spacing="2"')
                   + t(480, y + 22, clip(item.get("value", ""), 30), 14, "#ecfeff", FONT_SANS, weight=600)
                   + '</g>')
    out.append(f'<rect x="480" y="{104 + min(len(focus), 4) * 58 - 30}" width="8" height="15" fill="#22d3ee" class="caret"/>'
               if focus else t(480, 110, "Add lines in data/focus.json", 12, "#7dd3fc"))

    # signal log (guestbook)
    out.append(panel(766, 56, 210, 280, "SIGNAL LOG"))
    if signals:
        for i, s in enumerate(signals[:7]):
            y = 102 + i * 32
            out.append(f'<g class="fade" style="animation-delay:{i * .12:.2f}s">'
                       f'<circle cx="790" cy="{y - 4}" r="3" fill="#a78bfa"/>'
                       + t(802, y, "@" + clip(s["login"], 14), 12.5, "#e0f2fe")
                       + t(958, y + 15, s["date"], 9.5, "#7dd3fc", anchor="end") + '</g>')
    else:
        out.append(f'<circle cx="871" cy="160" r="22" fill="none" stroke="#a78bfa" stroke-opacity=".5"/>'
                   f'<circle cx="871" cy="160" r="6" fill="#a78bfa" class="ping"/>'
                   f'<circle cx="871" cy="160" r="6" fill="#a78bfa"/>')
        out.append(t(871, 214, "No signals yet.", 13, "#e0f2fe", anchor="middle"))
        out.append(t(871, 236, "Be the first \u2014 use", 11, "#7dd3fc", anchor="middle"))
        out.append(t(871, 254, "'Leave a signal' below.", 11, "#7dd3fc", anchor="middle"))
    out.append("</svg>")
    return "\n".join(out)


# --------------------------------------------------------------------------- galaxy
def _jitter(key, spread):
    h = int(hashlib.md5(key.encode()).hexdigest()[:8], 16)
    return ((h % 1000) / 1000 - 0.5) * spread


def galaxy(d, now):
    W, H = 1000, 300
    weeks = d["weeks"]
    peak = max((c for w in weeks for c in w), default=0) or 1
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'role="img" aria-label="Contribution galaxy: {d["total"]} contributions in the last year">',
           '<defs><radialGradient id="neb1" cx=".3" cy=".4" r=".6"><stop offset="0" stop-color="#7c3aed" stop-opacity=".28"/>'
           '<stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="neb2" cx=".75" cy=".6" r=".55"><stop offset="0" stop-color="#0891b2" stop-opacity=".3"/>'
           '<stop offset="1" stop-color="#0891b2" stop-opacity="0"/></radialGradient>'
           '<filter id="g" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.4" result="b"/>'
           '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
           '<style>.tw{animation:tw 3.2s ease-in-out infinite}@keyframes tw{50%{opacity:.35}}'
           '.path{stroke-dasharray:4 7;animation:flow 30s linear infinite}@keyframes flow{to{stroke-dashoffset:-400}}</style>',
           f'<rect width="{W}" height="{H}" rx="18" fill="#03060c"/>',
           f'<rect width="{W}" height="{H}" rx="18" fill="url(#neb1)"/>',
           f'<rect width="{W}" height="{H}" rx="18" fill="url(#neb2)"/>',
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#a78bfa" stroke-opacity=".3"/>',
           t(28, 36, "CONTRIBUTION GALAXY", 15, "#e0f2fe", FONT_SANS, weight=700, extra='letter-spacing="3"'),
           t(W - 28, 36, f"{d['total']} contributions · 1 star = 1 day", 11, "#c4b5fd", anchor="end")]

    left, top, cw, ch = 40, 70, (W - 80) / max(len(weeks), 1), 28
    brightest = []
    stars_start = len(out)
    for wi, week in enumerate(weeks):
        best = None
        for di, count in enumerate(week):
            key = f"{wi}-{di}"
            x = left + wi * cw + cw / 2 + _jitter(key + "x", cw * .8)
            y = top + di * ch + ch / 2 + _jitter(key + "y", ch * .8)
            if count == 0:
                out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r=".9" fill="#64748b" opacity=".45"/>')
                continue
            level = count / peak
            r = 1.8 + 3.6 * level
            color = "#ecfeff" if level > .6 else "#67e8f9" if level > .25 else "#a78bfa"
            delay = (wi * 7 + di) % 32 / 10
            out.append(f'<circle class="tw" style="animation-delay:{delay:.1f}s" cx="{x:.1f}" cy="{y:.1f}" '
                       f'r="{r:.1f}" fill="{color}" filter="url(#g)"/>')
            if best is None or count > best[2]:
                best = (x, y, count)
        if best:
            brightest.append(best)

    if len(brightest) > 1:  # constellation line through each week's brightest day, drawn behind the stars
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in brightest)
        out.insert(stars_start, f'<polyline class="path" points="{pts}" fill="none" stroke="#67e8f9" '
                                f'stroke-opacity=".35" stroke-width="1"/>')

    out.append(t(28, H - 20, "older ←", 10.5, "#7dd3fc"))
    out.append(t(W - 28, H - 20, f"→ {now.strftime('%d %b %Y')}", 10.5, "#7dd3fc", anchor="end"))
    out.append("</svg>")
    return "\n".join(out)


# --------------------------------------------------------------------------- main
def main():
    now = datetime.now(IST)
    data = fetch()
    signals = load_signals()
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "mission-control.svg").write_text(mission_control(data, signals, load_focus(), now), encoding="utf-8")
    (ASSETS / "galaxy.svg").write_text(galaxy(data, now), encoding="utf-8")
    print(f"ok: {len(data['feed'])} feed items, {data['total']} contributions, {len(signals)} signals")


if __name__ == "__main__":
    main()
