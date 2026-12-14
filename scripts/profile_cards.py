"""SVG artwork for the two live sections of the profile."""

from html import escape

LANGUAGE_COLORS = {
    "Vue": "#42b883",
    "JavaScript": "#eab931",
    "Python": "#4584b6",
    "Java": "#d78046",
    "TypeScript": "#528dd3",
}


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
        ("Problems solved", '<path d="M7 6 1 13l6 7m12-14 6 7-6 7"/><path d="m8 13 3 3 6-7" stroke="var(--accent)"/>'),
        ("Contests", '<path d="M5 24V3m0 2c7-6 10 5 17-1v11c-7 6-10-5-17 1z" fill="var(--tint)"/><path d="M2 24h7" stroke="var(--accent)"/>'),
        ("Longest streak", '<path d="M11 1q1 6-4 10l-1-4C-3 27 27 31 22 10l-3 4Q19 7 11 1Z" fill="var(--tint)" stroke="var(--accent)"/><path d="M13 14q-8 10 0 10t0-10" fill="var(--accent)" stroke="none"/>'),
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
            f'  <g class="icon" transform="translate({x} {y - 13})">{icon}</g>',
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
