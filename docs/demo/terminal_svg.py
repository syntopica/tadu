"""A terminal session drawn as an animated SVG."""

from html import escape

COLUMNS = 100
SIZE, LEADING, MARGIN, BAR = 14, 21, 20, 36
WIDTH = 2 * MARGIN + round(COLUMNS * SIZE * 0.61)
COLOURS = {"note": "#8b949e", "command": "#f0f6fc", "output": "#7ee787"}
HOLD = 6.0


def terminal_svg(lines: list[tuple[str, str, float]], label: str) -> str:
    """Each line is its kind (a key of COLOURS), its text and the seconds to wait before it.

    The lines appear one by one, stay for HOLD seconds and start again. A reader who asks for
    less motion gets them all at once.
    """
    height = BAR + 2 * MARGIN + LEADING * len(lines)
    total = sum(wait for _, _, wait in lines) + HOLD
    rules, texts, clock = [], [], 0.0
    for number, (kind, text, wait) in enumerate(lines):
        if len(text) > COLUMNS:
            message = f"{len(text)} columns, more than {COLUMNS}: {text}"
            raise ValueError(message)
        clock += wait
        start = 100 * clock / total
        rules.append(
            f"@keyframes l{number}{{0%,{start:.2f}%{{opacity:0}}{start + 0.01:.2f}%,100%"
            f"{{opacity:1}}}}#l{number}{{animation:l{number} {total:.1f}s infinite}}"
        )
        y = BAR + MARGIN + LEADING * number + SIZE
        texts.append(
            f'<text id="l{number}" x="{MARGIN}" y="{y}" fill="{COLOURS[kind]}">{escape(text)}</text>'
        )
    dots = "".join(
        f'<circle cx="{MARGIN + 20 * i}" cy="{BAR // 2}" r="6" fill="{colour}"/>'
        for i, colour in enumerate(("#ff5f57", "#febc2e", "#28c840"))
    )
    font = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
    size = f'viewBox="0 0 {WIDTH} {height}"'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" {size} xml:space="preserve" role="img" aria-label="{escape(label)}">
<style>text{{font:{SIZE}px {font}}}
@media (prefers-reduced-motion:no-preference){{{"".join(rules)}}}</style>
<rect width="{WIDTH}" height="{height}" rx="10" fill="#0d1117"/>
{dots}
{"\n".join(texts)}
</svg>
"""
