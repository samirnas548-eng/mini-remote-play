# Mini Remote Play

Stream Windows PC games to an iPhone 12 mini over WebRTC with virtual Xbox controller inputs.

- **Web client (GitHub Pages):** `https://samirnas548-eng.github.io/mini-remote-play/`
- **PC host (GitHub Releases):** Download `mini-remote-play-windows.zip` from Releases after pushing a `v*` tag.

## Windows Host Setup
1. Install ViGEmBus (required by `vgamepad`).
2. Run `mini-remote-play.exe` from Releases (or `pip install -r server/requirements.txt && python server/main.py`).
3. Note your PC IPv4 address (`ipconfig`) or Tailscale IP.

## iPhone 12 mini Usage
1. Open the GitHub Pages URL in Safari (landscape).
2. Enter your signaling URL (e.g., `http://<PC_IP>:8080/offer`) and tap **Connect to PC**.
3. Optional: **Share -> Add to Home Screen** for full-screen PWA mode.
