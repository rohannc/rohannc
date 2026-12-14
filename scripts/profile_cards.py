"""SVG artwork for the two live sections of the profile."""

from html import escape

LANGUAGE_COLORS = {
    "Vue": "#42b883",
    "JavaScript": "#eab931",
    "Python": "#4584b6",
    "Java": "#d78046",
    "TypeScript": "#528dd3",
}

# Inline paths keep the standalone cards independent of remote icon services.
SOLVED_ICON = """    <rect x="0" y="2" width="25" height="21" rx="5" fill="var(--mint)"/>
    <path d="m5 8 4 4-4 4m7 0h3" fill="none" stroke="var(--paper)" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="21" cy="20" r="7.5" fill="#25ae87" stroke="var(--paper)" stroke-width="2"/>
    <path d="m18 20 2 2 4-4.5" stroke="white" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>"""

CONTESTS_ICON = """    <path d="M6 5H0q0 8 8 9M20 5h6q0 8-8 9M13 17v6" fill="none" stroke="var(--mint)" stroke-width="2.5" stroke-linejoin="round"/>
    <path d="M5 2h16v7c0 5-4 9-8 10-4-1-8-5-8-10z" fill="#f9b653"/>
    <path d="M13 2h8v7c0 5-4 9-8 10z" fill="#f19442"/>
    <path d="m13 4.5 1.6 3.2 3.6.5-2.6 2.5.6 3.5-3.2-1.7-3.2 1.7.6-3.5-2.6-2.5 3.6-.5z" fill="#75351c"/>
    <rect x="4" y="1" width="18" height="2.5" rx="1.25" fill="#ffcf78"/>
    <path d="M6 26v-1q0-3.5 4-3.5h6q4 0 4 3.5v1z" fill="var(--ink)"/>"""

STREAK_ICON = """    <path d="M12-1C13 6 5 8 5 15Q3 13 3 10C-2 19 5 27 13 27C22 27 27 18 22 9Q22 13 19 14C21 8 17 2 12-1Z" fill="#ef6244"/>
    <path d="M14 9C14 14 7 15 7 21a6 6 0 0 0 12 0C19 16 16 16 14 9Z" fill="#ffb343"/>
    <path d="M13 18C13 21 10 21 10 24a3 3 0 0 0 6 0Q16 22 13 18Z" fill="#fff1b6"/>
    <path d="M5 1Q5.5 4.5 9 5 5.5 5.5 5 9 4.5 5.5 1 5 4.5 4.5 5 1" fill="#f9b653"/>"""


