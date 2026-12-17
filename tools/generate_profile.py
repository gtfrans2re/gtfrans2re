import datetime
import json
import os
import urllib.request

USERNAME = os.getenv("GITHUB_USERNAME", "gtfrans2re")
TOKEN = os.getenv("PROFILE_TOKEN") or os.getenv("GITHUB_TOKEN")

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes { stargazerCount }
    }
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

def fetch_github_data():
    if not TOKEN:
        raise RuntimeError("Missing GITHUB_TOKEN or PROFILE_TOKEN environment variable.")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "gtfrans2re-profile-bot",
        },
    )
    with urllib.request.urlopen(req) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]

def voxel_colors(count):
    # RViz2 / LiDAR intensity palette: (top, left, right)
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
    ox, oy = 450, 58          # isometric origin
    dx, dy = 7.4, 3.7         # isometric tile half-width / half-height

    polys = []
    max_c = max(
        (d["contributionCount"] for w in weeks for d in w["contributionDays"]),
        default=1,
    )

    # Render back-to-front for proper painter's algorithm occlusion
    for wi, week in enumerate(weeks[-52:]):
        for di, day in enumerate(week["contributionDays"]):
            c = day["contributionCount"]
            h = 3 if c == 0 else min(58, 6 + int((c / max(max_c, 1)) * 52))
            cx = ox + (wi - di) * dx - 165
            cy = oy + (wi + di) * dy + 10

            top_c, left_c, right_c = voxel_colors(c)

            # Top diamond face (shifted up by h)
            t0 = (cx, cy - h)
            t1 = (cx + dx, cy + dy - h)
            t2 = (cx, cy + 2 * dy - h)
            t3 = (cx - dx, cy + dy - h)

            # Base points
            b1 = (cx + dx, cy + dy)
            b2 = (cx, cy + 2 * dy)
            b3 = (cx - dx, cy + dy)

            fmt = lambda pts: " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            polys.append(f'<polygon points="{fmt([t3, t2, b2, b3])}" fill="{left_c}" stroke="#0d1117" stroke-width="0.4"/>')
            polys.append(f'<polygon points="{fmt([t2, t1, b1, b2])}" fill="{right_c}" stroke="#0d1117" stroke-width="0.4"/>')
            polys.append(f'<polygon points="{fmt([t0, t1, t2, t3])}" fill="{top_c}" stroke="#0d1117" stroke-width="0.4"/>')

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%">
  <style>
    .bg {{ fill: #0d1117; stroke: #30363d; stroke-width: 1.5; }}
    .hud {{ font-family: 'Fira Code', ui-monospace, monospace; font-size: 11px; fill: #8b949e; }}
    .accent {{ fill: #58a6ff; font-weight: 600; }}
    .green {{ fill: #39d353; font-weight: 600; }}
    .pulse {{ animation: blink 2.2s ease-in-out infinite; }}
    @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
  </style>
  <rect class="bg" x="1" y="1" width="{width-2}" height="{height-2}" rx="10"/>

  <!-- Header Telemetry -->
  <circle cx="22" cy="22" r="4.5" fill="#39d353" class="pulse"/>
  <text class="hud" x="34" y="26">
    <tspan class="accent">/gtfrans2re/occupancy_grid_3d</tspan>  //  52-WEEK CONTRIBUTION VOXEL MAP (RVIZ2_STYLE)
  </text>
  <text class="hud" x="{width-22}" y="26" text-anchor="end">FRAME: base_link</text>

  <!-- Isometric Voxels -->
  <g>{''.join(polys)}</g>

  <!-- Coordinate Frame Gizmo -->
  <g transform="translate(36, 275)">
    <line x1="0" y1="0" x2="22" y2="-11" stroke="#f85149" stroke-width="2"/>
    <line x1="0" y1="0" x2="-22" y2="-11" stroke="#3fb950" stroke-width="2"/>
    <line x1="0" y1="0" x2="0" y2="-24" stroke="#58a6ff" stroke-width="2"/>
    <text class="hud" x="25" y="-10" fill="#f85149">X</text>
    <text class="hud" x="-32" y="-10" fill="#3fb950">Y</text>
    <text class="hud" x="-3" y="-28" fill="#58a6ff">Z</text>
  </g>

  <!-- Footer HUD -->
  <line x1="18" y1="304" x2="{width-18}" y2="304" stroke="#21262d" stroke-width="1"/>
  <text class="hud" x="22" y="324">
    CONTRIBUTIONS (1Y): <tspan class="green">{total_contribs}</tspan>   |   REPOS: <tspan class="accent">{total_repos}</tspan>   |   STARS: <tspan class="accent">{total_stars}</tspan>
  </text>
  <text class="hud" x="{width-22}" y="324" text-anchor="end">SYNC: {now}</text>
</svg>
"""
    return svg

def render_header(total_contribs, total_stars, total_repos):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 135" width="100%">
  <style>
    .bg {{ fill: #0d1117; stroke: #30363d; stroke-width: 1.5; }}
    .title {{ font-family: 'Fira Code', ui-monospace, monospace; font-size: 22px; font-weight: 700; fill: #f0f6fc; }}
    .sub {{ font-family: 'Fira Code', ui-monospace, monospace; font-size: 12px; fill: #8b949e; }}
    .tag {{ font-family: 'Fira Code', ui-monospace, monospace; font-size: 11px; fill: #58a6ff; }}
    .ok {{ fill: #39d353; }}
    .scan {{ animation: pulse 1.8s ease-in-out infinite; }}
    .rover {{ animation: bob 2.4s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.2; }} }}
    @keyframes bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-3px); }} }}
  </style>
  <rect class="bg" x="1" y="1" width="898" height="133" rx="10"/>
  <text class="tag" x="24" y="30"><tspan class="ok">[INFO]</tspan> [ros2_node: gtfrans2re]  //  MONTREAL, QC  ·  EDGE AI & PHYSICAL AI</text>
  <text class="title" x="24" y="66">Francois Gonothi Toure</text>
  <text class="sub" x="24" y="92">Robotics & Physical AI Engineer  ·  M.Sc. CS (AI, Distinction)  ·  4x IEEE 2026 Author</text>
  <text class="tag" x="24" y="116">STATUS: <tspan class="ok">ONLINE</tspan>  |  1Y_CONTRIBS: {total_contribs}  |  REPOS: {total_repos}  |  STARS: {total_stars}</text>

  <!-- Pixel-Art LiDAR Rover Buddy -->
  <g class="rover" transform="translate(780, 32)">
    <!-- LiDAR Dome -->
    <rect x="26" y="4" width="24" height="10" rx="2" fill="#30363d"/>
    <rect x="30" y="7" width="16" height="4" fill="#39d353" class="scan"/>
    <rect x="35" y="14" width="6" height="6" fill="#484f58"/>
    <!-- Chassis -->
    <rect x="10" y="20" width="56" height="26" rx="4" fill="#1f6feb"/>
    <!-- Visor / Eyes -->
    <rect x="18" y="26" width="40" height="12" rx="2" fill="#0d1117"/>
    <rect x="24" y="29" width="8" height="6" rx="1" fill="#58a6ff"/>
    <rect x="44" y="29" width="8" height="6" rx="1" fill="#58a6ff"/>
    <!-- Wheels -->
    <rect x="6" y="44" width="16" height="12" rx="3" fill="#8b949e"/>
    <rect x="54" y="44" width="16" height="12" rx="3" fill="#8b949e"/>
    <rect x="10" y="48" width="8" height="4" fill="#0d1117"/>
    <rect x="58" y="48" width="8" height="4" fill="#0d1117"/>
  </g>
</svg>
"""

def main():
    os.makedirs("assets", exist_ok=True)
    user = fetch_github_data()
    cal = user["contributionsCollection"]["contributionCalendar"]
    total_contribs = cal["totalContributions"]
    total_repos = user["repositories"]["totalCount"]
    total_stars = sum(n["stargazerCount"] for n in user["repositories"]["nodes"])

    with open("assets/occupancy_grid.svg", "w", encoding="utf-8") as f:
        f.write(render_occupancy_grid(cal["weeks"], total_contribs, total_stars, total_repos))
    with open("assets/header.svg", "w", encoding="utf-8") as f:
        f.write(render_header(total_contribs, total_stars, total_repos))

if __name__ == "__main__":
    main()
