"""Render the trailing three calendar months of daily GitHub contributions."""
import json
import math
import sys
from calendar import monthrange
from datetime import datetime, timedelta, timezone


def render(calendar, end):
    month = end.month - 3
    year = end.year
    if month < 1:
        month += 12
        year -= 1
    boundary = end.replace(year=year, month=month, day=min(end.day, monthrange(year, month)[1]))
    dates = [boundary + timedelta(days=i) for i in range(1, (end - boundary).days + 1)]
    counts_by_date = {item["date"]: item["contributionCount"] for item in calendar}
    counts = [counts_by_date[day.isoformat()] for day in dates]
    if any(type(count) is not int or count < 0 for count in counts):
        raise ValueError("GitHub returned an invalid daily contribution count")

    # Choose integer grid intervals of 1, 2, or 5 times a power of ten.
    target = max(1, math.ceil(max(counts) / 4))
    scale = 10 ** (len(str(target)) - 1)
    step = next(n * scale for n in (1, 2, 5, 10) if n * scale >= target)
    top = 4 * step
    left, right, upper, baseline = 46, 746, 72, 204
    xs = [left + i * (right - left) / (len(dates) - 1) for i in range(len(dates))]

    def y(value):
        return baseline - value * (baseline - upper) / top

    points = " ".join(f"{x:.1f},{y(count):.1f}" for x, count in zip(xs, counts))
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="780" height="248" viewBox="0 0 780 248" role="img" aria-labelledby="title description">',
        '  <title id="title">Contribution Graph</title>',
        f'  <desc id="description">{sum(counts)} GitHub contributions from {dates[0]} through {end}. Each dot represents one day.</desc>',
        '  <rect width="780" height="248" rx="8" fill="#282a36"/>',
        '  <g font-family="Segoe UI, Arial, sans-serif" fill="#f8f8f2">',
        '    <text x="390" y="32" text-anchor="middle" font-size="22" font-weight="600">Contribution Graph</text>',
        '    <text x="46" y="56" font-size="13" fill="#c8cbd5">Daily contributions &#183; Last 3 months</text>',
    ]
    for tick in range(0, top + 1, step):
        line_y = y(tick)
        parts.append(f'    <line x1="{left}" y1="{line_y:.1f}" x2="{right}" y2="{line_y:.1f}" stroke="#545663" stroke-dasharray="3 4"/>')
        parts.append(f'    <text x="36" y="{line_y + 4:.1f}" text-anchor="end" font-size="13" fill="#c8cbd5">{tick}</text>')
    parts.extend([
        f'    <polygon points="{left},{baseline} {points} {right},{baseline}" fill="#bd93f9" fill-opacity=".13"/>',
        f'    <polyline points="{points}" fill="none" stroke="#bd93f9" stroke-width="2.2" stroke-linejoin="round"/>',
    ])
    for day, x, count in zip(dates, xs, counts):
        parts.append(f'    <circle cx="{x:.1f}" cy="{y(count):.1f}" r="2.3" fill="#ff79c6" data-date="{day}" data-count="{count}"><title>{day}: {count}</title></circle>')
    # Label month boundaries only when there is room beside both endpoint labels.
    last = len(dates) - 1
    month_starts = [i for i, day in enumerate(dates) if day.day == 1 and 9 <= i <= last - 9]
    for index in [0, *month_starts, last]:
        label = dates[index].strftime("%b %d")
        parts.append(f'    <text x="{xs[index]:.1f}" y="231" text-anchor="middle" font-size="14" fill="#e0dfeb">{label}</text>')
    return "\n".join([*parts, '  </g>', '</svg>'])


if __name__ == "__main__":
    print(render(json.load(sys.stdin), datetime.now(timezone.utc).date()))
