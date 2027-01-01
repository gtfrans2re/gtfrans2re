import datetime
import json
import os
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

USERNAME = os.getenv("GITHUB_USERNAME", "gtfrans2re")
PROFILE_TOKEN = os.getenv("PROFILE_TOKEN", "").strip()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
TOKEN = PROFILE_TOKEN or GITHUB_TOKEN

CALENDAR_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

REPOS_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, after: $cursor) {
      totalCount
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        stargazerCount
      }
    }
  }
}
"""


def graphql_request(query: str, variables: dict) -> dict:
    if not TOKEN:
        raise RuntimeError("Missing GITHUB_TOKEN or PROFILE_TOKEN environment variable.")

    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-profile-bot",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API HTTP {exc.code}: {err_body}") from exc

    if "errors" in payload:
        raise RuntimeError(f"GitHub GraphQL errors: {payload['errors']}")
    return payload["data"]["user"]


def fetch_github_data():
    cal_data = graphql_request(CALENDAR_QUERY, {"login": USERNAME})
    calendar = cal_data["contributionsCollection"]["contributionCalendar"]

    cursor = None
    total_repos = 0
    total_stars = 0

    while True:
        repo_data = graphql_request(
            REPOS_QUERY,
            {"login": USERNAME, "cursor": cursor},
        )
        repos = repo_data["repositories"]
        total_repos = repos["totalCount"]
        total_stars += sum(node["stargazerCount"] for node in repos["nodes"])

        page_info = repos["pageInfo"]
        if not page_info["hasNextPage"]:
            break
        cursor = page_info["endCursor"]

    return calendar, total_repos, total_stars


def voxel_colors(count):
    if count == 0:
        return ("#161b22", "#11161d", "#0d1117")
    if count <= 2:
        return ("#0e4429", "#0a3320", "#072617")
    if count <= 5:
        return ("#006d32", "#005427", "#003d1c")
    if count <= 10:
        return ("#26a641", "#1e8534", "#166627")
    return ("#39d353", "#2ea043", "#238636")


def render_occupancy_grid(weeks, total_contribs, total_stars, total_repos):
    width, height = 900, 340
    ox, oy = 450, 58
    dx, dy = 7.4, 3.7

    polys = []
    max_c = max(
        (d["contributionCount"] for w in weeks for d in w["contributionDays"]),
        default=1,
    )

    for wi, week in enumerate(weeks[-52:]):
        for di, day in enumerate(week["contributionDays"]):
            c = day["contributionCount"]
            h = 3 if c == 0 else min(58, 6 + int((c / max(max_c, 1)) * 52))
            cx = ox + (wi - di) * dx - 165
            cy = oy + (wi + di) * dy + 10

            top_c, left_c, right_c = voxel_colors(c)

            t0 = (cx, cy - h)
            t1 = (cx + dx, cy + dy - h)
            t2 = (cx, cy + 2 * dy - h)
            t3 = (cx - dx, cy + dy - h)

            b1 = (cx + dx, cy + dy)
            b2 = (cx, cy + 2 * dy)
            b3 = (cx - dx, cy + dy)

            fmt = lambda pts: " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            polys.append(
                f'<polygon points="{fmt([t3, t2, b2, b3])}" fill="{left_c}" stroke="#0d1117" stroke-width="0.4"/>'
            )
            polys.append(
                f'<polygon points="{fmt([t2, t1, b1, b2])}" fill="{right_c}" stroke="#0d1117" stroke-width="0.4"/>'
            )
            polys.append(
                f'<polygon points="{fmt([t0, t1, t2, t3])}" fill="{top_c}" stroke="#0d1117" stroke-width="0.4"/>'
            )

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <style>
    .bg {{ fill: #0d1117; stroke: #30363d; stroke-width: 1.5; }}
    .hud {{ font-family: monospace; font-size: 11px; fill: #8b949e; }}
    .accent {{ fill: #58a6ff; font-weight: 600; }}
    .green {{ fill: #39d353; font-weight: 600; }}
    .pulse {{ animation: blink 2.2s ease-in-out infinite; }}
    @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
  </style>
  <rect class="bg" x="1" y="1" width="{width - 2}" height="{height - 2}" rx="10"/>

  <circle cx="22" cy="22" r="4.5" fill="#39d353" class="pulse"/>
  <text class="hud" x="34" y="26">
    <tspan class="accent">/{escape(USERNAME)}/occupancy_grid_3d</tspan> // 52-WEEK CONTRIBUTION VOXEL MAP (RVIZ2_STYLE)
  </text>
  <text class="hud" x="{width - 22}" y="26" text-anchor="end">FRAME: base_link</text>

  <g>{''.join(polys)}</g>

  <g transform="translate(36, 275)">
    <line x1="0" y1="0" x2="22" y2="-11" stroke="#f85149" stroke-width="2"/>
    <line x1="0" y1="0" x2="-22" y2="-11" stroke="#3fb950" stroke-width="2"/>
    <line x1="0" y1="0" x2="0" y2="-24" stroke="#58a6ff" stroke-width="2"/>
    <text class="hud" x="25" y="-10" fill="#f85149">X</text>
    <text class="hud" x="-32" y="-10" fill="#3fb950">Y</text>
    <text class="hud" x="-3" y="-28" fill="#58a6ff">Z</text>
  </g>

  <line x1="18" y1="304" x2="{width - 18}" y2="304" stroke="#21262d" stroke-width="1"/>
  <text class="hud" x="22" y="324">
    CONTRIBUTIONS (1Y): <tspan class="green">{total_contribs}</tspan> | REPOS: <tspan class="accent">{total_repos}</tspan> | STARS: <tspan class="accent">{total_stars}</tspan>
  </text>
  <text class="hud" x="{width - 22}" y="324" text-anchor="end">SYNC: {now}</text>
</svg>
"""


