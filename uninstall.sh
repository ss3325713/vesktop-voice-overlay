#!/usr/bin/env bash
set -euo pipefail

RESTORE_MARCO=false
if [[ "${1:-}" == "--restore-marco" ]]; then
  RESTORE_MARCO=true
fi

systemctl --user stop vesktop-voice-controls.service 2>/dev/null || true
"$HOME/.local/bin/vesktop-voice-controls" --quit 2>/dev/null || true
pkill -f "$HOME/.local/bin/[v]esktop-voice-controls" 2>/dev/null || true

if command -v gsettings >/dev/null 2>&1; then
  gsettings reset org.mate.Marco.keybinding-commands command-11 2>/dev/null || true
  gsettings reset org.mate.Marco.keybinding-commands command-12 2>/dev/null || true
  gsettings reset org.mate.Marco.global-keybindings run-command-11 2>/dev/null || true
  gsettings reset org.mate.Marco.global-keybindings run-command-12 2>/dev/null || true
fi

rm -f "$HOME/.local/bin/vesktop-voice-controls"
rm -f "$HOME/.local/share/applications/vesktop-voice-controls.desktop"
rm -rf "$HOME/.config/vesktop-voice-controls"
rm -rf "$HOME/.cache/vesktop-voice-controls"
echo "Removed Vesktop Voice Overlay, shortcuts, config, and avatar cache."

if [[ "$RESTORE_MARCO" == "true" ]] && command -v gsettings >/dev/null 2>&1; then
  gsettings set com.linuxmint.desktop mate-window-manager 'marco' 2>/dev/null || true
  gsettings set org.mate.Marco.general compositing-manager false 2>/dev/null || true
  systemctl --user stop marco-wm.service 2>/dev/null || true
  systemd-run --user --collect --setenv=DISPLAY="${DISPLAY:-:0}" marco --no-composite --replace >/dev/null 2>&1 || true
  echo "Restored Marco without compositing."
fi
