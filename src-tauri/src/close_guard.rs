use std::sync::{Mutex, MutexGuard};
use std::time::Duration;

use tauri::{AppHandle, Manager, WebviewWindow, Window, WindowEvent};

pub const QUIT: &str = "app-quit";
const SEEN_LIMIT: Duration = Duration::from_secs(4);
const ASK_PAGE: &str = "window.__formcelCloseAsked && window.__formcelCloseAsked()";
const NOT_ANSWERING: &str = "The window is not answering, so FormCel cannot tell whether your latest changes are saved.\n\nClose anyway?";

#[derive(Default)]
struct State {
    loaded: bool,
    asking: bool,
    waiting: Option<u64>,
    seq: u64,
}

#[derive(Default)]
pub struct CloseGuard(Mutex<State>);

impl CloseGuard {
    fn state(&self) -> MutexGuard<'_, State> {
        self.0.lock().unwrap_or_else(|poisoned| poisoned.into_inner())
    }
}

pub fn page_load(app: &AppHandle, finished: bool) {
    let guard = app.state::<CloseGuard>();
    let mut state = guard.state();
    state.loaded = finished;
    state.waiting = None;
}

pub fn on_event(window: &Window, event: &WindowEvent) {
    let WindowEvent::CloseRequested { api, .. } = event else { return };
    if window.label() != "main" {
        return;
    }
    let app = window.app_handle();
    let guard = app.state::<CloseGuard>();
    let seq = {
        let mut state = guard.state();
        if !state.loaded {
            return;
        }
        api.prevent_close();
        if state.asking || state.waiting.is_some() {
            return;
        }
        state.seq += 1;
        state.waiting = Some(state.seq);
        state.seq
    };
    let _ = window.unminimize();
    let _ = window.set_focus();
    if let Some(page) = app.get_webview_window("main") {
        let _ = page.eval(ASK_PAGE);
    }
    let app = app.clone();
    std::thread::spawn(move || {
        std::thread::sleep(SEEN_LIMIT);
        {
            let guard = app.state::<CloseGuard>();
            let mut state = guard.state();
            if state.waiting != Some(seq) {
                return;
            }
            state.waiting = None;
            state.asking = true;
        }
        crate::ask::ask(&app, NOT_ANSWERING.to_string(), "Close anyway", "Keep open", |app, close| {
            app.state::<CloseGuard>().state().asking = false;
            if close {
                leave(app);
            }
        });
    });
}

fn leave(app: &AppHandle) {
    if let Some(splash) = app.get_webview_window("splash") {
        let _ = splash.close();
    }
    match app.get_webview_window("main") {
        Some(window) if window.destroy().is_ok() => {}
        _ => app.exit(0),
    }
}

pub fn quit(app: &AppHandle) {
    let loaded = app.state::<CloseGuard>().state().loaded;
    match app.get_webview_window("main").filter(|_| loaded) {
        Some(window) => {
            let _ = window.close();
        }
        None => app.exit(0),
    }
}

#[tauri::command]
pub fn close_seen(window: WebviewWindow) {
    window.state::<CloseGuard>().state().waiting = None;
}

#[tauri::command]
pub fn close_now(window: WebviewWindow) {
    if window.label() == "main" {
        leave(window.app_handle());
    }
}
