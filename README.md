# Vesktop Voice Overlay

A lightweight, Discord-mobile-style floating circular voice chat overlay for **Linux X11** desktops (built and tested on **Linux Mint MATE** with **Vesktop 1.7.2**).

No title bars, no rectangular boxes, and no clutter — just floating circular Discord avatars with glowing green active-speaker rings, genuine X11 click-through, automatic voice-channel show/hide, and hover-revealed controls on your own avatar.

---

## Features

- **Floating Transparent Circular Overlay:** Uses an RGBA `Depth: 32` Cairo canvas (`OPERATOR_CLEAR`) with circular avatars, soft ambient shadows, and zero rectangular window container.
- **Glowing Active Speaker Rings:** Smoothly animated multi-layered green glow around whichever participant is currently speaking (`SPEAKING_START` / `SPEAKING_STOP`), plus compact mute/deafen status badges.
- **Always-On-Top & Sticky:** Stays above normal windows across workspaces (`_NET_WM_STATE_ABOVE`, `_NET_WM_STATE_STICKY`, `Gdk.WindowTypeHint.NOTIFICATION`).
- **Genuine X11 Click-Through + Dragging:**
  - **Locked (Click-Through):** Uses an empty X11 `ShapeInput` region (`cairo.Region()`) so clicks pass cleanly through to games and apps underneath.
  - **Unlocked (Draggable):** Drag anywhere on the circles to reposition the overlay on screen; position persists across restarts in `~/.config/vesktop-voice-controls/state.json`.
- **Hover Controls on Your Own Avatar:**
  - Hovering over **your own** circular avatar smoothly fades and scales out compact circular **Mute/Unmute**, **Deafen/Undeafen**, and **Lock/Unlock** buttons (automatically flipping left/right depending on which side of the screen the overlay sits).
  - Never pops up when hovering over other participants' avatars.
  - Temporarily enables X11 input over your avatar + buttons while hovering in click-through mode, then restores full click-through when your cursor leaves.
- **Automatic Voice Channel Detection (`auto_mode` enabled by default):**
  - Connects to Vesktop/Discord's local RPC WebSocket (`127.0.0.1:6463–6465`) using `GET_SELECTED_VOICE_CHANNEL` and `VOICE_CHANNEL_SELECT`.
  - Automatically shows when you join a voice channel, stays visible with zero flicker when switching channels (`350ms` leave-debounce), and hides automatically when you leave or close Discord/Vesktop.
- **Lightweight:** Event-driven RPC and on-demand animations (~`0%` idle CPU).

---

## Screenshots

| Floating Overlay (Active Speaker) | Hover Controls (Locked / Click-Through) | Unlocked (Draggable Mode) |
| :---: | :---: | :---: |
| ![Active Speaker](docs/overlay-active-speaker.png) | ![Hover Controls](docs/overlay-hover-controls.png) | ![Unlocked Mode](docs/overlay-unlocked.png) |

---

## Dependencies

- **OS / Display:** Linux with **X11** and an active compositing manager (e.g., `marco --composite`, `picom`, `xfwm4`, etc.)
- **Discord Client:** **Vesktop `1.6.9+`** (or official Discord desktop) with local RPC enabled
- **Python 3.10+** and system/Python packages:
  - `python3-gi` + `gir1.2-gtk-3.0` + `gir1.2-gdk-3.0` (GTK 3 / GDK 3 / Gio / GLib)
  - `python3-cairo` (PyCairo)
  - `python3-pil` (Pillow)
  - `python3-websockets` (`websockets`)

On Ubuntu / Linux Mint / Debian:

```bash
sudo apt install python3-gi python3-gi-cairo python3-pil python3-websockets gir1.2-gtk-3.0
```

---

## Installation

```bash
git clone https://github.com/ss3325713/vesktop-voice-overlay.git
cd vesktop-voice-overlay
./install.sh
```

`install.sh` installs:
- Executable to `~/.local/bin/vesktop-voice-controls`
- Application launcher to `~/.local/share/applications/vesktop-voice-controls.desktop`
- On MATE desktops: binds `Ctrl+Alt+V` (show/hide) and `Ctrl+Alt+O` (lock/unlock) via `org.mate.Marco.keybinding-commands` (`command-11` / `command-12`).

To enable MATE compositing on Linux Mint (required for true transparency on X11):

```bash
gsettings set com.linuxmint.desktop mate-window-manager 'marco-composite'
gsettings set org.mate.Marco.general compositing-manager true
marco --composite --replace &
```

### Uninstall

```bash
./uninstall.sh
# Or also restore Marco without compositing:
./uninstall.sh --restore-marco
```

---

## Usage

1. Start **Vesktop** (ensure **Rich Presence / arRPC** is enabled in Vesktop settings).
2. Launch `vesktop-voice-controls` (from your app menu as **Vesktop Voice Overlay** or from a terminal).
3. On first run, approve the StreamKit RPC authorization prompt in Vesktop (token is cached locally at `~/.config/vesktop-voice-controls/token.txt`).
4. Join a voice channel — the overlay appears automatically!

### CLI Flags (Single-Instance via `Gtk.Application`)

| Flag | Action |
| --- | --- |
| `--toggle-visible` | Show or hide the overlay (manual override in Auto mode) |
| `--show` / `--hide` | Explicitly show or hide the overlay |
| `--toggle-interactive` | Toggle Locked (Click-Through) vs Unlocked (Draggable) |
| `--toggle-mute` | Toggle microphone mute |
| `--toggle-deaf` | Toggle audio deafen |
| `--toggle-auto` / `--auto-on` / `--auto-off` | Toggle automatic voice-channel show/hide |
| `--status` | Print JSON status of the running overlay instance |
| `--quit` | Stop the running overlay |

---

## Keyboard Shortcuts

Configured automatically on MATE by `install.sh` (customizable in **Control Center → Keyboard Shortcuts** or for other DEs via the CLI flags above):

| Shortcut | Action |
| --- | --- |
| `Ctrl + Alt + V` | Show / Hide overlay |
| `Ctrl + Alt + O` | Lock (Click-Through) / Unlock (Draggable) overlay |

You can also left-click the **system tray icon** to toggle Lock/Unlock, or right-click it for Auto-Show, Show/Hide, Mute, Deafen, and Quit.

---

## Testing

Run the automated mock Discord RPC lifecycle test suite (requires no changes to your running Vesktop session):

```bash
python3 tests/test_auto_voice.py
```

---

## Known Limitations

- **X11 + Compositor Required:** Genuine transparency and `ShapeInput` click-through require an X11 session with a compositor running. Wayland compositors are not currently supported.
- **Requires Local Discord/Vesktop RPC:** Voice channel detection and mute/deafen controls depend on local RPC listening on `127.0.0.1:6463–6465` (Vesktop `1.6.9+` or official Discord desktop). If RPC is disabled or unavailable, the overlay fails safely by staying hidden in Auto mode.
- **Reconnect Interval:** When Discord/Vesktop is completely closed, the overlay checks ports `6463–6465` every `3` seconds, so opening Discord is detected within ~3 seconds.

---

## Credits & License

- Built for use with **[Vesktop](https://github.com/Vencord/Vesktop)** (`Vencord/Vesktop`, GPL-3.0) and its local Discord RPC server.
- Inspired by **[Discover Overlay](https://github.com/trigg/Discover)** (`trigg/Discover`, GPL-3.0) for pioneering Linux voice overlays via Discord's public **StreamKit Overlay** RPC flow.
- All code in this repository is original and independent; this project is not affiliated with Discord Inc. or Vencord.

Licensed under the **[MIT License](LICENSE)**.
