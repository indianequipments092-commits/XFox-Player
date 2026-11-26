#!/usr/bin/env python3
"""Inject the working auto/manual update system into the repo copy of XFox.

Usage:
    python3 scripts/inject-update-check.py [source.html] [dest.html]
Defaults: source = ../your_files export is NOT read here — pass the paths
explicitly, or run from the repo root as:
    python3 scripts/inject-update-check.py xfox-player.html xfox-player.html

What it does (and ONLY this — it never touches playback, library or settings
logic anywhere else):
  1. Flips the default `updateCheck:false` -> `updateCheck:true`
     (auto-update on by default; the user can turn it off in Settings).
  2. Replaces the dead Settings placeholder
     `sw('updateCheck','Update checks','Not implemented …')`
     with a working auto-update switch + a "Check for Update" button.
  3. Wires the button in wireSettingsActions().
  4. Inserts checkForUpdate()/maybeAutoUpdate() + the loader URLs before
     the Backup & restore section.
  5. Calls maybeAutoUpdate() 2.5s after boot (never while a video plays).
  6. Bakes XFOX_BUILD_HASH: the FNV-1a hash of the final file with its own
     hash line blanked out, so a file never differs from itself only
     because of the baked hash. The runtime check blanks the hash line
     in the fetched remote file the same way before comparing.

Idempotent: running it twice on an already-patched file is a no-op
(exits 0, "already patched"). Run it again after every fresh export.
"""
import hashlib
import re
import sys
from pathlib import Path

LOADER_URL = "https://indianequipments092-commits.github.io/XFox-Player/loader.html"
APP_URL = "https://indianequipments092-commits.github.io/XFox-Player/xfox-player.html"
PLACEHOLDER = "__XFOX_BUILD_HASH__"

UPDATE_JS = """
/* ---------- App updates: auto (loader) + manual Check for Update ----------
   See docs/UPDATE-SYSTEM.md for the full flow.
   - APK/Windows load the published HTML through loader.html, so a repo
     push updates the installed app automatically when online.
   - This code only ADDS the manual check + the silent launch check.
   - Version identity is a hash of the published file with its own hash
     line blanked out, so the baked hash never makes a file differ from
     itself. XFOX_BUILD_HASH is filled in by scripts/inject-update-check.py
     when the repo copy is prepared. */
const XFOX_LOADER_URL='__LOADER_URL__';
const XFOX_APP_URL='__APP_URL__';
const XFOX_BUILD_HASH='__XFOX_BUILD_HASH__';
function xfoxHash(s){ let h=0x811c9dc5; for(let i=0;i<s.length;i++){ h^=s.charCodeAt(i); h=Math.imul(h,0x01000193)>>>0; } return ('0000000'+h.toString(16)).slice(-8); }
function xfoxBlankHash(s){ return s.replace(/XFOX_BUILD_HASH='[0-9a-f]*'/, "XFOX_BUILD_HASH=''"); }
async function xfoxFetchRemote(){ const c=new AbortController(); const t=setTimeout(()=>c.abort(),8000); try{ const r=await fetch(XFOX_APP_URL+'?v='+Date.now(),{cache:'no-store',signal:c.signal}); if(!r.ok)throw new Error('HTTP '+r.status); return await r.text(); } finally{ clearTimeout(t); } }
async function checkForUpdate(manual){
  try{
    const remote=await xfoxFetchRemote();
    if(xfoxHash(xfoxBlankHash(remote))===XFOX_BUILD_HASH){ if(manual)toast('You are up to date — Version 1.0.0'); return false; }
    if(manual)toast('Update found — restarting with the latest version…');
    setTimeout(()=>{ location.href=XFOX_LOADER_URL+'?v='+Date.now(); }, manual?900:0);
    return true;
  }catch(e){ if(manual)toast('No internet — using the version you already have'); return false; }
}
function maybeAutoUpdate(){
  if(!S.settings.updateCheck) return;   // user turned auto-update off
  if(!navigator.onLine) return;         // offline: keep the bundled version
  if(curItem()) return;                 // never interrupt playback
  checkForUpdate(false);
}
""".replace("__LOADER_URL__", LOADER_URL).replace("__APP_URL__", APP_URL)


def fnv1a_hex(text: str) -> str:
    h = 0x811C9DC5
    for b in text.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return format(h, "08x")


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("xfox-player.html")
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src
    text = src.read_text(encoding="utf-8")

    if "checkForUpdate(manual)" in text:
        print("already patched — nothing to do")
        return 0

    # 1. Default auto-update ON.
    old_default = "onlineSubs:false, metaProvider:false, updateCheck:false,"
    new_default = "onlineSubs:false, metaProvider:false, updateCheck:true,"
    assert old_default in text, "defaultSettings anchor not found"
    text = text.replace(old_default, new_default, 1)

    # 2. Replace the dead placeholder with a working switch + Check button.
    old_row = (
        "+sw('updateCheck','Update checks','Not implemented — this page updates "
        "when its publisher ships a new version.',false,true)"
    )
    new_row = (
        "+sw('updateCheck','Auto-update when online','When you open XFox and the "
        "internet is available, it silently checks the published version and "
        "restarts on the latest HTML. Turn it off to stay on the version you "
        "already have.')"
        "\n     +act('Check for Update','Check the published version right now. "
        "If a newer HTML is published, XFox restarts on it. If you are offline, "
        "nothing changes.','Check now','set-check-update')"
    )
    assert old_row in text, "updateCheck placeholder row not found"
    text = text.replace(old_row, new_row, 1)

    # 3. Wire the button.
    old_wire = "  on('set-reset-all',resetAllSettings);"
    new_wire = old_wire + "\n  on('set-check-update',()=>checkForUpdate(true));"
    assert old_wire in text, "wireSettingsActions anchor not found"
    text = text.replace(old_wire, new_wire, 1)

    # 4. Insert the update code before the Backup & restore section.
    anchor = "/* ---------- Backup & restore (versioned JSON, verified before applying) ---------- */"
    assert anchor in text, "backup section anchor not found"
    text = text.replace(anchor, UPDATE_JS + "\n" + anchor, 1)

    # 5. Silent launch check after boot.
    old_boot = "go('home');\n</script>"
    new_boot = "go('home');\nsetTimeout(maybeAutoUpdate,2500);\n</script>"
    assert old_boot in text, "boot anchor not found"
    text = text.replace(old_boot, new_boot, 1)

    # 6. Bake the hash (hash of the file with its own hash line blanked).
    assert PLACEHOLDER in text, "hash placeholder missing after injection"
    blanked = text.replace(
        "XFOX_BUILD_HASH='" + PLACEHOLDER + "'", "XFOX_BUILD_HASH=''"
    )
    digest = fnv1a_hex(blanked)
    text = text.replace(PLACEHOLDER, digest, 1)
    assert PLACEHOLDER not in text

    dst.write_text(text, encoding="utf-8")
    print(f"patched {dst} ({len(text)} bytes) — XFOX_BUILD_HASH={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
