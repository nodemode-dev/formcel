use std::time::Duration;

use tauri::{AppHandle, Manager};

use crate::engine_start::{engine_log, APP};

const STEP: Duration = Duration::from_secs(1);

pub enum Seen {
    Running,
    Stopped,
    Ended(Option<i32>),
}

pub fn start(app: AppHandle, look: impl Fn(&AppHandle) -> Seen + Send + 'static) {
    std::thread::spawn(move || loop {
        std::thread::sleep(STEP);
        match look(&app) {
            Seen::Running => {}
            Seen::Stopped => return,
            Seen::Ended(code) => return tell(&app, code),
        }
    });
}

fn tell(app: &AppHandle, code: Option<i32>) {
    let mut message = format!("{APP}'s engine stopped while {APP} was open, so changes can no longer be saved. Close {APP} and open it again to go on.");
    if let Some(code) = code {
        message.push_str(&format!("\n\nThe engine's exit code: {code}"));
    }
    if let Some(path) = engine_log() {
        message.push_str(&format!("\n\nThe engine's log: {}", path.display()));
    }
    eprintln!("{message}");
    crate::ask::ask(app, message, "Close FormCel", "Keep window open", |app, close| {
        if !close {
            return;
        }
        match app.get_webview_window("main") {
            Some(window) => {
                let _ = window.close();
            }
            None => app.exit(1),
        }
    });
}
