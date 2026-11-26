# XFox Player — Windows desktop app (Tauri v2)

Local preparation. **Nothing has been pushed to GitHub yet. No installer has
been built yet.** This folder goes into the repo as `windows/`.

## Why Tauri (not Electron)

| | Tauri v2 (chosen) | Electron |
|---|---|---|
| Installer size | ~3–8 MB (uses system WebView2) | ~100+ MB (ships all of Chromium) |
| Memory | One WebView2 process, low | A full Chromium per app |
| Native features | Rust backend: file dialogs, file associations, drag-drop, window state | Same, via Node — heavier |
| HTML updates | Same loader system as the APK (see below) | Same loader possible, but the app is 15× bigger |
| Risk | Needs WebView2 (preinstalled on Windows 10/11) + Rust toolchain to build | Mature, but huge and slower to start |

Video playback is the WebView in both cases — Tauri does not make video
worse or better than Electron; it just makes the app far smaller and faster.

## Auto-update (same system as the APK)

See `UPDATE-SYSTEM.md` (copy of the APK doc). Short version:

- The Tauri start page is `src/loader.html` (bundled). On launch it fetches
  the published loader; if reachable it redirects to it, otherwise it opens
  the bundled `src/index.html`.
- Push HTML to the repo → GitHub Pages serves it → the installed Windows
  app picks it up automatically when online. No reinstall, no new MSI.
- Manual update: Settings → Internet → **Check for Update** (injected into
  the repo HTML by `../scripts/inject-update-check.py`).
- Offline: bundled `src/index.html` (the version shipped with the installer).

## Repo layout (inside indianequipments092-commits/XFox-Player)

```
windows/
  package.json            <- @tauri-apps/cli + api
  src/index.html          <- GENERATED at build time from repo-root xfox-player.html
  src/loader.html         <- bundled start page (online check + offline fallback)
  src-tauri/tauri.conf.json   <- app id com.xfox.player, file associations, MSI+NSIS
  src-tauri/Cargo.toml        <- tauri 2.x + dialog/fs/opener/shell/window-state plugins
  src-tauri/src/main.rs       <- forwards "Open with" files to the web UI
  src-tauri/capabilities/default.json
  src-tauri/icons/icon.png + icon.ico   <- generated at build time by the
    workflow (placeholder fox mark); commit real artwork here later
  UPDATE-SYSTEM.md
```

`src/index.html` is **not** committed — the `build-windows` workflow copies
the repo-root `xfox-player.html` there before building, so the installer
always ships the latest HTML.

## File associations / drag-drop / keyboard

- `tauri.conf.json → bundle.fileAssociations`: mp4, mkv, avi, mov, webm,
  wmv, flv, 3gp, mpg, mpeg, ts, m2ts, vob, ogv, m4v (video) and mp3, flac,
  wav, opus, ogg, m4a, aac (audio) open with XFox Player.
- Double-click / "Open with" files are forwarded by `main.rs` as an
  `xfox-open-files` event to the web UI. (The web UI must listen for that
  event and open the files — it already handles drag-drop and the file
  picker; the event hook is a small follow-up in the next artifact edit.
  If it is not wired yet, "Open with" still launches the app; the file
  itself can then be opened from inside the app.)
- Drag-and-drop onto the window and all keyboard shortcuts are handled by
  the web UI itself (same code as the APK/browser build).
- Window size/position is remembered (`window-state` plugin).

## Build locally (Windows PC)

Prerequisites: Rust (stable, via rustup), Node 20, WebView2 Runtime
(preinstalled on Windows 10/11).

```powershell
cd windows
npm install
Copy-Item ..\xfox-player.html src\index.html -Force
npm run build        # or: npx tauri build
# Installers: src-tauri\target\release\bundle\msi\*.msi
#             src-tauri\target\release\bundle\nsis\*.exe
```

## Build on GitHub Actions

`.github/workflows/build-windows.yml` (repo root) runs on `windows-latest`
on pushes touching `windows/**` (or manual dispatch) and uploads the MSI +
NSIS installers as the `XFox-Player-Windows` workflow artifact. Download
them from the Actions run page — there is no Release for Windows yet
(Harry can ask for one once the first installer is tested).
