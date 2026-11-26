# Android permissions — XFox Player

Principle: XFox is a local media player. It reads media **only when the
user picks a file or folder** (Storage Access Framework / system file
picker). It does **not** scan the whole device, does not upload anything,
and does not need broad storage access.

## Permissions injected by `scripts/apply-android-manifest.py`

Applied to `android/app/src/main/AndroidManifest.xml` after `npx cap add android`:

| Permission | Why | Android |
|---|---|---|
| `READ_MEDIA_VIDEO` | Read video files the user picks (scoped media) | 13+ (API 33+) |
| `READ_MEDIA_AUDIO` | Read audio files the user picks | 13+ (API 33+) |
| `READ_EXTERNAL_STORAGE` | Legacy fallback for picked files only, `maxSdkVersion="32"` | ≤12 |
| `FOREGROUND_SERVICE` + `FOREGROUND_SERVICE_MEDIA_PLAYBACK` | Background / notification playback if enabled | 14+ / 13+ |
| `POST_NOTIFICATIONS` | Playback notification controls (user can deny) | 13+ |
| `WAKE_LOCK` | Keep CPU awake during playback | all |
| `MODIFY_AUDIO_SETTINGS` | Volume / audio-focus handling | all |
| `BLUETOOTH_CONNECT` (`maxSdkVersion` none, runtime) | Headset / Bluetooth controls | 12+ |
| `INTERNET` + `ACCESS_NETWORK_STATE` | Only for remote/demo streams the user opens; local playback needs no internet | all |

## Deliberately NOT requested

- `MANAGE_EXTERNAL_STORAGE` (all-files access) — **not requested**. SAF picker is enough and Play Store policy is far stricter for it.
- `READ_MEDIA_IMAGES` — not needed (video/audio only).
- Location, contacts, camera, microphone — not needed.
- `REQUEST_INSTALL_PACKAGES` — not needed.

## Other manifest settings the script sets

- `android:requestLegacyExternalStorage` is **not** set (legacy flag, ignored on modern Android).
- App is `android:usesCleartextTraffic="false"` by default; demo streams are HTTPS.
- `android:supportsRtl`, orientation handling and `configChanges` are left to
  Capacitor's generated manifest; the script only adds permissions +
  `FOREGROUND_SERVICE` type, it does not rewrite the activity.
- Hardware acceleration is on by default for the WebView activity (needed for
  smooth video); do not turn it off.
