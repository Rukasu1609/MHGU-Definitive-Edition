# MHGU Definitive Edition Installer and the release packages

The MHGU Definitive Edition Installer (`installer/`, Rust + Slint Fluent like MHGU_Editor) installs the mod from the
GitHub releases of this repository (4.0.0 on; 2.0.0 to 3.1.1 were on
[MHGU-Definitive-Edition-Packages](https://github.com/Scrimas/MHGU-Definitive-Edition-Packages)): the whole mod (every package of the release), into several places at once, updated to the newest release, checked
and repaired, removed again, with the saves of those places migrated. Code map in `installer/README.md`.

## Releases (tools/release.py)

- A release (tag `v<core version>` = the installer's version) is one zip,
  `Zip-MHGU-Definitive-Edition-<release>-all-in-one.zip` (4.0.3 on; 4.0.0 to 4.0.2 without `Zip-`; 2.0.0 to 3.1.1:
  `core-<v>.zip`, `<monster>-<v>.zip`, `map-<map>-<v>.zip`, one per package), with `Zip-icons-<release>.zip` (4.0.2
  and before: `icons-<release>.zip`; one 72 x 72 PNG per monster, the 4U icon at 2x,
  and each map's minimap: release asset only, never in git), `manifest.json`, `mod.json` and NOTES.md as its text. The zip
  extracts into one `MHGU Definitive Edition` folder, by hand as by the installer.
- `mod.json` (schema 4 on): the manifest of the dreamSort mod manager (github.com/RTHKKona/dreamSort, MANIFEST.md),
  a core file at the mod folder's root beside `romfs/` (on an SD card in the data folder, `contents/<title>` being
  every mod's), and a release file of its own. Its `id` never changes; its `version` is the release (`release.py
  publish` refuses one that is not). Past GitHub's 2 GiB per release
  file it comes in parts, `...-all-in-one.part1.zip`, `.part2.zip`... (tools/release.py write_all_in_one: sorted
  members, a new part before the next file could pass the limit): each a whole zip of whole files, not split volumes,
  so every part extracts on its own, by any unzip tool, into the same folder.
- Update zips (4.0.3 on), `Zip-update-<from>-to-<release>-installer-only.zip`, for the installer alone: the files whose
  path and sha256 the release `<from>` did not have, one zip per `<from>`: the newest release tag before this one, the
  newest X.Y.0 and the newest X.0.0, each once; X.Y.0 and X.0.0 from 4.0.3 on, so 4.1.0 and 5.0.0 are the first
  (tools/release.py update_bases, write_updates; the release's text warns against extracting one by hand). One past
  2 GiB is left out.
- The HD textures, `Zip-MHGU-Definitive-Edition-HD-<release>.zip` (`release.py package --hd`): its own mod folder,
  `MHGU Definitive Edition HD`, for players who extract by hand. The manifest's `hd` (its zip, and a package of kind
  `hd` with its files) lets the installer put the same files into the mod's folder, as one more package: no path of
  theirs is the mod's (`_hd` names). It is outside `packages`, so that installers before it ignore the pack instead of
  looking for its files in the release's zips; they take it out of a place that holds it. A release without `hd` would
  take it out everywhere: `release.py package` refuses to run without the pack.
- `manifest.json` schema 4 (`installer/core/src/manifest.rs`; 4: the core's `mod.json`, a path older installers refuse): the release, `prerelease`, `installer_min`, its zip
  or its parts (`zips`: name, size, sha256 each), its update zips (`updates`: the same, with `files`, their paths;
  installers before 4.0.3 ignore them), every package (name, kind core / monster / map, title, subtitle, version, `since`
  (the release that first shipped it: what is new to a place), requires, every file with size and sha256 (the
  installer extracts a package's files from whichever zip holds them); a monster's entries and icon, a map's folder; from 2.1.0 `titles`, `class` and `with`: its name,
  GU's class name and the package's other monsters per installer language, as the game shows them (data file NAME,
  GU's monsterName; a map: its quest-board name, 4U's mapName and lang/zh_*.toml [maps]), English where one is
  missing; older installers show `title` and the English `subtitle`), `warnings_i18n` (the warnings per language;
  core.toml `warnings` entries are strings or {en = ..., fr = ...} tables), `migrations` (migrations.toml), `cleaning` (per
  monster package: its item ranges, armor series and weapons), `warnings`. A newer schema asks for a newer installer.
- Pre-releases: `release.py package --pre N` = `<core>-pre.N`, published as a GitHub pre-release; the installer offers
  them only when its Settings switch is on (with a warning). A release is published marked Latest.
- One repository (4.0.0 on): a release of **MHGU-Definitive-Edition** holds the installer's .exe and AppImage for
  x86_64 and arm64 (2.1.0, issue #34) and checksums (drafted by .github/workflows/installer.yml on the tag
  `v<version>`) and the mod's zip, icons and manifest (`release.py publish` adds them to the draft with NOTES.md
  as its whole text: What's new, monsters and quests, install, tips; title "MHGU Definitive Edition <version>"); the
  maintainer publishes it (Latest). The installer tells its own files and the mod's by their names; one
  release-list call per start (no `releases/latest`). 2.0.0 to 3.1.1 kept the mod's zips on
  **MHGU-Definitive-Edition-Packages** (archived at 4.0.0), so that the list of monster releases did not bury the
  installer; installers up to 3.1.1 read them there and find their own update here. Its older `v1.x` releases are
  the mod's from before 2.0.0 (MH4U Port).
- The installer installs 4.0.0 and later (no rollback, so nothing is lost); the texts of the releases from 2.0.0 on
  give What's new.

## Packages

- **core** always comes along, and so do the shared packages (`shared/<game>/<name>/`, kind "utility": frenzy, the
  Apex Deviants, the Palico gear) with what they require. The window installs every package of the release;
  `mhgu-de-cli --monsters` still installs a choice of **monsters** and bundles. **maps** (`maps/<game>/<map>/`, core
  2.0.0): a ported arena, required by the monsters fought there (`requires` in their package.toml). A required map
  comes with the first package that needs it and leaves with the last.
  The core counts a monster whose map's stage arc is missing as not installed (module/port.c port_installed).
- A place on an older release has everything it keeps moved to the newest release (a package whose version and files
  are unchanged is not extracted again). A package whose files went missing is repaired.

## Install places (installer/core/src/places.rs)

| Place | Found at | Mod folder |
|---|---|---|
| Ryujinx | `<config>/Ryujinx` (Linux ~/.config, Windows %APPDATA%), its Flatpaks; a portable one as a picked folder (its `portable/` folder) | `mods/contents/0100770008dd8000/MHGU Definitive Edition` |
| yuzu family (yuzu, suyu, sudachi, citron, eden, torzu) | `<data>/<name>` (Linux ~/.local/share, Windows %APPDATA%), Flatpaks `~/.var/app/*/data/<name>`; a portable one as a picked folder (its `user/` folder) | `<load>/0100770008DD8000/MHGU Definitive Edition` (load = qt-config.ini's when not the default, else `<data>/load`) |
| MHGU PC Recomp | Linux: `<data>/MHGURecomp` (its player folder); a picked folder holding `mhgurecomp(.exe)` | `mods/MHGU Definitive Edition` ($MHGU_MODS_DIR when set) |
| Atmosphère SD card | mounted cards holding `atmosphere/` | `atmosphere/contents/0100770008DD8000/{exefs,romfs}`, the IPS in `atmosphere/exefs_patches/MHGU Definitive Edition/` |
| Folder | a picked folder | `<folder>/MHGU Definitive Edition` |

The recomp loads a new mod folder enabled unless mods/load_order.txt marks it `# off:` (morerokk/MHGURecomp
`runtime/mods.c`).

- **Install record** `mhgu-de-install.json` (in the mod folder; SD card: `contents/<title>/`): the release, each
  package's version and files with sha256. A mod folder without one was extracted by hand (or by install.sh): it is
  replaced (removed, installed fresh) after the review says so; on an SD card only the mod's paths are removed.
- **The name before 2.0.0**: a v1.x release extracted by hand left a `MH4U Port` folder beside the current one (SD card:
  `romfs/nativeNX/mh4uport` and `exefs_patches/MH4U Port`; its exefs files have the current names and are replaced). The
  emulator would load both, so it counts as a hand install and is removed after the install worked, or by a removal
  (places.rs `legacy`); the review says so.
- **HD textures**: one box for every ticked place (`hd_textures` in the settings, on by default), shown when the
  release has them. Ticked, the pack is one more package of the plan (plan.rs), its zip downloaded only for files the
  places lack; unticked, it leaves with the next Update. A `MHGU Definitive Edition HD` folder extracted by hand is
  removed once the installer's copy is in (apply.rs plan_for), after the review says so. The game shows them only
  while an HD texture mod is installed (module/hd.c): the installer does not check for one.
- **Install**: a file a place holds already (its record's path with the same sha256) stays; the others come from a
  zip: the smallest update zip when it holds all those of the ticked places, else the release's zips (these when they
  are in the cache already; apply.rs zips_for), downloaded into the cache and checked (size, sha256), read from disk
  (hundreds of MB); every extracted file checked against the manifest, a zip member no package lists refused (no path
  can leave the mod folder). Mod-folder places: the new
  `MHGU Definitive Edition` is built beside the old one (the files it holds hard-linked or copied) and swapped in by
  rename, so a place is never half installed. SD cards: the mod's old files that change or leave deleted, the new ones
  written, the record last; other mods in `contents/<title>` stay.

## Saves (installer/core/src/saves.rs)

- Found per place: Ryujinx `bis/user/save/<id>/0/system`, the yuzu family's
  `nand/user/save/0000000000000000/<user>/0100770008DD8000/system`, the recomp's save folder (`SaveLocation` of
  mhgurecomp.ini, else %APPDATA%\MHGURecomp\save / ~/.local/share/MHGURecomp/save), on an SD card the newest JKSV /
  Checkpoint backup of MHGU, migrated into a NEW backup folder beside it (restored with JKSV by the player). Every
  character of every save found is handled; the game must be closed (running emulators are checked).
- Parser: MHGU_Editor's save container, item stores, equipment box and all-copies write, vendored in
  `installer/vendor/mhgu-save` (`installer/tools/vendor_save.py`; no local edits; the editor's GU tables are not taken).
- **Migrations** (only when a shipped ID really has to move; shipped IDs never move): steps in `migrations.toml` (item,
  decoration, armor series, weapon remaps), copied into the manifest; applied to the box, pouch, loadouts, items
  obtained (GU's map and the core's bits of IDs 3008..), the equipment box (pieces, decorations, layered looks) and the
  My Sets' decoration copies. Quest and save-slot remaps are not done by installer 2.0: a step with them blocks the
  migration. `release.py check` refuses a release whose allocations moved a shipped ID since the last tag without a
  step of this release.
- **Migration level**: the MH4S store's version-2 header word at +12 (notes/save-store.md), the last step applied to
  the character. Core 2.0.0 reads version 1 and 2 and turns version 1 into 2 at load. A store that is neither (another
  tool's data, a newer format) makes the save one that cannot be migrated.
- **A save that cannot be migrated** (unreadable, another tool's data, migrated by a newer release, a step this
  installer cannot apply): the first press of the button shows a warning that can only be closed; the next press
  ("Install anyway") installs without that save, which stays as it is.
- **Cleaning on removal** (`mhgu-de-cli --clean`: the window installs the whole mod, so no monster leaves a place; the monsters' data
  files stay installed with the core, only their models leave): Unequip only (preselected: worn pieces taken off, a
  worn weapon swapped for another of the box since a hunter always holds one, My Sets entries cleared; nothing
  deleted) / Remove the worn pieces (data loss) / Remove all their items, decorations and gear (data loss) / leave the
  saves. Layered looks of their armor go back to the own look in every mode.
- **The mod's own save files** (installer 2.1.0, manifest schema 2 `save_format`, core 3.0.0; notes/mod-save-format.md,
  `installer/core/src/modsave.rs`, the same split and merge as the core's): each character is read as the game sees
  it, GU's slot with its `mhgu_de_<slot>.bin` merged in, and everything above (levels, steps, cleaning, the removal
  popup's counts) works on that view. What changed, and a character whose GU bytes still hold the mod's things (a
  save from before 3.0.0, a "full" one, a restored backup), is written split into every copy: the mod's files first,
  then GU's (put back if GU's write fails). A character with nothing to do keeps both files. A damaged mod file, or
  one of a newer release, makes the save one that cannot be migrated. A release without `save_format` (before 3.0.0)
  keeps installer 2.0's behaviour: GU's file only. At removal the mod's files stay (the save is vanilla already).
- **The equipment pair** (the 4000-entry Equipment Box; notes/mod-save-format.md "The equipment pair"): each
  character's `mhgu_de_<slot>_eq0.bin` / `_eq1.bin` is read as the game reads it (`eq_pick` on GU's slot as on disk)
  and merged into the view after the mod's file, so levels, steps, cleaning and the removal counts reach entries
  2000..3999. A character written gets the pair's split first: its new file goes to the file not taken (never the
  taken one) when changed or a leftover, at 96 KiB, into every copy before the mod's file and GU's. A pair file that
  may be the named one and can't be read blocks the save. A Switch's save (an SD card's JKSV / Checkpoint backup) has
  no pair: nothing of it is read or written. At removal the pair stays (GU's slot only holds valid indexes; the pieces
  past 1999 come back with the mod). The release that ships the 4000-entry box sets `INSTALLER_MIN`
  (tools/release.py) to its own version: older installers miss entries 2000.. in their steps and cleaning.
- **Backups**: before any write, every copy of the save (Ryujinx `0/` `1/`, `system` and `system_backup`, the mod's
  `mhgu_de_<slot>.bin` and `mhgu_de_<slot>_eq0.bin` / `_eq1.bin`) is copied into
  `<data>/mhgu-de-installer/save-backups/<save>-<hash>/<time>-<release>/` (not beside the save: there it would sit
  inside the emulator's save file system). Never deleted by the installer.

## The window and the rest

- The window, 1066 x 600 logical px (`installer/gui/ui/app.slint`), cut to a small or scaled screen (`src/fit.rs`).
  Left, the release: its version, date and size, its monsters and maps as icon grids (a monster shows the maps it is
  fought in and its quests by rank, a map its minimap, the monsters fought there and its Harvest Tours' ranks: the
  manifest's `quests` and the icons zip, from the releases after 3.1.1), and What's new (the `## What's new` section of each release's text).
  A dot marks what came since the newest release among the ticked places, as the window first saw them (an empty
  place counts as none), so the dots stay after the install; with no such place, since the release before the latest
  (a package's manifest `since` against that release).
  Right, the install places: what the release does to each (install, update, repair, replace a copy extracted by
  hand; a newer release or an unreadable record is left alone), a ⋯ menu (verify the files, open the folder, remove
  the mod, forget an added folder), InfoBars (installer update, offline, the "everything comes together" notice,
  results), and one button that says what it does to the ticked places, or verifies their files when all are up to
  date; it waits while the game runs. Beside it, the HD textures' box (hidden while a job runs). A dialog only when
  more than the mod's files change (saves, a copy extracted by hand, the old folder, a pre-release, the release's warnings); "Ready to hunt!" after a first install.
- Verify: each file of the install record checked (size, sha256), one file per core at a time; the damaged packages are
  repaired from the release.
- Settings: installer updates at start, pre-releases (with a warning), language, UI scale (90 to 150 %, times the
  system's), the save backups folder.
- Report a problem: the repository's bug report form (`.github/ISSUE_TEMPLATE/bug_report.yml`, read from GitHub at
  each opening, else the copy built in), its fields shown in the dialog and filled where the window knows (the release,
  how it was installed, where the game runs; `tools/release.py` adds each release to the form's list), the details (installer, system, release, places, the last error) put in its `log`
  field, then GitHub's new-issue page opened with every field filled. The game's newest log (Ryujinx `Logs/`, yuzu
  `log/`, the recomp's `log.txt`) is zipped into the Downloads folder for the player to attach. The system account's
  name is left out of both (`src/report.rs` scrub).
- Self-update: the newest installer release of MHGU-Definitive-Edition with its `SHA256SUMS-<v>`, checked at start
  (Settings switch), the file of the running one's system and processor (`selfupdate.rs` SUFFIX: an x86_64 .exe run
  by Windows on ARM's emulation stays x86_64), downloaded beside the running file and swapped in (Windows: the old .exe renamed aside, deleted
  at the next start; Linux: $APPIMAGE replaced), then restarted. Checksums catch a broken download, not a forged
  release.
- The system's menu (`installer/gui/src/desktop.rs`, MHGU_Editor's desktop.rs for Linux): at each start the AppImage
  writes `~/.local/share/applications/mhgu-de-installer.desktop` and its icon (on NixOS with nix-ld, through a
  launcher that skips appimage-run's sandbox), the release .exe a Start Menu shortcut; the newest version keeps the
  entry, an older copy takes it only when the file it names is gone. A self-update points the entry at the new file
  before the restart. `TryExec` hides a Linux entry whose AppImage is deleted; a Windows shortcut to a deleted .exe
  stays until another copy starts. CI's Windows job checks the shortcut after the snapshot run.
- Fonts (`installer/gui/src/fonts.rs`): on Linux, Slint finds fonts through fontconfig, loaded at start (fontique's
  `fontconfig-dlopen`, as winit loads Wayland and xkbcommon): the AppImages need no libfontconfig. A system without
  fontconfig would show no text, and a fontconfig without fonts would stop the window from opening (fontique 0.11
  unwraps fontconfig's empty match). There the window takes the AppImage's own fonts (`usr/share/mhgu-de-installer/
  fonts`: Inter, Noto Sans Symbols for the gear, Noto Sans SC and TC, the window's Chinese first) through
  `SLINT_FONT_PATH`, plus `FONTCONFIG_FILE` (their `fonts.conf`) when fontconfig has none. `installer/packaging/
  fonts.py` cuts the fonts at each AppImage build to the characters the installer shows (about 500 KB), so a new
  translation needs nothing; a character no source font has stops the build. Windows always has its own fonts
  (DirectWrite).
- Settings and the download cache: `<config>/mhgu-de-installer/settings.json`, `<cache>/mhgu-de-installer/<release>/`;
  after each install only the installed release's zips stay (they serve another place later), older releases'
  folders are deleted.
- Languages: MHGU_Editor's set (en, fr, de, es, it, zh_TW, zh_CN), gettext catalogs in `installer/gui/lang/`
  (`installer/tools/i18n.py`); English now, the other catalogs empty.
- Tests: core unit tests (synthetic saves: zeros with valid slot pointers, no game data), `installer/tests/cli_test.py`
  (a fake release of dummy files into every kind of place), CI on Linux and Windows; each Windows .exe (x86_64 and
  arm64) is started on its runner and draws its window (MHGU_DE_SNAPSHOT), each AppImage gives its `--version` on
  Linux x86_64 and aarch64 and draws its window under Xvfb three times: with the system's fonts, with an empty
  fontconfig (in Chinese), and with libfontconfig hidden (its own fonts both times). Windows and ARM are tested by CI
  only.

## Not yet verified

- An emulator that does not ignore the record file in the mod folder (it would then move beside the folder).
- Newer Ryujinx keeps a per-mod on / off state: a freshly added folder must load without Manage Mods.
- MHGU PC Recomp, Atmosphère on hardware (subsdk1 + exefs_patches IPS), Eden.
- The .exe is not code-signed: SmartScreen warns (More info -> Run anyway), as for the editor.
