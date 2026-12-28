use std::path::{Path, PathBuf};
use std::sync::Mutex;

use tauri::ipc::Response;
use tauri::State;
use tauri::{AppHandle, Manager};

const KINDS: &[&str] = &["fcel", "xlsx", "xlsm", "xls", "ods", "csv", "tsv"];
const MAX_BYTES: u64 = 512 * 1024 * 1024;
const PULL: &str = "window.__formcelOpenDesktop && window.__formcelOpenDesktop()";

#[derive(Default)]
pub struct Opened {
    waiting: Mutex<Vec<PathBuf>>,
    given: Mutex<Vec<PathBuf>>,
}

fn decode(s: &str) -> String {
    let bytes = s.as_bytes();
    let mut out = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'%' && i + 2 < bytes.len() {
            if let Some(b) = s.get(i + 1..i + 3).and_then(|h| u8::from_str_radix(h, 16).ok()) {
                out.push(b);
                i += 3;
                continue;
            }
        }
        out.push(bytes[i]);
        i += 1;
    }
    String::from_utf8_lossy(&out).into_owned()
}

fn as_path(arg: &str) -> PathBuf {
    match arg.strip_prefix("file://") {
        Some(rest) => PathBuf::from(decode(rest.strip_prefix("localhost").unwrap_or(rest))),
        None => PathBuf::from(arg),
    }
}

fn wanted(p: &Path) -> bool {
    p.is_file() && p.extension().and_then(|e| e.to_str()).is_some_and(|e| KINDS.iter().any(|k| k.eq_ignore_ascii_case(e)))
}

pub fn from_args() -> Opened {
    let paths = std::env::args_os().skip(1).filter_map(|a| a.to_str().map(as_path)).filter(|p| wanted(p)).collect();
    Opened { waiting: Mutex::new(paths), given: Mutex::new(Vec::new()) }
}

pub fn second_start(app: &AppHandle, args: Vec<String>, cwd: &str) {
    hand(app, args.iter().skip(1).map(|a| Path::new(cwd).join(as_path(a))).collect());
    if let Some(window) = app.get_webview_window("main").or_else(|| app.get_webview_window(crate::engine_start::FAILURE_LABEL)) {
        let _ = window.unminimize();
        let _ = window.show();
        let _ = window.set_focus();
    }
}

pub fn hand(app: &AppHandle, paths: Vec<PathBuf>) {
    let paths: Vec<PathBuf> = paths.into_iter().filter(|p| wanted(p)).collect();
    if paths.is_empty() {
        return;
    }
    if let Some(state) = app.try_state::<Opened>() {
        if let Ok(mut waiting) = state.waiting.lock() {
            waiting.extend(paths);
        }
    }
    if let Some(window) = app.get_webview_window("main") {
        let _ = window.eval(PULL);
        let _ = window.set_focus();
    }
}

#[tauri::command]
pub fn opened_take(state: State<'_, Opened>) -> Vec<String> {
    let taken = state.waiting.lock().map(|mut w| std::mem::take(&mut *w)).unwrap_or_default();
    if let Ok(mut given) = state.given.lock() {
        given.extend(taken.iter().cloned());
    }
    taken.iter().map(|p| p.display().to_string()).collect()
}

#[tauri::command]
pub fn opened_read(state: State<'_, Opened>, path: String) -> Result<Response, String> {
    let p = PathBuf::from(&path);
    {
        let mut given = state.given.lock().map_err(|_| "FormCel could not read that file.".to_string())?;
        let at = given.iter().position(|g| *g == p).ok_or("That file was not opened from the desktop.")?;
        given.remove(at);
    }
    let len = std::fs::metadata(&p).map_err(|e| format!("{path}: {e}"))?.len();
    if len > MAX_BYTES {
        return Err(format!("{path} is larger than 512 MB."));
    }
    std::fs::read(&p).map(Response::new).map_err(|e| format!("{path}: {e}"))
}
