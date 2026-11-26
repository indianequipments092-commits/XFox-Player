// XFox Player — Windows desktop shell (Tauri v2).
// Minimal starter: opens the bundled src/loader.html start page (see
// tauri.conf.json — windows[0].url), which fetches the published loader
// and redirects to the latest HTML when online, or falls back to the
// bundled src/index.html when offline. It wires the plugins the player
// needs (file-open dialog, filesystem, opener, shell, window-state) and
// forwards files opened via "Open with XFox Player" (file associations /
// second-instance args) to the web UI via a `xfox-open-files` event.
// The web UI (src/index.html / the published xfox-player.html) already
// handles drag-and-drop, keyboard shortcuts and the player itself — the
// shell only provides native bridges the browser cannot.

#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use tauri::{Emitter, Manager};

fn collect_open_files(args: &[String]) -> Vec<String> {
    // Skip argv[0] (exe path). Everything else is a file path passed by
    // Explorer ("Open with") or a second-instance invocation.
    args.iter()
        .skip(1)
        .filter(|a| !a.starts_with('-'))
        .cloned()
        .collect()
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_fs::init())
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_window_state::Builder::default().build())
        .setup(|app| {
            // Files passed on launch (double-click / "Open with").
            let files = collect_open_files(&std::env::args().collect::<Vec<_>>());
            if !files.is_empty() {
                if let Some(win) = app.get_webview_window("main") {
                    let _ = win.emit("xfox-open-files", files);
                }
            }
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("error while running XFox Player");
}

fn main() {
    run();
}
