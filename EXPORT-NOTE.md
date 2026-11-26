# Export freshness — READ BEFORE PUSHING

The HTML in this repo (`xfox-player.html`) is the exported artifact PLUS
the update-system patch from `scripts/inject-update-check.py`:

- Source export: `~/workspace/your_files/xfox-player/xfox-player.html`
  - Size: 220,806 bytes
  - SHA-256: `1836af0b7c5bb8676032b30da0034c0004dde95238a547afa30e28534a71c052`
  - Source file date: 2026-11-26 14:24 IST
- After patch (`scripts/inject-update-check.py`, re-runnable):
  - Size: 222,730 bytes
  - `XFOX_BUILD_HASH=b65bf971` (FNV-1a of the file with its hash line blanked)
  - Changes: auto-update default ON, working "Check for Update" button in
    Settings → Internet, `checkForUpdate()`/`maybeAutoUpdate()` + loader
    URLs, silent launch check 2.5 s after boot. Nothing else changed.

**Warning: the source export may be STALE.** The artifact `xfox-player`
has had edits after the 14:24 IST export (400% volume + boost-persistence,
brightness panel, DPR fit-math, fullscreen-overlay fixes — the export
already contains those up to 14:24, but later artifact edits would not).
Before pushing, re-export the artifact (artifact.export, slug
`xfox-player`), re-run the inject script, and update the hash/size above.

To refresh:
```bash
# 1. re-export the artifact to ~/workspace/your_files/xfox-player/xfox-player.html
# 2. copy it here and re-patch:
cp ~/workspace/your_files/xfox-player/xfox-player.html xfox-player.html
python3 scripts/inject-update-check.py xfox-player.html xfox-player.html
cp xfox-player.html www/index.html   # local fallback copy (workflow regenerates it)
```
