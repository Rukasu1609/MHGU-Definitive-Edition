//! The window fits a small screen (1920 x 1080 at 200 %: 960 x 540 logical). Its fixed size (min = max, ui/app.slint)
//! is cut to its monitor's size at the window's scale, less the margins, and to any smaller size a compositor gives it
//! (KDE's bounds, sway's clamp to the screen). Slint then resizes the window, and Hyprland, which ignores the window's
//! own resize, shrinks a floating window to its maximum. The fixed size only shrinks: a compositor answering an older
//! request with 1066 x 600 does not grow it back.
//!
//! KDE's cut is read before Slint sees the events that bring it: at any scale but 1, Slint 1.18.1 then asks again for
//! the size the window had before it opened, and the fixed size has to be there to hold it. X11 and Windows have no cut.
//!
//! The UI scale (Settings) multiplies the system's: Slint gets the product as the window's scale once it has the
//! system's, at the start and after each scale winit reports (Slint takes winit's as it is). Slint 1.18.1 resizes the
//! window by a logical size that winit turns into pixels at the system's scale alone (when its fixed size changes, and
//! after a float rounding of it), and sends the min / max size only when they change in logical px. So under a UI
//! scale the window gets its size and min / max here, in pixels, and a size Slint set wrong is put back.

use slint::ComponentHandle;
use slint::winit_030::{CustomApplicationHandler, EventResult, WinitWindowAccessor, winit};
use std::cell::Cell;
use winit::event::WindowEvent;
use winit::event_loop::ActiveEventLoop;

/// What the panels, the title bar and the window's frame take from the monitor (logical px): no API gives it before
/// the window is placed. Across, also Slint's rounding to whole pixels at a fractional scale.
const MARGIN_W: f64 = 16.0;
const MARGIN_H: f64 = 96.0;
/// ui/app.slint's fixed size
const DESIGN_W: f64 = 1066.0;
const DESIGN_H: f64 = 600.0;

pub struct Fit;

thread_local! {
    /// the UI scale, and the one Slint has: they differ until show_scale()
    static SCALE: Cell<f64> = const { Cell::new(1.0) };
    static SHOWN: Cell<f64> = const { Cell::new(1.0) };
}

/// The UI scale in percent (settings.ui_scale, a hand-edited file kept to 50 - 300 %). The window shows it at its
/// next event, or at show_scale().
pub fn set_scale(percent: u32) {
    SCALE.set(f64::from(percent.clamp(50, 300)) / 100.0);
}

/// Slint's scale to the system's times the UI scale, the window back to its design's size cut to the screen at that
/// scale. Not while Slint has yet to take a scale winit reported: it would replace this one.
pub fn show_scale(ui: &crate::AppWindow) {
    if SHOWN.get() == SCALE.get() {
        return;
    }
    let Some((sf, monitor)) = ui.window().with_winit_window(|w| (w.scale_factor(), monitor(w))) else { return };
    if (ui.window().scale_factor() as f64 - sf * SHOWN.get()).abs() > 0.001 {
        return;
    }
    let scale = sf * SCALE.get();
    ui.window().dispatch_event(slint::platform::WindowEvent::ScaleFactorChanged { scale_factor: scale as f32 });
    SHOWN.set(SCALE.get());
    let (w, h) = match monitor {
        Some(px) => {
            let (sw, sh) = screen(px, scale);
            (DESIGN_W.min(sw), DESIGN_H.min(sh))
        }
        None => (DESIGN_W, DESIGN_H),
    };
    ui.set_fixed_width(w as f32);
    ui.set_fixed_height(h as f32);
    resize(ui, w, h, scale);
}

/// Wayland: no current monitor before the window is mapped
fn monitor(w: &winit::window::Window) -> Option<winit::dpi::PhysicalSize<u32>> {
    w.current_monitor().or_else(|| w.available_monitors().next()).map(|m| m.size())
}

/// The room on the monitor (physical size `px`) at scale `sf`, in logical px: the margins are the system's, so they
/// shrink with the UI scale. Wayland gives the panel's own mode, not rotated: a handheld's portrait panel shown
/// landscape (Steam Deck: 800 x 1280).
fn screen(px: winit::dpi::PhysicalSize<u32>, sf: f64) -> (f64, f64) {
    let ui = SHOWN.get();
    let w = px.width.max(px.height) as f64 / sf - MARGIN_W / ui;
    let h = px.width.min(px.height) as f64 / sf - MARGIN_H / ui;
    if ui == 1.0 { (w, h) } else { (w.floor(), h.floor()) }
}

