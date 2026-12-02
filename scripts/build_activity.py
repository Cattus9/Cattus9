#!/usr/bin/env python3
"""Build public GitHub activity images using only the Python standard library.

With GITHUB_TOKEN, contribution data comes from GitHub's GraphQL API. Without
one, a local preview may use the publicly visible contributions calendar.
"""
from __future__ import annotations

import base64
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "Cattus9")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HEADERS = {"User-Agent": "profile-activity", "Accept": "application/vnd.github+json"}

THEMES = {
    "dark": {"bg": "#121212", "border": "#4a2437", "fg": "#f3eaf0", "muted": "#c4b0bb", "grid": ["#222222", "#3a1c2c", "#662641", "#8c325c", "#b45c80"], "snake": "#f3eaf0"},
    "light": {"bg": "#ffffff", "border": "#e3e3e3", "fg": "#0b0b0b", "muted": "#585858", "grid": ["#eeeeee", "#ead2dd", "#d09bb3", "#af6a89", "#8c325c"], "snake": "#252025"},
}


def request(url: str, body: dict | None = None) -> bytes:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = dict(HEADERS)
    if TOKEN and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {TOKEN}"
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()


def json_request(url: str, body: dict | None = None) -> dict | list:
    return json.loads(request(url, body).decode("utf-8"))


