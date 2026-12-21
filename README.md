> **This project moved to [Plumrow](https://github.com/yshaish1/plumrow)**, a Claude Code plugin with this status line, compact task lines and a theme. This repo is archived and gets no more updates. The install command below still works, for older Claude Code versions.
>
> To switch, uninstall this one, then in Claude Code: `/plugin install plumrow --marketplace yshaish1/plumrow`
>
> ```sh
> curl -fsSL https://raw.githubusercontent.com/yshaish1/glintline-statusline/main/install.sh | sh -s -- --uninstall
> ```

<div align="center">

# ● glintline-statusline

**A calm two-line status line for Claude Code, with a glint of color.**

Your folder, git, model, context, usage limits, computer memory and cost. Always visible, never loud.

[![CI](https://github.com/yshaish1/glintline-statusline/actions/workflows/ci.yml/badge.svg)](https://github.com/yshaish1/glintline-statusline/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/yshaish1/glintline-statusline?color=a78bfa&label=release)](https://github.com/yshaish1/glintline-statusline/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-6fcf73)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-e5c07b?logo=python&logoColor=white)](https://www.python.org)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-e8875a)](statusline.py)
[![Platforms](https://img.shields.io/badge/macOS%20%C2%B7%20Linux%20%C2%B7%20WSL-supported-5fc4c9)](#install)
[![For Claude Code](https://img.shields.io/badge/for-Claude%20Code-6aa9f4)](https://code.claude.com/docs/en/statusline)
[![Stars](https://img.shields.io/github/stars/yshaish1/glintline-statusline?style=flat&color=e5c07b)](https://github.com/yshaish1/glintline-statusline/stargazers)

<br>

<img src="assets/hero.svg" alt="Claude Code status line: green dot, gold folder, green git branch with change counts, purple model name, a thin gradient context bar at 42%, usage limits, memory and cost" width="860">

</div>

<br>

```sh
curl -fsSL https://raw.githubusercontent.com/yshaish1/glintline-statusline/main/install.sh | sh
```

## Contents

- [Why glintline-statusline](#why-glintline-statusline)
- [Install](#install)
- [What it shows](#what-it-shows)
- [The matching theme](#the-matching-theme)
- [Settings](#settings)
- [Uninstall](#uninstall)
- [FAQ](#faq)
- [Contributing](#contributing)

## Why glintline-statusline

- **See trouble early.** The dot, the context bar and the limits go from green to gold to red, so one glance is enough.
- **Know when your limits reset.** 5-hour and 7-day usage, each with a countdown.
- **Know why your computer is slow.** Memory use and swap, colored by how much pressure the system is under.
- **Git without asking.** Branch, changed and untracked files, commits ahead and behind.
- **One palette everywhere.** It comes with a Claude Code theme, so plan mode, auto mode and prompts match too.
- **No Nerd Font, no Node, no dependencies.** One short Python file you can read in a few minutes.
- **Private.** It makes no network requests. It reads what Claude Code hands it, the session's transcript (to find background tasks), `git status`, and your system's memory counters.

<div align="center">
<img src="assets/levels.svg" alt="The status line at 12, 57, 74 and 93 percent context, shifting from green to gold to red" width="860">
</div>

## Install

You need [Claude Code](https://code.claude.com) and Python 3.8 or newer, on macOS, Linux or WSL.

```sh
curl -fsSL https://raw.githubusercontent.com/yshaish1/glintline-statusline/main/install.sh | sh
```

The installer:

1. Puts the script in `~/.claude/glintline-statusline/` and the theme in `~/.claude/themes/`.
2. Backs up `~/.claude/settings.json`, then sets `statusLine` and `theme` in it. Nothing else changes.
3. Remembers your old status line and theme, so `--uninstall` can put them back.

To **update**, run the same line again. Your options are kept.

Prefer to read it first? It's [one short file](install.sh).

<details>
<summary><b>Status line only, keep my theme</b></summary>

```sh
curl -fsSL https://raw.githubusercontent.com/yshaish1/glintline-statusline/main/install.sh | sh -s -- --no-theme
```

The theme is still added to the `/theme` list, in case you want it later.
</details>

<details>
<summary><b>From a clone</b></summary>

```sh
git clone --depth 1 https://github.com/yshaish1/glintline-statusline
./glintline-statusline/install.sh
```
</details>

<details>
<summary><b>By hand</b></summary>

Save [`statusline.py`](statusline.py) anywhere, make it executable, and add this to `~/.claude/settings.json`:

```json
{
  "statusLine": {
    "type": "command",
    "command": "~/path/to/statusline.py",
    "refreshInterval": 1
  }
}
```
</details>

## What it shows

```
● ~/code/webapp on main ±2 ?1 ↑1 ↓3
Opus 5.5 high · ctx ━━━━━━━━━━━━ 42% · 5h 23% (2h05m) · 7d 61% (3d4h) · mem 13/16G (2G swap) · $1.23
◌ Run the test suite 1m · Check the docs 40s
```

| Part | Color | Means |
| --- | --- | --- |
| `●` | green / gold / red | the fullest of your context, 5-hour and 7-day limits |
| `~/code/webapp` | bold gold | the current folder |
| `on main` | bold green | git branch, or the commit when HEAD is detached |
| `±2` `?1` | orange, grey | changed files, untracked files |
| `↑1 ↓3` | blue | commits ahead of / behind the upstream branch |
| `Opus 5.5 high` | bold purple, grey | model and effort level |
| `ctx ━━━━ 42%` | gradient | how full the context window is |
| `5h 23% (2h05m)` | green / gold / red | 5-hour limit used, and time until it resets |
| `7d 61% (3d4h)` | green / gold / red | 7-day limit used, and time until it resets |
| `mem 13/16G` | green / gold / red | memory in use, colored by memory pressure |
| `(2G swap)` | grey | swap in use, from 1 GB |
| `$1.23` | grey | Claude Code's cost estimate for this session |
| `◌ Run the test suite 1m` | blue, grey | background commands and agents: title and running time, only while they run |

Percentages turn gold at 50% and red at 80%. Anything Claude Code doesn't report is left out: limits, for example, only exist on Claude subscriptions, and only after the first reply. In a narrow terminal, the second line wraps between parts.

## The matching theme

The installer also selects **Glintline**, a [Claude Code theme](https://code.claude.com/docs/en/terminal-config#create-a-custom-theme) in the same palette:

| | Hex | Used for |
| --- | --- | --- |
| Purple | `#a78bfa` | accept edits mode, permission prompts, spinner |
| Blue | `#6aa9f4` | plan mode |
| Yellow | `#e5c07b` | auto mode, warnings |
| Orange | `#e8875a` | `!` shell commands, fast mode |
| Green | `#6fcf73` | success |
| Red | `#e5604f` | errors |
| Dim | `#8b8d98` | hints |
| Ghost | `#5c5e6b` | borders, dividers |

Change any color in `~/.claude/themes/glintline.json`. Claude Code picks up the edit right away. An update replaces that file, so copy it under a new name to keep your own version.

**Want your shell to match?** [glintline](https://github.com/yshaish1/glintline) is the zsh prompt this palette comes from, with color schemes for Terminal.app, iTerm2, Ghostty, kitty, WezTerm, Alacritty, Windows Terminal and VS Code.

## Settings

Options go on the `command` in `~/.claude/settings.json`:

```json
"command": "~/.claude/glintline-statusline/statusline.py --hide mem,cost"
```

| `--hide` | Removes |
| --- | --- |
| `limits` | the 5-hour and 7-day limits |
| `mem` | memory and swap |
| `cost` | the session cost |
| `glint` | the light moving along the context bar |
| `tasks` | the background tasks line |

`refreshInterval` is how often it redraws while idle, in seconds. `1` keeps the glint moving. If you hide the glint, `5` or more is plenty.

## Uninstall

```sh
curl -fsSL https://raw.githubusercontent.com/yshaish1/glintline-statusline/main/install.sh | sh -s -- --uninstall
```

This puts back the status line and theme you had before, and keeps any other settings you changed since. Settings backups (`~/.claude/settings.json.glintline-backup-*`) stay until you delete them.

## FAQ

<details>
<summary><b>Nothing shows up.</b></summary>

It should appear in open sessions within a few seconds. If it doesn't, restart Claude Code. A terminal app that starts Claude Code with its own `--settings` status line can also override it. The status line also stays blank until you accept the trust prompt for the folder, and when `disableAllHooks` is `true` in your settings. To test the script itself:

```sh
echo '{}' | ~/.claude/glintline-statusline/statusline.py
```
</details>

<details>
<summary><b>The theme colors didn't change.</b></summary>

Type `/theme` and pick **Glintline**. If it isn't listed, restart Claude Code once.
</details>

<details>
<summary><b>Does it slow anything down or use tokens?</b></summary>

It uses no tokens: it runs on your computer, outside the conversation. Each redraw is one short Python run, and git and memory are read at most every 5 seconds. On a busy or older machine, hide the glint and raise `refreshInterval`.
</details>

<details>
<summary><b>Where do the background task titles come from?</b></summary>

They're the short descriptions Claude writes when it starts a command or an agent. If there is none, you see the command itself. Up to 3 tasks are shown, then `+2 more`.

Claude Code doesn't send tasks to the status line, so they're read from the session's transcript. A task you stop yourself in `/tasks` leaves no mark there, so its title can stay until you resume or start a session. Monitors and workflows aren't shown.
</details>

<details>
<summary><b>What does the memory color mean?</b></summary>

On macOS it's the system's own memory pressure level: normal, warning or critical. A Mac with nearly full memory can still be fine, so the color tells you more than the number. On Linux it's gold when less than 15% of memory is available, and red below 5%.
</details>

<details>
<summary><b>The colors look wrong.</b></summary>

It needs a terminal with 24-bit color, such as iTerm2, Ghostty, kitty, WezTerm, Alacritty, Windows Terminal, VS Code, or Terminal.app on macOS 26 and later. It's designed for dark backgrounds.
</details>

<details>
<summary><b>Does it work on Windows?</b></summary>

In WSL, yes. Native Windows isn't supported yet.
</details>

## Contributing

Issues and pull requests are welcome.

- The status line is [`statusline.py`](statusline.py), and the installer is [`install.sh`](install.sh).
- Run the tests with `python3 -m unittest discover tests`.
- Redraw the README images from the real output with `python3 scripts/render-svg.py`.
- CI runs everything on macOS and Linux, including install, update and uninstall.

## Credits

glintline-statusline is an independent project, not affiliated with or endorsed by Anthropic. Claude and Claude Code are trademarks of Anthropic.

<div align="center">
<br>
<sub>MIT © 2026 Yossi Shaish · If it makes your terminal nicer, a ⭐ helps others find it.</sub>
</div>
