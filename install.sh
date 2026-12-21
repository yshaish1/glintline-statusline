#!/bin/sh
# glintline-statusline installer - https://github.com/yshaish1/glintline-statusline
#   curl -fsSL https://raw.githubusercontent.com/yshaish1/glintline-statusline/main/install.sh | sh
#   ... | sh -s -- --no-theme     keep your current Claude Code theme
#   ... | sh -s -- --uninstall    put your old status line and theme back
set -eu

main() {
  raw=${GLINTLINE_RAW:-https://raw.githubusercontent.com/yshaish1/glintline-statusline/main}
  config=${CLAUDE_CONFIG_DIR:-$HOME/.claude}
  dir=$config/glintline-statusline
  action=install theme=1

  for arg; do
    case $arg in
      --no-theme) theme=0 ;;
      --uninstall) action=uninstall ;;
      -h|--help) printf 'Usage: install.sh [--no-theme] [--uninstall]\n'; exit ;;
      *) warn "Unknown option: $arg"; exit 1 ;;
    esac
  done

  python3 -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2>/dev/null ||
    { warn "glintline-statusline needs Python 3.8 or newer (python3)."; exit 1; }

  if [ $action = uninstall ]; then
    settings
    rm -f "$dir/statusline.py" "$dir/previous.json" "$config/themes/glintline.json"
    [ ! -f "$config/themes/glintline.json.bak" ] || mv "$config/themes/glintline.json.bak" "$config/themes/glintline.json"
    rmdir "$dir" 2>/dev/null || true
    rm -rf "${XDG_CACHE_HOME:-$HOME/.cache}/glintline-statusline"
    say "Uninstalled glintline-statusline."
    exit
  fi

  # Get everything first, so a failed download changes nothing.
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  fetch statusline.py
  fetch themes/glintline.json

  mkdir -p "$dir" "$config/themes"
  target=$config/themes/glintline.json
  if [ -f "$target" ] && [ ! -f "$dir/statusline.py" ]; then cp "$target" "$target.bak"; fi
  cp "$tmp/glintline.json" "$target"
  cp "$tmp/statusline.py" "$dir/statusline.py.new"
  chmod +x "$dir/statusline.py.new"
  mv "$dir/statusline.py.new" "$dir/statusline.py"
  settings
  say "Installed. Open Claude Code sessions show it within a few seconds."
  [ $theme = 0 ] || say "If the theme colors don't change, type /theme and pick Glintline."
}

say()  { printf '\033[38;2;167;139;250m●\033[0m %s\n' "$*"; }
warn() { printf '\033[38;2;232;135;90m●\033[0m %s\n' "$*" >&2; }

# Use the local file when run from a clone, download it otherwise.
fetch() {
  here=$(dirname "$0")
  if [ -f "$here/install.sh" ] && [ -f "$here/$1" ]; then cp "$here/$1" "$tmp/"
  else curl -fsSL "$raw/$1" -o "$tmp/$(basename "$1")"; fi
}

# Change only our two keys in settings.json, and remember what was there before.
settings() {
  ACTION=$action THEME=$theme CONFIG=$config python3 - <<'PY'
import json, os, shlex, shutil, sys, time

os.umask(0o077)  # settings can hold keys: new files are for this user only

config = os.path.abspath(os.environ["CONFIG"])
script = os.path.join(config, "glintline-statusline", "statusline.py")
saved = os.path.join(config, "glintline-statusline", "previous.json")
path = os.path.realpath(os.path.join(config, "settings.json"))  # keep dotfile symlinks
THEME = "custom:glintline"


def load(file):
    try:
        with open(file, encoding="utf-8") as f:
            return json.loads(f.read() or "{}")
    except FileNotFoundError:
        return {}


try:
    data = load(path)
    if not isinstance(data, dict):
        raise ValueError("not a JSON object")
except ValueError as error:
    sys.exit(f"{path} is not valid JSON ({error}). Fix it and run this again; it was not changed.")

before = json.dumps(data)
line = data.get("statusLine")
ours = isinstance(line, dict) and "glintline-statusline/statusline.py" in str(line.get("command"))

if os.environ["ACTION"] == "install":
    old = load(saved)
    if not ours:
        old["statusLine"] = line
        home = os.path.expanduser("~") + os.sep
        command = shlex.quote(script)
        if command == script and script.startswith(home):
            command = "~/" + script[len(home):]
        data["statusLine"] = {"type": "command", "command": command, "refreshInterval": 1}
    if os.environ["THEME"] == "1" and data.get("theme") != THEME:
        old["theme"] = data.get("theme")
        data["theme"] = THEME
    with open(saved, "w", encoding="utf-8") as f:
        json.dump(old, f, indent=2, ensure_ascii=False)
else:
    old = load(saved)
    for key, mine in (("statusLine", ours), ("theme", data.get("theme") == THEME)):
        if mine:
            data.pop(key)
            if old.get(key) is not None:
                data[key] = old[key]

if json.dumps(data) != before:
    if os.path.exists(path):
        backup = f"{path}.glintline-backup-{time.strftime('%Y%m%d-%H%M%S')}"
        shutil.copy2(path, backup)
        print(f"  Backed up your settings to {backup}")
    temp = f"{path}.glintline-tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    if os.path.exists(path):
        shutil.copymode(path, temp)
    os.replace(temp, path)
PY
}

main "$@"  # last line, so a half-finished download runs nothing
