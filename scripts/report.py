"""Define render(rows) returning Markdown string with final newline. Each row is a dict of strings id, question, expected, observed, verdict. Escape pipes."""


def render(rows):
    columns = ("id", "question", "expected", "observed", "verdict")
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join(["---"] * len(columns)) + " |",
    ]
    for row in rows:
        cells = []
        for column in columns:
            value = row[column].replace("\\", "\\\\").replace("|", "\\|")
            cells.append(value.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>"))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"
