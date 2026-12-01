#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="$HOME/.local/bin"
APP_DIR="$HOME/.local/share/applications"
EXEC_TARGET="$BIN_DIR/vesktop-voice-controls"

mkdir -p "$BIN_DIR" "$APP_DIR"
install -m 0755 "$REPO_DIR/vesktop-voice-controls" "$EXEC_TARGET"
sed "s|@EXEC_PATH@|$EXEC_TARGET|g" "$REPO_DIR/vesktop-voice-controls.desktop.in" > "$APP_DIR/vesktop-voice-controls.desktop"

echo "Installed binary to $EXEC_TARGET"
echo "Installed desktop launcher to $APP_DIR/vesktop-voice-controls.desktop"

if [[ "${XDG_CURRENT_DESKTOP:-}" == *"MATE"* ]] && command -v gsettings >/dev/null 2>&1; then
  echo "Configuring MATE/Marco global shortcuts (Ctrl+Alt+V show/hide, Ctrl+Alt+O lock/unlock)..."
  gsettings set org.mate.Marco.keybinding-commands command-11 "$EXEC_TARGET --toggle-visible"
  gsettings set org.mate.Marco.global-keybindings run-command-11 '<Primary><Alt>v'
  gsettings set org.mate.Marco.keybinding-commands command-12 "$EXEC_TARGET --toggle-interactive"
  gsettings set org.mate.Marco.global-keybindings run-command-12 '<Primary><Alt>o'

  if [[ "$(gsettings get org.mate.Marco.general compositing-manager 2>/dev/null || echo false)" != "true" ]]; then
    echo "Tip: Enable MATE compositing for true X11 transparency:"
    echo "  gsettings set com.linuxmint.desktop mate-window-manager 'marco-composite'"
    echo "  gsettings set org.mate.Marco.general compositing-manager true"
  fi
fi

echo "Done! Run: $EXEC_TARGET"