def render_header(total_contribs, total_stars, total_repos):
    tag_text = escape(f"[ros2_node: {USERNAME}] // MONTREAL, QC · EDGE AI & PHYSICAL AI")
    sub_text = escape("AI/ML & Physical AI Engineer · M.Sc. CS (AI, Distinction) · 4x IEEE 2026 Author")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 135" width="900" height="135">
  <style>
    .bg {{ fill: #0d1117; stroke: #30363d; stroke-width: 1.5; }}
    .title {{ font-family: monospace; font-size: 22px; font-weight: 700; fill: #f0f6fc; }}
    .sub {{ font-family: monospace; font-size: 12px; fill: #8b949e; }}
    .tag {{ font-family: monospace; font-size: 11px; fill: #58a6ff; }}
    .ok {{ fill: #39d353; }}
    .scan {{ animation: pulse 1.8s ease-in-out infinite; }}
    .rover {{ animation: bob 2.4s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.2; }} }}
    @keyframes bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-3px); }} }}
  </style>
  <rect class="bg" x="1" y="1" width="898" height="133" rx="10"/>
  <text class="tag" x="24" y="30"><tspan class="ok">[INFO]</tspan> {tag_text}</text>
  <text class="title" x="24" y="66">Francois Gonothi Toure</text>
  <text class="sub" x="24" y="92">{sub_text}</text>
  <text class="tag" x="24" y="116">STATUS: <tspan class="ok">ONLINE</tspan> | 1Y_CONTRIBS: {total_contribs} | REPOS: {total_repos} | STARS: {total_stars}</text>

  <g transform="translate(785, 36)">
    <g class="rover">
      <rect x="26" y="4" width="24" height="10" rx="2" fill="#30363d"/>
      <rect x="30" y="7" width="16" height="4" fill="#39d353" class="scan"/>
      <rect x="35" y="14" width="6" height="6" fill="#484f58"/>
      <rect x="10" y="20" width="56" height="26" rx="4" fill="#1f6feb"/>
      <rect x="18" y="26" width="40" height="12" rx="2" fill="#0d1117"/>
      <rect x="24" y="29" width="8" height="6" rx="1" fill="#58a6ff"/>
      <rect x="44" y="29" width="8" height="6" rx="1" fill="#58a6ff"/>
      <rect x="6" y="44" width="16" height="12" rx="3" fill="#8b949e"/>
      <rect x="54" y="44" width="16" height="12" rx="3" fill="#8b949e"/>
      <rect x="10" y="48" width="8" height="4" fill="#0d1117"/>
      <rect x="58" y="48" width="8" height="4" fill="#0d1117"/>
    </g>
  </g>
</svg>
"""


def main():
    os.makedirs("assets", exist_ok=True)
    cal, total_repos, total_stars = fetch_github_data()
    total_contribs = cal["totalContributions"]

    grid_svg = render_occupancy_grid(cal["weeks"], total_contribs, total_stars, total_repos)
    header_svg = render_header(total_contribs, total_stars, total_repos)

    ET.fromstring(grid_svg)
    ET.fromstring(header_svg)

    with open("assets/occupancy_grid.svg", "w", encoding="utf-8") as f:
        f.write(grid_svg)
    with open("assets/header.svg", "w", encoding="utf-8") as f:
        f.write(header_svg)

    token_mode = "PROFILE_TOKEN" if PROFILE_TOKEN else "GITHUB_TOKEN (public repos only)"
    print(
        f"[{token_mode}] Synced telemetry -> 1Y_CONTRIBS={total_contribs}, "
        f"REPOS={total_repos}, STARS={total_stars}"
    )


if __name__ == "__main__":
    main()
