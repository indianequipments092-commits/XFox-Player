# XFox Player — Auto-Update System (IE Billing pattern)

Harry's requirement: **push HTML to the repo → every installed APK / Windows
app picks it up automatically when online — no reinstall, no new build.**
Offline, the app keeps working on the version it already has. Manual update
is also available in Settings.

## Exact flow

```
1. Edit xfox-player.html (the single-file app)
   → run scripts/inject-update-check.py to re-apply the update code
     and re-bake XFOX_BUILD_HASH
2. git push to indianequipments092-commits/XFox-Player (main)
3. GitHub Pages serves the new files immediately at
     https://indianequipments092-commits.github.io/XFox-Player/
   (Pages must be enabled once: repo Settings → Pages → Source:
    "Deploy from a branch", branch main, folder / (root). No workflow
    needed — Pages serves the branch directly.)
4. APK (Capacitor, server.url = .../loader.html)
     → loader.html redirects (cache-busted) to xfox-player.html?v=<now>
     → the app IS the new HTML. No APK rebuild, no reinstall.
   Windows (Tauri, start page = bundled src/loader.html)
     → loader fetches the published loader; if reachable it redirects
       to it, otherwise it opens the bundled src/index.html.
5. Settings → Internet → "Check for Update" does the same check on demand.
```

### What the version check actually compares

`xfox-player.html` carries a baked `XFOX_BUILD_HASH` — the FNV-1a hash of
the file with its own hash line blanked out (so a file never differs from
itself just because of the baked hash). `checkForUpdate()` fetches the
published file, blanks its hash line the same way, hashes it, and compares:

- hash equal → toast "You are up to date — Version 1.0.0", nothing happens.
- hash differs → toast "Update found — restarting…" → reloads loader.html
  with a cache-buster, so the new HTML loads.
- fetch fails / offline → toast "No internet — using the version you
  already have", nothing happens.

The silent launch check (`maybeAutoUpdate`, 2.5 s after boot) runs only if
Settings → Internet → "Auto-update when online" is ON (default ON), the
device reports online, and no video is playing — it never interrupts playback.

## Manual update — where it lives

**Settings → Internet** (search "update" in Settings search):

- Switch: **Auto-update when online** (default ON).
- Button: **Check for Update → "Check now"** — the manual check above.
- Status is shown with toasts (the app's normal feedback), not a new screen.

The code lives in the repo copy of `xfox-player.html` only (injected by
`scripts/inject-update-check.py`). The live artifact keeps the old disabled
placeholder row — the next artifact edit should copy this exact block in
(see the script header for the anchors).

## Offline fallback — how each host survives without internet

| Host | Online | Offline |
|---|---|---|
| **APK (Capacitor)** | `server.url` loader → latest published HTML | Capacitor cannot reach `server.url`, so it falls back to the bundled `www/index.html` (the version shipped inside the APK). Belt-and-braces: `server.errorPath` is set to `index.html` in `capacitor.config.json`, so Capacitor's documented error path also shows the bundled player instead of an error page. Library/settings/progress are local anyway. |
| **Windows (Tauri)** | Bundled `src/loader.html` fetches the published loader; on HTTP 200 it redirects to it | Fetch fails/times out (6 s) → loader shows "No internet" and opens bundled `src/index.html`. |
| **Browser (plain file / Pages)** | Loads the published HTML directly | Opens whatever copy it has (downloaded file / cached page). |

**To verify on a real device (must be done by Harry, not in this VM):**
1. Install APK, open it online → About shows the published version.
2. Push a tiny visible change (e.g. a word in About) → reopen the APK
   online → the change is there, same app, no reinstall.
3. Turn on airplane mode → reopen → the app still opens (bundled version).
4. Settings → Check for Update while offline → "No internet" toast.
5. Same 4 steps on Windows.

## What does NOT need a rebuild

- **HTML-only changes** (features, fixes, text, settings): push → Pages →
  auto-update. The `build-apk` workflow does **not** run for HTML-only
  pushes (path filter), and no new APK is published.
- **Native changes** (app ID, permissions, icon, plugins, Capacitor
  version, versionCode): need an APK rebuild via the `build-apk` workflow
  (manual dispatch) and a reinstall. Same for Windows: Tauri/Rust/native
  changes need a new MSI/NSIS from `build-windows`.

## What is deliberately NOT used

- **No service worker.** A SW cache would add a second, hidden copy of the
  app that can go stale and fight the loader. The bundled copy is the
  offline fallback; the loader is the update path. Simple beats clever here.
- **No Tauri built-in updater.** `createUpdaterArtifacts` stays `false` in
  `tauri.conf.json` and there is no updater plugin in `Cargo.toml` —
  deliberately. The updater would ship new native binaries; HTML updates
  come through the loader instead, so no updater config is needed.
- **No Tauri built-in updater** for the HTML. Tauri's updater ships new
  *binaries*; the HTML updates through the loader, exactly like the APK.
  (Binary updates can be added later if Harry wants versioned installers.)
- **No background download of media.** Only the ~220 KB HTML file is fetched.
