"""Show the two weeks around the selected rule's largest test error."""
from math import ceil

INK, GRAY, OCHRE = "#232323", "#515151", "#865e31"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
RULES = {
    "mean_7": ("seven-day average", "mean of the previous 7 days"),
    "yesterday": ("previous-day baseline", "yesterday’s count"),
    "week_ago": ("weekly baseline", "same day last week"),
    "same_weekday_4": ("four-week weekday mean", "last 4 matching weekdays"),
}


def plot(rows, model, worst, small):
    if small:
        width, height = 310, 443
        left, right, top, bottom = 48, 284, 147, 359
        size, margin, stroke = 14, 4, 2
    else:
        width, height = 780, 432
        left, right, top, bottom = 68, 744, 112, 350
        size, margin, stroke = 16, 12, 2.5
    upper = 2000 * ceil(max(max(r["actual"], r[model]) for r in rows) / 2000)
    index = rows.index(worst)
    day = worst["date"]
    name, method = RULES[model]
    heading = f"Largest test error for the {name}"
    legend = f"Next-day forecast ({method})"

    def x(i):
        return left + (right - left) * i / (len(rows) - 1)

    def y(value):
        return bottom - (bottom - top) * value / upper

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{heading}, {day}</title>',
        f'<desc id="desc">On {day}, the {name} predicted {worst[model]:,.0f} rentals. '
        f'Capital Bikeshare recorded {worst["actual"]:,}. The solid line shows daily rentals. '
        f'The dashed line shows the next-day forecast using the {method}.</desc>',
        f'<rect width="{width}" height="{height}" fill="white"/>',
        '<g font-family="Arial, Helvetica, sans-serif" font-weight="400" '
        'style="font-variant-numeric:tabular-nums">',
    ]

    def label(px, py, text, font=size, anchor="start", color=INK):
        svg.append(f'<text x="{px:.2f}" y="{py:.2f}" font-size="{font}" text-anchor="{anchor}" '
                   f'fill="{color}">{text}</text>')

    if small:
        label(margin, 18, "Largest test error for the", 16)
        label(margin, 38, f"{name}, {day}", 16)
    else:
        label(margin, 25, f"{heading}, {day}", 19)

    dashed = ' stroke-dasharray="6 4"' if small else ' stroke-dasharray="8 5"'
    series = [("actual", INK, ""), (model, OCHRE, dashed)]
    for i, (_, color, pattern) in enumerate(series):
        px, py = (margin, 61 + i * 23) if small else (margin + 216 * i, 52)
        svg.append(f'<path d="M{px} {py} h30" stroke="{color}" stroke-width="{stroke}"{pattern}/>')
        if small and i == 1:
            label(px + 38, py + 5, "Next-day forecast")
            label(px + 38, py + 23, f"({method})")
        else:
            label(px + 38, py + 5, legend if i else "Recorded rentals")

    label(margin, top - 17, "Daily bike rentals", size, color=GRAY)
    for level in range(0, upper + 1, 2000):
        shade = "#909090" if level == 0 else "#dedede"
        svg.append(f'<path d="M{left} {y(level):.2f} H{right}" stroke="{shade}"/>')
        label(left - 8, y(level) + 5, f"{level:,}", size, "end", GRAY)

    # Keep all observations. Only the number of displayed date labels changes.
    for j, r in enumerate(rows):
        if j not in (0, index, len(rows)-1) and (small or j % 2 or abs(j-index) == 1):
            continue
        d = r["date"]
        label(x(j), bottom + 25, f"{MONTHS[d.month-1]} {d.day}", size, "middle")
    for field, color, pattern in series:
        points = " ".join(f"{x(j):.2f},{y(r[field]):.2f}" for j, r in enumerate(rows))
        svg.append(f'<polyline data-series="{field}" points="{points}" fill="none" '
                   f'stroke="{color}" stroke-width="{stroke}" stroke-linejoin="round"{pattern}/>')

    # Use the same coordinates as the lines. Round only the displayed numbers.
    for field, color, _ in series:
        cy = y(worst[field])
        svg.append(f'<circle cx="{x(index):.2f}" cy="{cy:.2f}" r="4.5" '
                   f'fill="{color}" stroke="white" stroke-width="1.2"/>')
        offset = 9 if field == model else -10
        anchor = "start" if field == model else "end"
        label(x(index) + offset, cy - 8, f"{worst[field]:,.0f}", size+1, anchor, color)

    if small:
        label(margin, 413, "Capital Bikeshare, 2012. UCI Bike Sharing,", 14, color=GRAY)
        label(margin, 432, "Fanaee-T (2013), CC BY 4.0.", 14, color=GRAY)
    else:
        label(margin, 412, "Source: Fanaee-T (2013), UCI Bike Sharing, CC BY 4.0. Capital Bikeshare, 2012.", 15, color=GRAY)
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"


def draw_chart(path, test, model, worst):
    index = test.index(worst)
    rows = test[max(0, index-7):index+8]
    path.write_text(plot(rows, model, worst, False), encoding="utf-8")
    path.with_name("forecast-mobile.svg").write_text(plot(rows, model, worst, True), encoding="utf-8")
