# XFox Player — Android APK project (Capacitor 6)

Local preparation only. **Nothing has been pushed to GitHub yet. No APK has been built yet.**

Source HTML: `xfox-player.html` (copy of the exported artifact, see `EXPORT-NOTE.md`).
App ID: `com.xfox.player` (suggested — needs Harry's confirmation before first release)
App name: `XFox Player`
Web dir: `www/` (`www/index.html` is the bundled app)

## How updates work (IE Billing pattern — loader, not bundled-only)

Like IE Billing, the APK loads a live loader URL (`server.url` =
`https://indianequipments092-commits.github.io/XFox-Player/loader.html`),
so HTML updates reach installed APKs **without a rebuild or reinstall**:
push HTML → GitHub Pages serves it → the APK loads it on next launch
(when online). Full flow: `docs/UPDATE-SYSTEM.md`.

- The bundled `www/index.html` is only the **offline fallback** — Capacitor
  loads it when the loader cannot be reached.
- Local videos never need internet; only the ~220 KB HTML is fetched.
- Manual update: Settings → Internet → **Check for Update** (injected
  into the repo HTML by `scripts/inject-update-check.py`).
- A fresh APK build is needed only for native changes (app ID, permissions,
  icon, plugins, Capacitor version).

## Repo layout (to push to indianequipments092-commits/XFox-Player, main)

```
XFox-Player/
  xfox-player.html          <- single-file app source of truth (edit this, then copy to www/)
  capacitor.config.json
  package.json
  www/index.html            <- built copy of xfox-player.html (workflow refreshes it)
  .github/workflows/build-apk.yml
  scripts/apply-android-manifest.py
  android-permissions.md
  assets/icon.svg           <- fox icon source; generate PNGs with @capacitor/assets
```

## Local build (after pushing + adding signing secrets)

```bash
npm install
npx cap add android        # first time only; creates android/
python3 scripts/apply-android-manifest.py   # injects video-player permissions
npx cap sync android
cd android && ./gradlew assembleRelease
# signed APK: android/app/build/outputs/apk/release/app-release.apk
```

Icon generation (needs the 512×512 PNG + splash, see `assets/`):

```bash
npx @capacitor/assets generate
```

## GitHub Actions

`.github/workflows/build-apk.yml` runs on push to `main` or manual dispatch.
It does: checkout → Node 20 + JDK 17 + Android SDK → npm install →
copy `xfox-player.html` → `www/index.html` → `npx cap add android` (if needed) →
`cap sync` → apply permissions → set versionCode = `github.run_number`,
versionName = `1.0.<run_number>` → `assembleRelease` → sign with keystore
secrets → publish `XFox-Player.apk` to a GitHub Release `v1.0.<run_number>`.

**Signing secrets required in the repo (Settings → Secrets and variables → Actions):**

| Secret | Purpose |
|---|---|
| `KEYSTORE_BASE64` | Base64 of the .keystore/.jks file |
| `KEYSTORE_PASSWORD` | Keystore password |
| `KEY_ALIAS` | Key alias inside the keystore |
| `KEY_PASSWORD` | Key password |

The workflow fails with a clear message if these are missing. Do **not** commit
a keystore file or any password to the repo.

## Permissions

See `android-permissions.md`. Principle: use the Storage Access Framework
(file picker) — no broad `MANAGE_EXTERNAL_STORAGE`, no `READ_EXTERNAL_STORAGE`
on Android 13+. Media is read only when the user picks a file/folder.
