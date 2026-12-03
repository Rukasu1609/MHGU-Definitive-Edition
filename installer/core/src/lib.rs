//! MHGU Definitive Edition Installer without its window: the GitHub releases of the mod (`manifest.json` + zips made
//! by tools/release.py), the install places (emulators, SD cards, folders), the install record kept in each place, the
//! planner (what one set of monsters means for every ticked place), the install itself (download, check, extract,
//! swap) and the installer's own update. The window (installer/gui) and the command line (src/bin/cli.rs) both drive
//! it; nothing here waits on a UI.

pub mod apply;
pub mod i18n;
pub mod manifest;
pub mod modsave;
pub mod places;
pub mod plan;
pub mod record;
pub mod saves;
pub mod selfupdate;
pub mod settings;
pub mod source;
pub mod version;
pub mod zipread;

/// This installer's version (the workspace's).
pub const VERSION: &str = env!("CARGO_PKG_VERSION");
/// The mod's repository: the code and the releases, each with the installer's files and, from 4.0.0 on, the mod's one
/// zip and manifest.json made by tools/release.py (public).
pub const REPO: &str = "Scrimas/MHGU-Definitive-Edition";
/// The first release this installer installs: one zip for the whole mod (manifest schema 3), on REPO. The mod's
/// releases before it were on MHGU-Definitive-Edition-Packages (archived), one zip per package.
pub const FIRST_RELEASE: &str = "4.0.0";
/// The first release whose text has a What's new (REPO's older v1.x releases are the mod's as MH4U Port).
pub const FIRST_NOTES: &str = "2.0.0";
