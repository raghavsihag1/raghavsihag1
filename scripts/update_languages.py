"""Regenerate assets/languages.svg from public GitHub language data."""

import html
import json
import urllib.request
from collections import Counter
from pathlib import Path

REPOS_URL = "https://api.github.com/users/raghavsihag1/repos?per_page=100&type=owner"
PALETTE = ["#F48C06", "#22D3EE", "#A855F7", "#FACC15", "#34D399", "#F472B6"]
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "languages.svg"


def fetch_json(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "raghavsihag1-languages-graph"}
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)


def format_number(value):
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def main():
    totals = Counter()
    for repo in fetch_json(REPOS_URL):
        if repo.get("fork"):
            continue
        for language, byte_count in fetch_json(repo["languages_url"]).items():
            totals[language] += byte_count

    top_languages = totals.most_common(4)
    total = sum(byte_count for _, byte_count in top_languages)
    if not total:
        raise SystemExit("No language data found")

    segments = []
    legend = []
    x = 30.0
    for index, (language, byte_count) in enumerate(top_languages):
        percentage = byte_count / total * 100
        width = 460 * percentage / 100
        colour = PALETTE[index % len(PALETTE)]
        rounded = ' rx="6"' if index in (0, len(top_languages) - 1) else ""
        segments.append(
            f'<rect x="{format_number(x)}" y="62" width="{format_number(width)}" '
            f'height="12"{rounded} fill="{colour}"/>'
        )
        x += width

        circle_x = 38 if index % 2 == 0 else 268
        text_x = 52 if index % 2 == 0 else 282
        circle_y = 105 if index < 2 else 140
        text_y = 110 if index < 2 else 145
        legend.append(
            f'<circle cx="{circle_x}" cy="{circle_y}" r="6" fill="{colour}"/>'
            f'<text x="{text_x}" y="{text_y}">'
            f"{html.escape(language)} {percentage:.2f}%</text>"
        )

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="520" height="190" '
        'viewBox="0 0 520 190">'
        '<rect width="520" height="190" rx="10" fill="#0D1117"/>'
        '<text x="30" y="42" font-family="Segoe UI,Ubuntu,sans-serif" '
        'font-size="20" font-weight="600" fill="#F48C06">'
        "Most Used Languages</text>"
        f'<g>{"".join(segments)}</g>'
        '<g font-family="Segoe UI,Ubuntu,sans-serif" font-size="15" '
        f'fill="#FFFFFF">{"".join(legend)}</g>'
        "</svg>"
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
