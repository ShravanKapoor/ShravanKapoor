"""Render the live SVG panels for the profile README.

Writes:
  assets/mission-control.svg  - telemetry, language mix, latest activity, signal log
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
IST = timezone(timedelta(hours=5, minutes=30))

FONT_MONO = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Liberation Mono',monospace"
FONT_SANS = "'Segoe UI','Inter',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"
LANG_COLORS = ["#22d3ee", "#a78bfa", "#f472b6", "#facc15", "#4ade80", "#64748b"]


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
    repos = _request(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    own = [r for r in repos if not r["fork"] and r["name"] != USER]

    languages: dict[str, int] = {}
    for r in own:
        for lang, size in _request(r["languages_url"]).items():
            languages[lang] = languages.get(lang, 0) + size

    query = """query($login:String!){ user(login:$login){
      contributionsCollection{ contributionCalendar{ totalContributions
        weeks{ contributionDays{ date contributionCount } } } } } }"""
    cal = _request("https://api.github.com/graphql",
                   {"query": query, "variables": {"login": USER}})
    if "errors" in cal:
        sys.exit(f"GraphQL error: {cal['errors']}")
    calendar = cal["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in calendar["weeks"] for d in w["contributionDays"]]

    latest = max(own, key=lambda r: r["pushed_at"]) if own else None
    return {
        "repos": len(own),
        "stars": sum(r["stargazers_count"] for r in own),
        "live": sum(1 for r in own if r.get("homepage")),
        "languages": languages,
        "total": calendar["totalContributions"],
        "weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in calendar["weeks"]],
        "days": days,
        "latest": latest,
    }


def streaks(days):
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:  # today not counted yet is fine
        i -= 1
    while i >= 0 and counts[i]:
        current += 1
        i -= 1
    active30 = sum(1 for c in counts[-30:] if c)
    return current, longest, active30


def load_signals():
    try:
        return json.loads(SIGNALS.read_text(encoding="utf-8"))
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


def ago(iso):
    then = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return then.astimezone(IST).strftime("%d %b %Y")


# --------------------------------------------------------------------------- mission control
def mission_control(d, signals, now):
    current, longest, active30 = streaks(d["days"])
    W, H = 1000, 360
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'role="img" aria-label="Live GitHub stats for {USER}">',
           '<style>.pulse{animation:p 2.2s ease-in-out infinite}@keyframes p{50%{opacity:.25}}'
           '.grow{animation:g 1.4s cubic-bezier(.2,.8,.2,1) both;transform-box:fill-box;transform-origin:left}'
           '@keyframes g{from{transform:scaleX(0)}}'
           '.fade{animation:f 1s ease-out both}@keyframes f{from{opacity:0;transform:translateY(6px)}}</style>',
           f'<rect width="{W}" height="{H}" rx="18" fill="#050b14"/>',
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#22d3ee" stroke-opacity=".35"/>',
           '<circle cx="30" cy="30" r="5" fill="#4ade80" class="pulse"/>',
           t(44, 35, "MISSION CONTROL", 15, "#e0f2fe", FONT_SANS, weight=700, extra='letter-spacing="3"'),
           t(W - 28, 35, f"LIVE · synced {now.strftime('%d %b %Y, %H:%M')} IST", 11, "#7dd3fc", anchor="end")]

    # telemetry
    out.append(panel(24, 56, 300, 280, "TELEMETRY"))
    stats = [("contributions / yr", d["total"]), ("current streak", f"{current} d"),
             ("longest streak", f"{longest} d"), ("active days / 30", f"{active30}"),
             ("public repos", d["repos"]), ("live deployments", d["live"])]
    for i, (label, value) in enumerate(stats):
        col, row = i % 2, i // 2
        x, y = 44 + col * 140, 110 + row * 78
        out.append(f'<g class="fade" style="animation-delay:{i * .12:.2f}s">'
                   + t(x, y, value, 28, "#ecfeff", FONT_SANS, weight=700)
                   + t(x, y + 22, label, 10.5, "#7dd3fc") + '</g>')

    # language reactor
    out.append(panel(340, 56, 320, 280, "LANGUAGE REACTOR"))
    langs = sorted(d["languages"].items(), key=lambda kv: kv[1], reverse=True)
    total = sum(v for _, v in langs) or 1
    top = langs[:5]
    other = total - sum(v for _, v in top)
    if other > 0:
        top.append(("Other", other))
    bx, by, bw = 360, 92, 280
    cursor = bx
    for i, (name, size) in enumerate(top):
        w = bw * size / total
        out.append(f'<rect class="grow" style="animation-delay:{i * .1:.1f}s" x="{cursor:.1f}" y="{by}" '
                   f'width="{max(w, 1.5):.1f}" height="14" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/>')
        cursor += w
    for i, (name, size) in enumerate(top):
        y = 140 + i * 31
        pct = 100 * size / total
        color = LANG_COLORS[i % len(LANG_COLORS)]
        out.append(f'<circle cx="368" cy="{y - 4}" r="5" fill="{color}"/>'
                   + t(382, y, name, 13, "#e0f2fe")
                   + t(640, y, f"{pct:.1f}%", 13, "#7dd3fc", anchor="end")
                   + f'<rect x="382" y="{y + 7}" width="258" height="3" rx="1.5" fill="#12263a"/>'
                   + f'<rect class="grow" style="animation-delay:{.3 + i * .1:.1f}s" x="382" y="{y + 7}" '
                     f'width="{258 * pct / 100:.1f}" height="3" rx="1.5" fill="{color}"/>')

    # latest transmission + signal log
    out.append(panel(676, 56, 300, 120, "LAST TRANSMISSION"))
    if d["latest"]:
        name = d["latest"]["name"]
        out.append(t(696, 112, name if len(name) <= 24 else name[:23] + "…", 20, "#ecfeff", FONT_SANS, weight=700))
        out.append(t(696, 138, f"pushed {ago(d['latest']['pushed_at'])}", 11.5, "#7dd3fc"))
        lang = d["latest"].get("language") or "—"
        out.append(t(696, 158, f"lang: {lang}", 11.5, "#7dd3fc"))
    out.append(panel(676, 188, 300, 148, "SIGNAL LOG"))
    if signals:
        for i, s in enumerate(signals[:4]):
            y = 236 + i * 24
            out.append(f'<g class="fade" style="animation-delay:{i * .15:.2f}s">'
                       f'<circle cx="702" cy="{y - 4}" r="3" fill="#a78bfa"/>'
                       + t(714, y, "@" + s["login"], 13, "#e0f2fe")
                       + t(956, y, s["date"], 10.5, "#7dd3fc", anchor="end") + '</g>')
    else:
        out.append(t(696, 240, "No signals yet.", 13, "#e0f2fe"))
        out.append(t(696, 262, "Be the first — see the", 11.5, "#7dd3fc"))
        out.append(t(696, 280, "'Leave a signal' link below.", 11.5, "#7dd3fc"))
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
    (ASSETS / "mission-control.svg").write_text(mission_control(data, signals, now), encoding="utf-8")
    (ASSETS / "galaxy.svg").write_text(galaxy(data, now), encoding="utf-8")
    print(f"ok: {data['repos']} repos, {data['total']} contributions, {len(signals)} signals")


if __name__ == "__main__":
    main()
