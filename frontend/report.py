from html import escape


def render(scores, rows, path="report.html"):
    def table(head, body):
        h = "".join(f"<th>{c}</th>" for c in head)
        b = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in r) + "</tr>" for r in body)
        return f"<table><tr>{h}</tr>{b}</table>"

    cells = [(m, t, a, n, x, "-" if r is None else f"{r:.2f}") for m, t, a, n, x, r in rows]
    html = ("<!doctype html><meta charset='utf-8'><title>RehearseGym</title>"
            "<style>body{font-family:sans-serif;margin:2rem}td,th{border:1px solid #ccc;padding:4px 8px}"
            "table{border-collapse:collapse;margin-bottom:2rem}</style>"
            "<h1>RehearseGym</h1><p><b>MOCK DATA. Not a PAN 2 result.</b></p>"
            "<h2>Share of tasks where the agent found the best action</h2>"
            + table(("reward mode", "score"), [(m, f"{s:.1%}") for m, s in scores.items()])
            + "<h2>Rollouts</h2>"
            + table(("mode", "task", "action", "episodes", "abstained", "mean reward"), cells))
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