class PublicCalendar(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.days: list[tuple[str, int]] = []
        self.in_total = False
        self.total_text = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = dict(attrs)
        if tag == "td" and attrs_dict.get("data-date") and attrs_dict.get("data-level") is not None:
            self.days.append((attrs_dict["data-date"], int(attrs_dict["data-level"])))
        if tag == "h2" and attrs_dict.get("id") == "js-contribution-activity-description":
            self.in_total = True

    def handle_data(self, data: str) -> None:
        if self.in_total:
            self.total_text += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "h2":
            self.in_total = False


def calendar() -> tuple[int, list[tuple[str, int]]]:
    if TOKEN:
        try:
            query = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionLevel}}}}}}"""
            result = json_request("https://api.github.com/graphql", {"query": query, "variables": {"login": OWNER}})
            if result.get("errors"):
                raise RuntimeError("GitHub GraphQL could not read the contribution calendar")
            data = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            levels = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
            days = [(item["date"], levels[item["contributionLevel"]]) for week in data["weeks"] for item in week["contributionDays"]]
            if not days:
                raise ValueError("The contribution calendar was empty")
            return data["totalContributions"], days
        except (KeyError, TypeError, ValueError, RuntimeError, urllib.error.URLError, TimeoutError):
            print("GraphQL unavailable; reading the public contribution calendar instead.")
    parser = PublicCalendar()
    parser.feed(request(f"https://github.com/users/{urllib.parse.quote(OWNER)}/contributions").decode("utf-8"))
    match = re.search(r"[\d,]+", parser.total_text)
    if not match or not parser.days:
        raise RuntimeError("Could not read the public contributions calendar")
    return int(match.group().replace(",", "")), parser.days


def public_counts() -> tuple[int, int, int, dict[str, int]]:
    user = json_request(f"https://api.github.com/users/{urllib.parse.quote(OWNER)}")
    page = 1
    repositories = []
    while True:
        batch = json_request(f"https://api.github.com/users/{urllib.parse.quote(OWNER)}/repos?type=owner&per_page=100&page={page}")
        repositories.extend(repo for repo in batch if not repo["fork"] and not repo["archived"] and repo["name"].lower() != OWNER.lower())
        if len(batch) < 100:
            break
        page += 1
    languages: dict[str, int] = {}
    for repo in repositories:
        for language, count in json_request(repo["languages_url"]).items():
            languages[language] = languages.get(language, 0) + count
    return sum(repo["stargazers_count"] for repo in repositories), user["followers"], len(repositories), languages


def font_css() -> str:
    rules = []
    for weight in (400, 500):
        data = base64.b64encode((ROOT / "fonts" / f"geist-latin-{weight}.woff2").read_bytes()).decode("ascii")
        rules.append(f"@font-face{{font-family:ProfileGeist;src:url(data:font/woff2;base64,{data}) format('woff2');font-weight:{weight};}}")
    return "".join(rules)


def stats_svg(theme: dict, values: tuple[int, int, int, int], css: str, languages: dict[str, int]) -> str:
    labels = ("Contributions", "Stars", "Followers", "Projects")
    columns = []
    for index, (label, value) in enumerate(zip(labels, values)):
        x = 44 + index * 205
        columns.append(f'<text x="{x}" y="61" font-size="27" font-weight="500" fill="{theme["fg"]}">{value:,}</text>')
        columns.append(f'<text x="{x}" y="92" font-size="13" fill="{theme["muted"]}">{label}</text>')
        if index:
            columns.append(f'<path d="M{x-22} 26v76" stroke="{theme["border"]}"/>')
    ordered = sorted(languages.items(), key=lambda item: item[1], reverse=True)
    total = sum(languages.values())
    top = ordered[:4]
    other = total - sum(value for _, value in top)
    if other:
        top.append(("Other", other))
    colors = ['#8c325c', '#773053', '#662641', '#573046', '#45303c']
    language_parts = [f'<path d="M22 120h836" stroke="{theme["border"]}"/>', f'<text x="44" y="151" font-size="13" fill="{theme["muted"]}">Languages</text>']
    x = 44.0
    for index, (language, value) in enumerate(top):
        width = value / total * 792 if total else 0
        language_parts.append(f'<rect x="{x:.2f}" y="165" width="{width:.2f}" height="6" fill="{colors[index]}"/>')
        x += width
    for index, (language, value) in enumerate(top):
        x = 44 + index * 160
        label = html.escape(language)
        language_parts.append(f'<circle cx="{x + 4}" cy="202" r="4" fill="{colors[index]}"/><text x="{x + 14}" y="207" font-size="12" fill="{theme["muted"]}">{label} {value / total * 100:.1f}%</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="235" viewBox="0 0 880 235" role="img" aria-label="GitHub statistics and programming languages"><style>{css} text{{font-family:ProfileGeist,Arial,sans-serif}}</style><rect x=".5" y=".5" width="879" height="234" rx="16" fill="{theme['bg']}" stroke="{theme['border']}"/>{''.join(columns)}{''.join(language_parts)}</svg>'''


def snake_svg(theme: dict, days: list[tuple[str, int]]) -> str:
    parsed = [(date.fromisoformat(day), max(0, min(4, level))) for day, level in days]
    first = min(day for day, _ in parsed)
    # Align week columns to Sunday, matching GitHub's contribution graph.
    sunday_offset = (first.weekday() + 1) % 7
    by_day = dict(parsed)
    cells = []
    for day, level in sorted(by_day.items()):
        row = (day.weekday() + 1) % 7
        col = ((day - first).days + sunday_offset) // 7
        x, y = 31 + col * 15, 20 + row * 15
        cells.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{theme["grid"][level]}"/>')
    columns = max(((day - first).days + sunday_offset) // 7 for day in by_day) + 1
    # Traverse alternating rows to create a continuous route across the graph.
    points = []
    for row in range(7):
        cols = range(columns) if row % 2 == 0 else range(columns - 1, -1, -1)
        points.extend((36.5 + col * 15, 25.5 + row * 15) for col in cols)
    route = "M" + " L".join(f"{x:g},{y:g}" for x, y in points)
    trail = []
    for index in reversed(range(5)):
        opacity = 1 - index * .14
        trail.append(f'<circle r="4.8" fill="{theme["snake"]}" opacity="{opacity:.2f}"><animateMotion dur="36s" begin="-{index * .09:.2f}s" repeatCount="indefinite" path="{route}"/></circle>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="146" viewBox="0 0 880 146" role="img" aria-label="Animated snake moving across the public GitHub contribution calendar"><style>@media (prefers-reduced-motion: reduce){{.motion{{display:none}}}}</style><rect x=".5" y=".5" width="879" height="145" rx="16" fill="{theme['bg']}" stroke="{theme['border']}"/>{''.join(cells)}<g class="motion">{''.join(trail)}</g></svg>'''


def main() -> None:
    total, days = calendar()
    stars, followers, repos, languages = public_counts()
    css = font_css()
    for name, theme in THEMES.items():
        (ROOT / f"stats-neutral-{name}.svg").write_text(stats_svg(theme, (total, stars, followers, repos), css, languages), encoding="utf-8")
        if '--stats-only' not in sys.argv:
            (ROOT / f"snake-{name}.svg").write_text(snake_svg(theme, days), encoding="utf-8")
    print(f"Built public activity cards for {OWNER}: {total} contributions, {stars} stars, {followers} followers, {repos} projects.")


if __name__ == "__main__":
    main()
