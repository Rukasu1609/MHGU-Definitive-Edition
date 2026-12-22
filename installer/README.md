# MHGU Definitive Edition Installer

The app players use to install the mod: it reads the GitHub releases of MHGU-Definitive-Edition (`manifest.json` +
the all-in-one zip that `tools/release.py` makes, from 4.0.0 on, or its parts past GitHub's 2 GiB per file; for an
update, the smallest update zip that holds every file the places lack) and
installs the whole mod (every package of the release) into the places the player ticks: Ryujinx, the yuzu family, MHGU
PC Recomp, an Atmosphère SD card or any folder. It updates them to the newest release, adds its HD textures while their
box is ticked, checks their files against the install record and repairs them, removes the mod (the `MH4U Port` folder
of the releases before 2.0.0 too), opens a bug report on GitHub, and updates itself from the same releases. Rust +
Slint (Fluent), like MHGU_Editor.

| Path | What |
|---|---|
| `core/` | everything without a window: `manifest.rs` (schema 4), `source.rs` (GitHub or a local folder), `places.rs`, `record.rs` (`mhgu-de-install.json`), `plan.rs`, `apply.rs` (download, check, extract, swap), `zipread.rs`, `selfupdate.rs`, `settings.rs`; `src/bin/cli.rs` = `mhgu-de-cli` |
| `gui/` | the window: `ui/app.slint` (its icons in `assets/icons/`), `src/main.rs`, `src/report.rs` (Report a problem: the repository's bug report form, the game's log zipped), `src/i18n.rs`, `src/desktop.rs` (the menu entry / Start Menu shortcut), `src/fonts.rs` (the AppImage's own fonts when the system has none), `src/fit.rs` (the window cut to a small or scaled screen, the UI scale), `lang/` (gettext catalogs) |
| `tools/i18n.py` | keeps `gui/lang/` in step with the strings (`@tr` in .slint, `tr` / `trf` / `trn` in Rust) |
| `tools/window_matrix.py` | the window on small and scaled screens under headless KWin (Wayland, X11), Hyprland, sway, GNOME and Wine (Linux): where it goes, whether it fits and floats |
| `tests/cli_test.py` | end to end: a fake release of dummy files installed into every kind of place by `mhgu-de-cli` |
| `packaging/build.py` | the release files, each for x86_64 and arm64: `.exe` (mingw-w64; llvm-mingw for arm64), `.AppImage` (zig, glibc 2.28, with its fallback fonts), `SHA256SUMS-<v>` |
| `packaging/fonts.py` | the AppImages' fallback fonts, cut at each build to the characters the installer shows: Inter, Noto Sans Symbols, Noto Sans SC and TC (`build.py` runs it; needs fontTools) |

```sh
cargo test --manifest-path installer/Cargo.toml --workspace
cargo build --manifest-path installer/Cargo.toml -p mhgu-de-core --bin mhgu-de-cli && python3 installer/tests/cli_test.py
cargo run --manifest-path installer/Cargo.toml -p mhgu-de-installer
```

Environment variables (tests, offline use): `MHGU_DE_RELEASES=<folder>` (the mod's releases: a `releases.json` in the
GitHub API's shape, download URLs relative to it), `MHGU_DE_INSTALLER_RELEASES=<folder>` (the installer's, the same
way), `MHGU_DE_CACHE`, `MHGU_DE_CONFIG`, `MHGU_DE_SNAPSHOT=<png>` (draw the window into a file and quit;
`MHGU_DE_SNAPSHOT_OPEN=confirm|settings|report` opens that dialog first, `notes|maps` that tab).

Releases: one release holds the installer and the mod, with one version (CONTRIBUTING.md, Releases): `version` in
`installer/Cargo.toml` = the release's, then the tag `v<version>`: `.github/workflows/installer.yml` builds the four
files, starts each on its system (Windows and Linux, x86_64 and ARM) and drafts "MHGU Definitive Edition <version>" on
this repository; `tools/release.py publish` adds the mod's zip (or its parts), icons and `manifest.json` and gives the draft its text
(NOTES.md); the maintainer publishes the draft (it becomes Latest). Installers up to 3.1.1 read the mod from
MHGU-Definitive-Edition-Packages: they find their own update here, and install 3.1.1 at most until updated.
