#!/usr/bin/env bash
# Tandem — PC installer (Ubuntu / Fedora / Arch).
#
#   curl -fsSL https://raw.githubusercontent.com/saharshbaiju/tandem/main/install.sh | bash
#   # or, from a checkout:  ./install.sh
#
# Installs the Linux side into ~/.local/share/tandem, puts a `tandem` command in
# ~/.local/bin (so `tandem` works in any terminal), adds an app-menu entry, and installs the system packages your
# desktop needs (asks for sudo once). Re-run any time to update.
# Uninstall: ./install.sh --uninstall
set -euo pipefail

REPO="saharshbaiju/tandem"
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/tandem"
BIN="$HOME/.local/bin"
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"

say()  { printf '\033[1;35m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$*" >&2; }

if [[ "${1:-}" == "--uninstall" ]]; then
  rm -rf "$DEST" "$BIN/tandem" "$APPS/tandem.desktop"
  say "Removed Tandem (settings kept in ~/.config/tandem)."
  if [[ -e /etc/udev/rules.d/70-tandem-uinput.rules ]]; then
    say "Touch-input access rule left in place; remove it with:"
    say "  sudo rm /etc/udev/rules.d/70-tandem-uinput.rules /etc/modules-load.d/tandem-uinput.conf"
  fi
  exit 0
fi

# One transaction at a time. The journal and both trees live on the same
# filesystem, so their renames cannot cross a mount point.
mkdir -p "$DEST" "$BIN" "$APPS"
exec 9>"$DEST/.install-lock"
flock -n 9 || { warn "Another Tandem installer is running"; exit 1; }
tx="$DEST/.install-transaction"

sync_dirs() {
  python3 - "$@" <<'PYSYNC'
import os, sys
for path in sys.argv[1:]:
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(fd)
    finally: os.close(fd)
PYSYNC
}

# os.rename fails on EXDEV; unlike mv, it never falls back to copy-and-delete.
rename_tree() {
  python3 - "$1" "$2" <<'PYRENAME'
import os, sys
os.rename(sys.argv[1], sys.argv[2])
PYRENAME
}

# Structural and syntax validation is deliberately conservative: it does not
# prove that compositor dependencies work, but never execute an untrusted tree.
validate_tree() {
  python3 - "$1" <<'PYTREE'
import pathlib, sys
root = pathlib.Path(sys.argv[1])
required = ('tandem', 'start-tandem.sh', 'python.sh', 'tandemd.py',
            'core.py', 'secure_link.py', 'phone_input.py', 'uinput_touch.py',
            'tui.py', 'qr.py', 'about.py', 'backends/__init__.py',
            'backends/gnome.py', 'backends/hyprland.py', 'backends/xdph.py')
if not all((root / name).is_file() for name in required):
    raise SystemExit('Installation is missing required files: ' + str(root))
for path in root.rglob('*.py'):
    compile(path.read_bytes(), str(path), 'exec')
PYTREE
}

write_journal() {
  python3 - "$tx" "$1" "$install_digest" <<'PYJOURNAL'
import json, os, sys
tx, stage, digest = sys.argv[1:]
data = {'schema': 1, 'stage': stage, 'installation_version': 'sha256:' + digest,
        'active': 'linux', 'staged': 'new', 'backup': 'old',
        'validated': stage != 'staging',
        'activated': stage in ('activated', 'committed'),
        'cleanup': 'pending'}
path = os.path.join(tx, '.journal.tmp')
fd = os.open(path, os.O_CREAT | os.O_TRUNC | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
with os.fdopen(fd, 'w') as f:
    json.dump(data, f, sort_keys=True); f.flush(); os.fsync(f.fileno())
os.replace(path, os.path.join(tx, 'journal.json'))
fd = os.open(tx, os.O_RDONLY | os.O_DIRECTORY)
try: os.fsync(fd)
finally: os.close(fd)
PYJOURNAL
}

validate_journal() {
  python3 - "$tx/journal.json" <<'PYCHECK'
import json, os, sys
path = sys.argv[1]
if os.path.islink(path) or os.path.getsize(path) > 8192:
    raise SystemExit('Invalid installer journal')
with open(path) as f: data = json.load(f)
if (not isinstance(data, dict) or data.get('schema') != 1 or
        data.get('stage') not in ('staging', 'validated', 'backed_up', 'activated', 'committed') or
        data.get('active') != 'linux' or data.get('staged') != 'new' or data.get('backup') != 'old' or
        not isinstance(data.get('installation_version'), str) or
        not all(isinstance(data.get(k), bool) for k in ('validated', 'activated')) or
        data.get('cleanup') != 'pending'):
    raise SystemExit('Invalid installer journal')
PYCHECK
}

recover_transaction() {
  [[ -e "$tx" || -L "$tx" ]] || return 0
  [[ -d "$tx" && ! -L "$tx" ]] || { warn "Invalid transaction directory: $tx"; return 1; }
  if [[ -e "$tx/journal.json" || -L "$tx/journal.json" ]]; then
    validate_journal || { warn "Invalid journal; preserve $tx for manual inspection"; return 1; }
  fi
  if [[ -e "$tx/committed" || -L "$tx/committed" ]]; then
    [[ -d "$tx/committed" && ! -L "$tx/committed" ]] || { warn "Invalid transaction marker; inspect $tx"; return 1; }
    # Never discard the last known-good copy without checking the active tree.
    validate_tree "$DEST/linux" || { warn "Active installation invalid; preserve $tx for manual recovery"; return 1; }
    # Keep the commit marker until the backup is fully removed. A crash
    # during cleanup must never restore a partially deleted backup.
    rm -rf "$tx/old" "$tx/new"
    sync_dirs "$tx"
    rmdir "$tx/committed"
  elif [[ -e "$tx/old" || -L "$tx/old" ]]; then
    validate_tree "$tx/old" || { warn "Backup invalid; preserve $tx and active installation"; return 1; }
    warn "Recovering the previous Tandem installation."
    if [[ -e "$DEST/linux" || -L "$DEST/linux" ]]; then
      [[ ! -e "$tx/failed" && ! -L "$tx/failed" ]] || { warn "Unexpected recovery tree; inspect $tx"; return 1; }
      rename_tree "$DEST/linux" "$tx/failed"
      sync_dirs "$DEST" "$tx"
    fi
    rename_tree "$tx/old" "$DEST/linux"
    sync_dirs "$DEST" "$tx"
  elif [[ ! -e "$DEST/linux" && ! -L "$DEST/linux" && -d "$tx/new" ]]; then
    # A first install can be interrupted after validation but before the
    # rename. Preserve an incomplete stage rather than guessing it is safe.
    validate_tree "$tx/new" || { warn "No valid active tree; preserve $tx for inspection"; return 1; }
    rename_tree "$tx/new" "$DEST/linux"
    sync_dirs "$DEST" "$tx"
  fi
  if [[ -e "$tx/failed" || -L "$tx/failed" ]]; then
    validate_tree "$DEST/linux" || { warn "No valid active tree; preserve recovery copy in $tx"; return 1; }
  fi
  rm -rf "$tx/new" "$tx/failed"
  rm -f "$tx/journal.json" "$tx/.journal.tmp"
  rmdir "$tx" || { warn "Unexpected transaction contents; inspect $tx"; return 1; }
  sync_dirs "$DEST"
}

recover_transaction
SRC=""; tmp=""; transaction_started=0
cleanup() {
  local status=$?
  trap - EXIT
  if (( transaction_started )); then
    recover_transaction || warn "Automatic recovery failed; inspect $tx before retrying."
  fi
  [[ -z "$tmp" ]] || rm -rf "$tmp"
  exit "$status"
}
trap cleanup EXIT
# ---- 1. get the files: a local checkout, else the latest release, else main
here="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [[ -n "$here" && -f "$here/linux/tandemd.py" ]]; then
  SRC="$here/linux"
  say "Installing from this checkout ($here)"
else
  tmp="$(mktemp -d)"
  url="https://github.com/$REPO/releases/latest/download/tandem-linux.tar.gz"
  # Only a genuine HTTP 404 permits the documented main-branch fallback.
  if ! code="$(curl -sSL -w '%{http_code}' "$url" -o "$tmp/tandem.tar.gz")"; then
    warn "Release download failed (network error); existing installation unchanged."
    exit 1
  fi
  if [[ "$code" == 404 ]]; then
    url="https://github.com/$REPO/archive/refs/heads/main.tar.gz"
    say "Release asset not found; using the main branch"
    curl -fsSL "$url" -o "$tmp/tandem.tar.gz"
  elif [[ "$code" != 200 ]]; then
    warn "Release download failed (HTTP $code); existing installation unchanged."
    exit 1
  fi
  # Reject traversal, links, special files and archive bombs before extraction.
  python3 - "$tmp/tandem.tar.gz" <<'PYARCHIVE'
import pathlib, sys, tarfile
with tarfile.open(sys.argv[1], 'r:gz') as archive:
    members = archive.getmembers()
    if len(members) > 10000 or sum(m.size for m in members) > 256 * 1024 * 1024:
        raise SystemExit('Archive exceeds safety limits')
    for member in members:
        path = pathlib.PurePosixPath(member.name)
        if path.is_absolute() or '..' in path.parts or not (member.isfile() or member.isdir()):
            raise SystemExit('Unsafe archive entry: ' + member.name)
PYARCHIVE
  tar -xzf "$tmp/tandem.tar.gz" -C "$tmp"
  mapfile -t candidates < <(find "$tmp" -type f -name tandemd.py -path '*/linux/*')
  if (( ${#candidates[@]} != 1 )); then warn "Archive must contain exactly one linux/tandemd.py"; exit 1; fi
  SRC="$(dirname "${candidates[0]}")"
  say "Downloaded $(basename "$url")"
fi

# ---- 2. stage and validate before replacing the working installation
install_digest="$(python3 - "$SRC/tandemd.py" <<'PYDIGEST'
import hashlib, sys
with open(sys.argv[1], 'rb') as f: print(hashlib.sha256(f.read()).hexdigest())
PYDIGEST
)"
mkdir -m 700 "$tx"
transaction_started=1
sync_dirs "$DEST"
write_journal staging
stage="$tx/new"
mkdir "$stage"
cp -r "$SRC/." "$stage/"
find "$stage" -name __pycache__ -prune -exec rm -rf {} +
validate_tree "$stage"
chmod +x "$stage/tandem" "$stage/start-tandem.sh"
# Flush staged data and directory entries before exposing the new tree.
python3 - "$stage" <<'PYFSYNC'
import os, sys
for root, dirs, files in os.walk(sys.argv[1], topdown=False):
    for name in files:
        path = os.path.join(root, name)
        if os.path.islink(path):
            continue
        fd = os.open(path, os.O_RDONLY)
        try: os.fsync(fd)
        finally: os.close(fd)
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(fd)
    finally: os.close(fd)
PYFSYNC
sync_dirs "$tx"
write_journal validated
if [[ -e "$DEST/linux" || -L "$DEST/linux" ]]; then
  rename_tree "$DEST/linux" "$tx/old"
  sync_dirs "$DEST" "$tx"
fi
write_journal backed_up
rename_tree "$stage" "$DEST/linux"
sync_dirs "$DEST" "$tx"
write_journal activated
# The license travels with the program (GPL-3.0; NOTICE has the extra terms).
for f in LICENSE NOTICE; do
  if [[ -f "$SRC/../$f" ]]; then cp "$SRC/../$f" "$DEST/$f"; fi
done
chmod +x "$DEST/linux/tandem" "$DEST/linux/start-tandem.sh"
ln -sf "$DEST/linux/tandem" "$BIN/tandem"

# Before the rename to Tandem this was installed as `amvd`; remove that copy.
old="${XDG_DATA_HOME:-$HOME/.local/share}/amvd"
if [[ -d "$old" || -L "$BIN/amvd" ]]; then
  rm -rf "$old" "$BIN/amvd" "$APPS/amvd.desktop" "$HOME/.config/fish/conf.d/amvd.fish"
  say "Removed the old amvd install (the command is now: tandem)"
fi

cat > "$APPS/tandem.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Tandem
Comment=Use an Android phone as a second monitor
Exec=$BIN/tandem
Icon=video-display
Terminal=true
Categories=Utility;
EOF

# ---- 3. system packages for this distro + desktop (same list the TUI checks)
cd "$DEST/linux"
# Every check below must run under the interpreter `tandem` runs under (the
# system one): asking a conda/pyenv python3 whether PyGObject is installed
# gives the wrong answer for the program that will actually use it.
source ./python.sh
PY="$(tandem_python)" || { warn "python3 is required"; exit 1; }
read -r -a PKGS <<<"$("$PY" -c 'import core; print(" ".join(core.missing_packages(core.Config().resolved_backend())))')"
if (( ${#PKGS[@]} )); then
  say "Installing packages: ${PKGS[*]}"
  if command -v apt-get >/dev/null; then sudo apt-get update -qq || true; fi
  CMD="$("$PY" -c 'import core,sys; c=core.install_command(sys.argv[1:]); print(" ".join(c) if c else "")' "${PKGS[@]}")"
  if [[ -n "$CMD" ]]; then
    $CMD || warn "Package install failed — open 'tandem' → Dependencies to retry."
  else
    warn "Unknown distro: install these yourself: ${PKGS[*]}"
  fi
else
  say "All required packages are already installed"
fi

backend="$("$PY" -c 'import core; print(core.Config().resolved_backend() or "")')"
case "$backend" in
  gnome)    say "Desktop: GNOME (Wayland)";;
  hyprland) say "Desktop: Hyprland";;
  *)        warn "No supported desktop detected in this session (GNOME on Wayland or Hyprland)."
            warn "On Ubuntu, pick \"Ubuntu\" (not \"Ubuntu on Xorg\") on the login screen.";;
esac

# ---- 4. firewall: the phone connects in on TCP 5000 over Wi-Fi / tethering
#         (the USB-debugging path goes through adb on 127.0.0.1 and needs nothing)
FW="$("$PY" -c '
import core
f = core.firewall_check(core.Config().port)
print((f["name"] + "|" + " ".join(f["fix"])) if f else "")')"
if [[ -n "$FW" ]]; then
  warn "${FW%%|*} may block the phone on Wi-Fi. To open the port:  ${FW#*|}"
  if [[ -r /dev/tty ]]; then
    read -r -p "Open it now? [Y/n] " ans </dev/tty || ans=n
    if [[ ! "$ans" =~ ^[Nn] ]]; then
      if "$PY" -c 'import core, subprocess, sys
f = core.firewall_check(core.Config().port)
sys.exit(subprocess.run(f["fix"]).returncode if f else 0)'; then
        say "Port opened"
      else
        warn "Couldn't open the port"
      fi
    fi
  fi
fi

# ---- 5. touch input (Hyprland only): the phone's touches are replayed through a
#         virtual touchscreen in /dev/uinput, which is root-only on most distros.
#         A udev rule grants it to whoever is logged in at the seat (uaccess).
#         GNOME needs nothing: Mutter's RemoteDesktop API injects the touches.
TOUCH_FIX="$("$PY" -c '
import core, shlex
t = core.touch_setup_check(core.Config())
print(shlex.join(t["fix"]) if t and t["fix"] else "")')"
if [[ -n "$TOUCH_FIX" ]]; then
  warn "Touch input needs access to /dev/uinput (one-time setup, asks for sudo):"
  warn "  $TOUCH_FIX"
  if [[ -r /dev/tty ]]; then
    read -r -p "Set it up now? [Y/n] " ans </dev/tty || ans=n
    if [[ ! "$ans" =~ ^[Nn] ]]; then
      if "$PY" -c 'import core, subprocess, sys
t = core.touch_setup_check(core.Config())
sys.exit(subprocess.run(t["fix"]).returncode if t else 0)'; then
        say "Touch input ready"
      else
        warn "Couldn't set up touch input; run 'tandem', choose Start Tandem and press t"
      fi
    fi
  fi
fi

# ---- 6. make `tandem` callable from any new terminal
on_path=1; case ":$PATH:" in *":$BIN:"*) ;; *) on_path=0;; esac
if (( ! on_path )); then
  line='export PATH="$HOME/.local/bin:$PATH"   # added by tandem installer'
  for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
    [[ -f "$rc" || "$rc" == "$HOME/.bashrc" ]] || continue
    grep -qs '.local/bin' "$rc" || { echo "$line" >> "$rc"; say "Added ~/.local/bin to PATH in $(basename "$rc")"; }
  done
  if [[ -d "$HOME/.config/fish" ]]; then
    mkdir -p "$HOME/.config/fish/conf.d"
    echo 'fish_add_path -g $HOME/.local/bin' > "$HOME/.config/fish/conf.d/tandem.fish"
  fi
fi
say "Done. Open a new terminal and run:  tandem"
(( on_path )) || say "(or right now:  $BIN/tandem)"
say "Phone app: https://github.com/$REPO/releases/latest  (tap Tandem.apk)"

# Mark committed durably before deleting the old tree. Recovery completes
# interrupted cleanup rather than rolling back a partially removed backup.
mkdir "$tx/committed"
sync_dirs "$tx"
write_journal committed
recover_transaction
transaction_started=0
