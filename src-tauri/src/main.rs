#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::io::{BufRead, BufReader};
use std::process::{Child, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::mpsc;
use std::sync::{Arc, Mutex};
use std::time::Duration;

use tauri::{Manager, RunEvent, WebviewUrl, WebviewWindowBuilder, WindowEvent};

use engine_start::{Failure, Heard, Tail};
use engine_watch::Seen;

mod ask;
mod close_guard;
#[cfg(target_os = "linux")]
mod desktop_entry;
mod engine_start;
mod engine_watch;
mod open_files;
mod packaged;
mod reveal;
mod system_fonts;
#[cfg(target_os = "linux")]
mod system_wayland;
mod text_edit;
mod titlebar;
mod traffic_lights;
mod ui_scale;
#[cfg(windows)]
mod win_job;
mod window_store;

const FALLBACK_SIZE: (f64, f64) = (1440.0, 900.0);
const MIN_SIZE: (f64, f64) = (800.0, 520.0);
const SCREEN_FRACTION: f64 = 0.9;

static FAILURE_SHOWN: AtomicBool = AtomicBool::new(false);

#[cfg(target_os = "linux")]
const DESKTOP: desktop_entry::Spec = desktop_entry::Spec {
    id: "ai.nodemode.formcel",
    name: "FormCel",
    comment: "Spreadsheets on your own machine, with Excel files in and out.",
    categories: "Office;Spreadsheet;",
    mime_types: "application/vnd.nodemode.formcel;application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;application/vnd.ms-excel.sheet.macroEnabled.12;application/vnd.ms-excel;application/vnd.oasis.opendocument.spreadsheet;text/csv;text/tab-separated-values;",
};

#[cfg(target_os = "linux")]
#[tauri::command]
fn desktop_entry_status(app: tauri::AppHandle, state: tauri::State<'_, desktop_entry::DesktopEntry>) -> desktop_entry::Status {
    desktop_entry::status(&app, &state, &DESKTOP)
}

#[cfg(target_os = "linux")]
#[tauri::command]
fn desktop_entry_set(app: tauri::AppHandle, on: bool) -> Result<desktop_entry::Outcome, String> {
    desktop_entry::set_enabled(&app, &DESKTOP, on)
}

#[cfg(not(target_os = "linux"))]
#[tauri::command]
fn desktop_entry_status() -> serde_json::Value {
    serde_json::json!({ "outcome": "none", "appimage": false, "enabled": false, "path": "" })
}

#[cfg(not(target_os = "linux"))]
#[tauri::command]
fn desktop_entry_set(on: bool) -> serde_json::Value {
    let _ = on;
    serde_json::json!({ "outcome": "none", "appimage": false, "enabled": false, "path": "" })
}

struct Engine(Mutex<Option<Child>>);

type Started = (Child, mpsc::Receiver<Heard>, Arc<Mutex<Tail>>);

fn port_in(line: &str) -> Option<u16> {
    let rest = &line[line.find("http://127.0.0.1:")? + "http://127.0.0.1:".len()..];
    let digits: String = rest.chars().take_while(|c| c.is_ascii_digit()).collect();
    digits.parse().ok()
}

fn key_in(line: &str) -> Option<String> {
    let rest = line.trim().strip_prefix("formcel-window-key: ")?;
    (rest.len() >= 32 && rest.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_')).then(|| rest.to_string())
}

fn spawn_engine() -> Result<Started, Failure> {
    let mut command = packaged::engine_command().ok_or(Failure::Missing)?;
    command
        .env("FORMCEL_PORT", "0")
        .env("FORMCEL_WINDOW_KEY_STDOUT", "1")
        .env("FORMCEL_HOST", "127.0.0.1")
        .env(engine_start::SHELL_ENV, std::process::id().to_string())
        .env("PYTHONUNBUFFERED", "1")
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        command.creation_flags(0x0800_0000);
    }
    let mut child = command.spawn().map_err(|err| Failure::NotStarted(err.to_string()))?;
    #[cfg(windows)]
    win_job::hold(&child);
    let (tx, rx) = mpsc::channel();
    let tail = Arc::new(Mutex::new(Tail::default()));
    let out = child.stdout.take().map(|pipe| Box::new(pipe) as Box<dyn std::io::Read + Send>);
    let err = child.stderr.take().map(|pipe| Box::new(pipe) as Box<dyn std::io::Read + Send>);
    for (pipe, keyed) in [(out, true), (err, false)] {
        let Some(pipe) = pipe else { continue };
        let tx = tx.clone();
        let tail = Arc::clone(&tail);
        std::thread::spawn(move || {
            let mut reader = BufReader::new(pipe);
            let mut raw = Vec::new();
            loop {
                raw.clear();
                match reader.read_until(b'\n', &mut raw) {
                    Ok(0) | Err(_) => break,
                    Ok(_) => {}
                }
                let text = String::from_utf8_lossy(&raw);
                let line = text.trim_end_matches(['\r', '\n']);
                if keyed {
                    if let Some(key) = key_in(line) {
                        let _ = tx.send(Heard::Key(key));
                        continue;
                    }
                }
                if let Ok(mut kept) = tail.lock() {
                    kept.push(line);
                }
                if let Some(port) = port_in(line) {
                    let _ = tx.send(Heard::Port(port));
                }
            }
        });
    }
    Ok((child, rx, tail))
}

#[cfg(unix)]
fn stop_gently(child: &mut Child) -> bool {
    if !matches!(child.try_wait(), Ok(None)) {
        return false;
    }
    let asked = std::process::Command::new("kill")
        .args(["-TERM", &child.id().to_string()])
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status()
        .is_ok_and(|status| status.success());
    if !asked {
        return false;
    }
    for _ in 0..60 {
        std::thread::sleep(Duration::from_millis(50));
        if matches!(child.try_wait(), Ok(Some(_))) {
            return true;
        }
    }
    false
}

fn kill_engine(app: &tauri::AppHandle) {
    if let Some(engine) = app.try_state::<Engine>() {
        if let Some(mut child) = engine.0.lock().ok().and_then(|mut g| g.take()) {
            #[cfg(unix)]
            if stop_gently(&mut child) {
                return;
            }
            #[cfg(windows)]
            win_job::end();
            let _ = child.kill();
            let _ = child.wait();
        }
    }
}

fn engine_seen(app: &tauri::AppHandle) -> Seen {
    let Some(engine) = app.try_state::<Engine>() else { return Seen::Stopped };
    let Ok(mut slot) = engine.0.lock() else { return Seen::Stopped };
    match slot.as_mut().map(|child| child.try_wait()) {
        Some(Ok(None)) => Seen::Running,
        Some(Ok(Some(status))) => Seen::Ended(status.code()),
        _ => Seen::Stopped,
    }
}

fn engine_exit_code(app: &tauri::AppHandle) -> Option<i32> {
    let engine = app.try_state::<Engine>()?;
    let mut waited = Duration::ZERO;
    while waited < engine_start::EXIT_WAIT {
        if let Ok(mut slot) = engine.0.lock() {
            match slot.as_mut().map(|child| child.try_wait()) {
                Some(Ok(Some(status))) => return status.code(),
                Some(Ok(None)) => {}
                _ => return None,
            }
        }
        std::thread::sleep(engine_start::EXIT_STEP);
        waited += engine_start::EXIT_STEP;
    }
    None
}

fn show_failure(app: &tauri::AppHandle) {
    if FAILURE_SHOWN.swap(true, Ordering::SeqCst) {
        return;
    }
    if let Some(window) = app.get_webview_window(engine_start::FAILURE_LABEL) {
        let _ = window.show();
        let _ = window.set_focus();
    }
    if let Some(splash) = app.get_webview_window("splash") {
        let _ = splash.close();
    }
    kill_engine(app);
}

#[tauri::command]
fn failure_close(app: tauri::AppHandle) {
    kill_engine(&app);
    app.exit(1);
}

fn engine_failed(app: &tauri::AppHandle, failure: Failure, tail: &[String]) {
    let failure = match failure {
        Failure::Stopped(None) => Failure::Stopped(engine_exit_code(app)),
        other => other,
    };
    let log = engine_start::engine_log();
    let light = app.get_webview_window("splash").and_then(|splash| splash.theme().ok()) == Some(tauri::Theme::Light);
    let (r, g, b) = if light { engine_start::FAILURE_LIGHT } else { engine_start::FAILURE_DARK };
    let built = WebviewWindowBuilder::new(app, engine_start::FAILURE_LABEL, WebviewUrl::App(engine_start::FAILURE_PAGE.into()))
        .title(engine_start::APP)
        .visible(false)
        .background_color(tauri::window::Color(r, g, b, 255))
        .inner_size(engine_start::FAILURE_SIZE.0, engine_start::FAILURE_SIZE.1)
        .min_inner_size(engine_start::FAILURE_SIZE.0 * 0.75, engine_start::FAILURE_SIZE.1 * 0.75)
        .center()
        .focused(true)
        .initialization_script(engine_start::page_script(&failure, tail, log.as_deref()))
        .on_page_load(|window, payload| {
            if matches!(payload.event(), tauri::webview::PageLoadEvent::Finished) {
                show_failure(window.app_handle());
            }
        })
        .build();
    if built.is_err() {
        eprintln!("{}", engine_start::message(&failure, tail, log.as_deref()));
        kill_engine(app);
        app.exit(1);
        return;
    }
    std::thread::sleep(engine_start::SHOW_WAIT);
    show_failure(app);
}

fn open_main(app: &tauri::AppHandle, port: u16, key: Option<String>) -> bool {
    let (width, height) = app
        .primary_monitor()
        .ok()
        .flatten()
        .map(|monitor| {
            let logical = monitor.size().to_logical::<f64>(monitor.scale_factor());
            (logical.width * SCREEN_FRACTION, logical.height * SCREEN_FRACTION)
        })
        .unwrap_or(FALLBACK_SIZE);
    let url = format!("http://127.0.0.1:{port}/");
    let kept = window_store::script(app, &format!("http://127.0.0.1:{port}"));
    let builder = WebviewWindowBuilder::new(app, "main", WebviewUrl::External(url.parse().unwrap()))
        .initialization_script(kept)
        .title("FormCel")
        .visible(reveal::BUILD_VISIBLE)
        .background_color(reveal::BACKGROUND)
        .inner_size(width, height)
        .min_inner_size(MIN_SIZE.0, MIN_SIZE.1)
        .center()
        .decorations(titlebar::decorated(app))
        .disable_drag_drop_handler()
        .initialization_script(format!("window.__FORMCEL_TITLEBAR = {:?};", titlebar::mode(app)));
    let origin = format!("http://127.0.0.1:{port}");
    let builder = match &key {
        Some(value) => builder.initialization_script(format!("if (window.location.origin === {origin:?}) {{ window.__FORMCEL_WINDOW_KEY = {value:?}; }}")),
        None => builder,
    };
    #[cfg(target_os = "macos")]
    let builder = builder.title_bar_style(tauri::TitleBarStyle::Overlay).hidden_title(true);
    let builder = builder.on_page_load(|window, payload| {
        ui_scale::apply(window.as_ref());
        let finished = matches!(payload.event(), tauri::webview::PageLoadEvent::Finished);
        close_guard::page_load(window.app_handle(), finished);
        if finished {
            traffic_lights::place(&window.as_ref().window());
        }
    });
    match builder.build() {
        Ok(window) => {
            reveal::conceal(&window);
            traffic_lights::place(&window.as_ref().window());
            true
        }
        Err(_) => false,
    }
}

fn main() {
    #[cfg(target_os = "linux")]
    system_wayland::use_system_wayland();
    reveal::mark_launch();
    let builder = tauri::Builder::default();
    #[cfg(target_os = "linux")]
    let builder = builder.manage(desktop_entry::DesktopEntry::default());
    let app = builder
        .plugin(tauri_plugin_single_instance::init(|app, args, cwd| open_files::second_start(app, args, &cwd)))
        .on_window_event(|window, event| {
            close_guard::on_event(window, event);
            if window.label() == engine_start::FAILURE_LABEL && matches!(event, WindowEvent::Destroyed) {
                kill_engine(window.app_handle());
                window.app_handle().exit(1);
                return;
            }
            if window.label() == "main"
                && matches!(event, WindowEvent::Resized(_) | WindowEvent::Focused(_) | WindowEvent::ThemeChanged(_) | WindowEvent::ScaleFactorChanged { .. })
            {
                traffic_lights::place(window);
            }
        })
        .invoke_handler(tauri::generate_handler![traffic_lights::set_window_title, reveal::app_ready, text_edit::text_edit, system_fonts::system_fonts, failure_close, desktop_entry_status, desktop_entry_set, ui_scale::ui_scale_get, ui_scale::ui_scale_set, titlebar::titlebar_get, titlebar::titlebar_set, window_store::window_store_set, open_files::opened_take, open_files::opened_read, close_guard::close_seen, close_guard::close_now])
        .on_menu_event(|app, event| {
            if event.id().as_ref() == close_guard::QUIT {
                close_guard::quit(app);
            }
        })
        .manage(close_guard::CloseGuard::default())
        .manage(Engine(Mutex::new(None)))
        .manage(open_files::from_args())
        .setup(|app| {
            let handle = app.handle().clone();
            #[cfg(target_os = "linux")]
            desktop_entry::sync(&handle, &DESKTOP);
            reveal::round_splash(&handle);
            let (child, rx, tail) = match spawn_engine() {
                Ok(started) => started,
                Err(failure) => {
                    std::thread::spawn(move || engine_failed(&handle, failure, &[]));
                    return Ok(());
                }
            };
            *app.state::<Engine>().0.lock().unwrap() = Some(child);
            std::thread::spawn(move || {
                let failure = match engine_start::heard(&rx) {
                    Ok((port, key)) => {
                        if open_main(&handle, port, Some(key)) {
                            engine_watch::start(handle, engine_seen);
                            return;
                        }
                        Failure::Window
                    }
                    Err(failure) => failure,
                };
                let lines = tail.lock().map(|kept| kept.lines()).unwrap_or_default();
                engine_failed(&handle, failure, &lines);
            });
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("FormCel could not start");
    app.run(|handle, event| {
        #[cfg(any(target_os = "macos", target_os = "ios"))]
        if let RunEvent::Opened { urls } = &event {
            open_files::hand(handle, urls.iter().filter_map(|u| u.to_file_path().ok()).collect());
        }
        if let RunEvent::Exit = event {
            kill_engine(handle);
        }
    });
}
