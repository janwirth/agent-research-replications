"""Plain text tables."""


def cut(text, width):
    return text if len(text) <= width else text[: width - 1] + "…"


def render(headers, rows, right=()):
    rows = [[str(cell) for cell in row] for row in rows]
    widths = [max(len(line[i]) for line in [headers, *rows]) for i in range(len(headers))]
    lines = []
    for line in [headers, ["-" * width for width in widths], *rows]:
        cells = [cell.rjust(w) if headers[i] in right else cell.ljust(w) for i, (cell, w) in enumerate(zip(line, widths))]
        lines.append("  ".join(cells).rstrip())
    return "\n".join(lines)
