#!/usr/bin/env python3
"""Fetch live GitHub telemetry (paginated) and render assets/header.svg."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

GRAPHQL_URL = "https://api.github.com/graphql"
USERNAME = os.getenv("GITHUB_USERNAME", "gtfrans2re")
OUTPUT_PATH = Path(os.getenv("HEADER_OUTPUT", "assets/header.svg"))

# If PROFILE_STATS_TOKEN (a user PAT with read:user + repo) is provided,
# query `viewer` so REPOS matches your full owned total (public + private, e.g. 59).
# Otherwise fall back to GITHUB_TOKEN and count all PUBLIC owned repos (paginated).
PAT_TOKEN = os.getenv("PROFILE_STATS_TOKEN", "").strip()
FALLBACK_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()

VIEWER_QUERY = """
query($cursor: String) {
  viewer {
    contributionsCollection {
      contributionCalendar {
        totalContributions
      }
    }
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

PUBLIC_USER_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, after: $cursor) {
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


def graphql_request(query: str, variables: dict, token: str) -> dict:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-profile-telemetry",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API HTTP {exc.code}: {err_body}") from exc

    if "errors" in body:
        raise RuntimeError(f"GitHub GraphQL errors: {body['errors']}")
    return body["data"]


def fetch_metrics() -> tuple[int, int, int]:
    use_viewer = bool(PAT_TOKEN)
    token = PAT_TOKEN if use_viewer else FALLBACK_TOKEN
    if not token:
        raise RuntimeError("Set PROFILE_STATS_TOKEN or GITHUB_TOKEN before running.")

    cursor: str | None = None
    total_contribs = 0
    total_repos = 0
    total_stars = 0

    while True:
        if use_viewer:
            data = graphql_request(VIEWER_QUERY, {"cursor": cursor}, token)
            root = data["viewer"]
        else:
            data = graphql_request(
                PUBLIC_USER_QUERY, {"login": USERNAME, "cursor": cursor}, token
            )
            root = data["user"]

        total_contribs = int(
            root["contributionsCollection"]["contributionCalendar"]["totalContributions"]
        )
        repo_conn = root["repositories"]
        total_repos = int(repo_conn["totalCount"])
        total_stars += sum(int(node["stargazerCount"]) for node in repo_conn["nodes"])

        page_info = repo_conn["pageInfo"]
        if not page_info["hasNextPage"]:
            break
        cursor = page_info["endCursor"]

    return total_contribs, total_repos, total_stars


def render_svg(contribs: int, repos: int, stars: int) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="150" viewBox="0 0 900 150" role="img" aria-label="ROS 2 Telemetry Console Header">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
    </style>
  </defs>

  <rect x="1" y="1" width="898" height="148" rx="10" fill="url(#bg)" stroke="#30363d" stroke-width="1.5"/>

  <text x="28" y="36" class="mono" font-size="12" fill="#58a6ff">
    <tspan fill="#3fb950">[INFO]</tspan> [ros2_node: {USERNAME}] // MONTREAL, QC · EDGE AI &amp; PHYSICAL AI
  </text>

  <text x="28" y="74" class="sans" font-size="28" font-weight="700" fill="#f0f6fc">
    Francois Gonothi Toure
  </text>

  <text x="28" y="102" class="mono" font-size="13" fill="#8b949e">
    AI/ML &amp; Physical AI Engineer · M.Sc. CS (AI, Distinction) · 4x IEEE 2026 Author
  </text>

  <text x="28" y="128" class="mono" font-size="12" fill="#58a6ff">
    STATUS: <tspan fill="#3fb950" font-weight="700">ONLINE</tspan>  |  1Y_CONTRIBS: {contribs}  |  REPOS: {repos}  |  STARS: {stars}
  </text>

  <!-- ROS 2 Robot Glyph -->
  <g transform="translate(806, 46)" fill="none" stroke="#2f81f7" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
    <line x1="28" y1="0" x2="28" y2="12"/>
    <circle cx="28" cy="-2" r="3" fill="#58a6ff" stroke="none"/>
    <rect x="4" y="12" width="48" height="34" rx="8" fill="#16233a"/>
    <circle cx="19" cy="28" r="4" fill="#58a6ff" stroke="none"/>
    <circle cx="37" cy="28" r="4" fill="#58a6ff" stroke="none"/>
    <line x1="18" y1="38" x2="38" y2="38" stroke="#58a6ff" stroke-width="2.5"/>
    <line x1="0" y1="24" x2="4" y2="24"/>
    <line x1="52" y1="24" x2="56" y2="24"/>
    <rect x="11" y="46" width="10" height="8" rx="2" fill="#2f81f7" stroke="none"/>
    <rect x="35" y="46" width="10" height="8" rx="2" fill="#2f81f7" stroke="none"/>
  </g>
</svg>
"""


def main() -> int:
    contribs, repos, stars = fetch_metrics()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(render_svg(contribs, repos, stars), encoding="utf-8")
    print(f"Updated {OUTPUT_PATH} -> 1Y_CONTRIBS={contribs}, REPOS={repos}, STARS={stars}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