/// The window to `w` x `h` logical px at scale `sf`, as pixels; under a UI scale its min and max size too.
fn resize(ui: &crate::AppWindow, w: f64, h: f64, sf: f64) {
    let px = slint::PhysicalSize::new((w * sf).round() as u32, (h * sf).round() as u32);
    if SHOWN.get() != 1.0 {
        ui.window().with_winit_window(|win| {
            let s = Some(winit::dpi::PhysicalSize::new(px.width, px.height));
            win.set_min_inner_size(s);
            win.set_max_inner_size(s);
        });
    }
    ui.window().set_size(px);
}

fn refit(w: &winit::window::Window, resend: bool) {
    let (Some(ui), Some(px)) = (crate::UI.with_borrow(|u| u.as_ref().and_then(|u| u.upgrade())), monitor(w)) else {
        return;
    };
    let sf = w.scale_factor() * SHOWN.get();
    let now = w.inner_size().to_logical::<f64>(sf);
    let (screen_w, screen_h) = screen(px, sf);
    let (fixed_w, fixed_h) = (ui.get_fixed_width() as f64, ui.get_fixed_height() as f64);
    // under a UI scale, the fixed size in pixels at the system's scale is Slint's own resize, not a compositor's cut
    // (Slint rounds it up to whole logical px, + 1 when the pixels would still fall short)
    let slints = |px: u32, fixed: f64| (fixed - 1.5..fixed + 2.5).contains(&(px as f64 / w.scale_factor()));
    if SHOWN.get() != 1.0 && slints(w.inner_size().width, fixed_w) && slints(w.inner_size().height, fixed_h) {
        resize(&ui, fixed_w, fixed_h, sf);
        return;
    }
    // 1 px for the physical rounding
    let side = |now: f64, fixed: f64, screen: f64| (if now + 1.0 < fixed { now } else { fixed }).min(screen);
    let new_w = side(now.width, fixed_w, screen_w);
    let new_h = side(now.height, fixed_h, screen_h);
    if new_w < fixed_w || new_h < fixed_h {
        ui.set_fixed_width(new_w as f32);
        ui.set_fixed_height(new_h as f32);
        // before Slint's own resize, which would come out at the system's scale
        if SHOWN.get() != 1.0 {
            resize(&ui, new_w, new_h, sf);
        }
    }
    // a window manager answering an older request (KDE on Wayland, Windows) gets the fixed size again, once Slint
    // has seen the event in hand
    if resend && (now.width > new_w + 1.0 || now.height > new_h + 1.0) {
        let ui = ui.as_weak();
        slint::Timer::single_shot(std::time::Duration::ZERO, move || {
            if let Some(ui) = ui.upgrade() {
                resize(&ui, new_w, new_h, sf);
            }
        });
    }
}

impl CustomApplicationHandler for Fit {
    // KDE's cut, before Slint's timers undo it. Not while winit has a scale Slint has not seen yet (Hyprland gives
    // it after the first frame): Slint would turn the fixed size to pixels at its old scale
    fn new_events(&mut self, _: &ActiveEventLoop, _: winit::event::StartCause) -> EventResult {
        if let Some(ui) = crate::UI.with_borrow(|u| u.as_ref().and_then(|u| u.upgrade())) {
            show_scale(&ui);
            let sf = ui.window().scale_factor() as f64;
            ui.window().with_winit_window(|w| {
                if (w.scale_factor() * SHOWN.get() - sf).abs() < 0.001 {
                    refit(w, false)
                }
            });
        }
        EventResult::Propagate
    }

    fn window_event(
        &mut self,
        _: &ActiveEventLoop,
        _: winit::window::WindowId,
        winit_window: Option<&winit::window::Window>,
        _: Option<&slint::Window>,
        event: &WindowEvent,
    ) -> EventResult {
        // Slint takes winit's scale after this, without the UI scale: show_scale() puts it back on top
        if matches!(event, WindowEvent::ScaleFactorChanged { .. }) {
            SHOWN.set(1.0);
        }
        if let (WindowEvent::Resized(_) | WindowEvent::ScaleFactorChanged { .. }, Some(w)) = (event, winit_window) {
            refit(w, matches!(event, WindowEvent::Resized(_)));
        }
        EventResult::Propagate
    }
}
