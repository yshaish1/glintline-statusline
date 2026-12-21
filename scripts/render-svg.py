#!/usr/bin/env python3
"""Draw the README images in assets/ from the real status line output.

The script runs in a throwaway git repo, so the pictures always match the code
and never show this machine's folders."""
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
import statusline as s  # noqa: E402

BG, FG, DIM, GHOST, PURPLE, YELLOW, BLUE, ORANGE = (
    "#1b1c23", "#e4e4e7", "#8b8d98", "#5c5e6b", "#a78bfa", "#e5c07b", "#6aa9f4", "#e8875a")
FONT = "'SF Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SIZE, LINE, CHAR = 14, 24, 8.43
NOW = 1_800_000_000
MEMORY = dict(used=13.4, total=16, pressure=1, swap=0)


def spans(ansi):
    out, color, bold = [], FG, False
    for part in re.split(r"(\033\[[0-9;]*m)", ansi):
        if not part.startswith("\033"):
            out += [(part, color, bold)] if part else []
            continue
        rgb = re.search(r"38;2;(\d+);(\d+);(\d+)", part)
        color = "#%02x%02x%02x" % tuple(map(int, rgb.groups())) if rgb else FG
        bold = part.startswith("\033[1;")
    return out


def text(line, x, y):
    """Place every run (and every bar cell) at its exact column, whatever font the viewer has."""
    out, col = "", 0
    for run, color, bold in line:
        at = x + col * CHAR
        if set(run) == {"━"}:
            out += f'<rect x="{at:.2f}" y="{y - 6}" width="{len(run) * CHAR + .3:.2f}" height="2.4" fill="{color}"/>'
        elif run.strip():
            weight = ' font-weight="700"' if bold else ""
            out += (f'<text x="{at:.2f}" y="{y}" fill="{color}"{weight} textLength="{len(run) * CHAR:.2f}" '
                    f'xml:space="preserve">{html.escape(run)}</text>')
        col += len(run)
    return out


def lines(data, frame=0):
    s.NOW = NOW + frame
    return [spans(f"{s.paint(s.SEP, s.GHOST)}".join(part(data))) for part in (s.project_line, s.session_line)]


def window(body, w, h, title):
    dots = "".join(f'<circle cx="{22 + i * 20}" cy="20" r="6" fill="{c}"/>' for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}" font-size="{SIZE}" role="img">
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{BG}" stroke="#33343d"/>
{dots}<text x="{w / 2}" y="25" fill="{DIM}" font-size="12" text-anchor="middle">{title}</text>
{body}
</svg>
'''


def animated(data, x, y, frames=6):
    """One group per second of the real animation, shown in turn. Without animation, the first stays visible."""
    out = ""
    for f in range(frames):
        body = "".join(text(line, x, y + i * LINE) for i, line in enumerate(lines(data, f)))
        values = ";".join("1" if i == f else "0" for i in range(frames))
        out += (f'<g opacity="{int(f == 0)}">{body}<animate attributeName="opacity" calcMode="discrete" '
                f'values="{values}" dur="{frames}s" repeatCount="indefinite"/></g>\n')
    return out


def session(cwd, ctx, five=23, seven=41, cost=1.23):
    return {"cwd": str(cwd), "model": {"display_name": "Opus 5.5"}, "effort": {"level": "high"},
            "context_window": {"used_percentage": ctx}, "cost": {"total_cost_usd": cost},
            "rate_limits": {"five_hour": {"used_percentage": five, "resets_at": NOW + 7530},
                            "seven_day": {"used_percentage": seven, "resets_at": NOW + 273700}}}


def main():
    (ROOT / "assets").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp).resolve()
        os.environ["HOME"] = str(home)
        s.cached = lambda name, read: dict(MEMORY) if name == "memory" else read()
        app = home / "code/webapp"
        sh = lambda cmd: subprocess.run(cmd, cwd=app, shell=True, check=True, capture_output=True)  # noqa: E731
        app.mkdir(parents=True)
        git = "git -c user.name=demo -c user.email=demo@example.com -c commit.gpgsign=false"
        sh(f"git init -qb main && touch a b && git add . && {git} commit -qm one && git init -q --bare ../r.git "
           f"&& git remote add origin ../r.git && git push -qu origin main && {git} commit -q --allow-empty -m two "
           "&& echo x > a && echo x > b && touch c")

        w, x = 940, 28
        rule = f'<rect x="{x}" y="%d" width="{w - 2 * x}" height="1" fill="{GHOST}"/>'
        body = rule % 54 + text([(">", PURPLE, True)], x, 80) + (
            f'<rect x="{x + 2 * CHAR:.1f}" y="66" width="{CHAR}" height="18" rx="1.5" fill="{PURPLE}">'
            '<animate attributeName="opacity" values="1;0" calcMode="discrete" dur="1.1s" repeatCount="indefinite"/></rect>')
        body += rule % 98 + animated(session(app, 42), x, 124)
        (ROOT / "assets/hero.svg").write_text(window(body, w, 172, "Claude Code"), encoding="utf-8")

        body = ""
        for i, (ctx, five, pressure, note) in enumerate((
                (12, 8, 1, "plenty of room"), (57, 34, 1, "half full"),
                (74, 63, 2, "getting full, memory warning"), (93, 88, 4, "time to /compact"))):
            MEMORY["pressure"] = pressure
            y = 72 + i * 78
            body += f'<text x="{x}" y="{y - 8}" fill="{GHOST}" font-size="12"># {note}</text>'
            body += animated(session(app, ctx, five, 41, 1.23 + i * 2), x, y + 14)
        (ROOT / "assets/levels.svg").write_text(window(body, w, 372, "as the context fills up"), encoding="utf-8")
    print("wrote assets/hero.svg, assets/levels.svg")


if __name__ == "__main__":
    main()
