use rfd::{AsyncMessageDialog, MessageButtons, MessageDialogResult, MessageLevel};
use tauri::{AppHandle, Manager};

pub fn ask(app: &AppHandle, message: String, yes: &'static str, no: &'static str, then: impl FnOnce(&AppHandle, bool) + Send + 'static) {
    let handle = app.clone();
    let _ = app.run_on_main_thread(move || {
        let mut dialog = AsyncMessageDialog::new()
            .set_title(crate::engine_start::APP)
            .set_description(message)
            .set_level(MessageLevel::Warning)
            .set_buttons(MessageButtons::OkCancelCustom(yes.to_string(), no.to_string()));
        if let Some(window) = handle.get_webview_window("main") {
            dialog = dialog.set_parent(&window);
        }
        let shown = dialog.show();
        std::thread::spawn(move || {
            let chosen = match tauri::async_runtime::block_on(shown) {
                MessageDialogResult::Ok | MessageDialogResult::Yes => true,
                MessageDialogResult::Custom(label) => label == yes,
                _ => false,
            };
            then(&handle, chosen);
        });
    });
}