def card(title, width, height, contents):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
  <title id="title">{escape(title)}</title>
  <style>
    svg {{
      --paper: #fff9ef; --rule: #e7d9c4; --ink: #123f42;
      --copy: #314553; --accent: #ab3828; --mint: #0c6762; --tint: #ffe5c6;
      font-family: 'Segoe UI', system-ui, sans-serif;
    }}
    @media (prefers-color-scheme: dark) {{
      svg {{
        --paper: #142326; --rule: #354547; --ink: #ffedcc;
        --copy: #dfe7e5; --accent: #ff9c76; --mint: #8eded0; --tint: #49322a;
      }}
    }}
    text {{ fill: var(--ink); font-weight: 700; letter-spacing: -.4px; }}
    .label {{ fill: var(--copy); font-weight: 550; letter-spacing: 0; }}
    .accent {{ fill: var(--accent); }}
    .icon {{ fill: none; stroke: var(--mint); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }}
  </style>
  <rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="18" fill="var(--paper)" stroke="var(--rule)"/>
{contents}
</svg>
"""


def stats_card(title, counts, published, mobile):
    width = 360 if mobile else 800
    metrics = (
        ("Problems solved", SOLVED_ICON),
        ("Contests", CONTESTS_ICON),
        ("Longest streak", STREAK_ICON),
    )
    elements = []
    if mobile:
        elements.append('  <path d="M18 54h324M18 108h324M18 162h324" stroke="var(--rule)"/>')
    else:
        elements.append('  <path d="M267 22v70M533 22v70M24 112h752" stroke="var(--rule)"/>')
    for i, ((label, icon), count) in enumerate(zip(metrics, counts)):
        value = f"{count:,}"
        if label == "Longest streak":
            unit = "day" if count == 1 else "days"
            value += f'<tspan font-size="16"> {unit}</tspan>'
        if mobile:
            y = 27 + i * 54
            x = 18
            label_at = f'x="57" y="{y + 6}" font-size="17"'
            count_at = f'x="341" y="{y + 8}" font-size="24" text-anchor="end"'
        else:
            center = (133, 400, 667)[i]
            x, y = center - 13, 28
            label_at = f'x="{center}" y="96" font-size="18" text-anchor="middle"'
            count_at = f'x="{center}" y="73" font-size="33" text-anchor="middle"'
        elements.extend((
            f'  <g transform="translate({x} {y - 13})">\n{icon}\n  </g>',
            f'  <text class="label" {label_at}>{label}</text>',
            f'  <text {count_at}>{value}</text>',
        ))
    height = 204 if mobile else 154
    elements.append(
        f'  <text x="{width // 2}" y="{height - 16}" text-anchor="middle" font-size="15" class="label">'
        f'<tspan class="accent" font-weight="650">Codolio</tspan> snapshot · {published}</text>'
    )
    return card(title, width, height, "\n".join(elements))


def fitted_text(value, x, y, size, width, css=""):
    """Condense long labels, then abbreviate only if needed. Alt text stays complete."""
    units = 0
    for i, char in enumerate(value):
        if char in "ijlftI .-_":
            units += 0.35
        elif char in "MWmw@":
            units += 1
        else:
            units += 0.75 if char.isupper() else 0.62
        if units * size > width * 1.2:
            value = value[:i].rstrip() + "…"
            break
    fit = f' textLength="{width}" lengthAdjust="spacingAndGlyphs"' if units * size > width else ""
    return f'  <text x="{x}" y="{y}" font-size="{size}"{css}{fit}>{escape(value)}</text>'


def push_card(title, name, language, pushed, mobile):
    width, height = (360, 78) if mobile else (800, 68)
    content = []
    if mobile:
        x, y, size, space = 17, 30, 18, 291
        lang_x, date_x, baseline = 22, 205, 60
    else:
        x, y, size, space = 66, 41, 20, 389
        lang_x, date_x, baseline = 475, 610, 40
        content.append("""  <g class="icon" transform="translate(23 20)">
    <path d="M23 22H7a4 4 0 0 0-4 4V6q0-4 4-4h16v20Zm0 0v5h-3M3 26q0 2 4 2h3"/>
    <path d="M10 2v12l4-3 4 3V2" fill="var(--tint)" stroke="var(--accent)"/>
  </g>""")
    content.append(fitted_text(name, x, y, size, space))
    if language:
        color = LANGUAGE_COLORS.get(language, "var(--mint)")
        content.extend((
            f'  <circle cx="{lang_x}" cy="{baseline - 5}" r="5" fill="{color}"/>',
            fitted_text(language, lang_x + 13, baseline, 16, date_x - lang_x - 25, ' class="label"'),
        ))
    content.append(f"""  <g class="icon" transform="translate({date_x} {baseline - 15})">
    <rect x="1" y="3" width="16" height="15" rx="3"/><path d="M1 8h16M5 1v4m8-4v4"/>
  </g>
  <text x="{date_x + 27}" y="{baseline}" class="label" font-size="16">{pushed}</text>
  <g class="icon" transform="translate({width - 37} {y - 14})">
    <path d="M1 14 14 1M3 1h11v11" stroke="var(--accent)"/>
  </g>""")
    return card(title, width, height, "\n".join(content))
