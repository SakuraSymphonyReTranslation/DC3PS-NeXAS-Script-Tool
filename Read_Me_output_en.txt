===============================================================================
  FUNCTION & OUTPUT GUIDE — NeXAS Script Tool (run_gui.bat / gui.py)
  Game: D.C.III P.S. ~Da Capo III Plus Story~ (Nintendo Switch / Emulator)
  Title ID: 010041601B544000 (Without SwitchRECOMP)
  [Indonesian: Read_Me_output.txt | English: Read_Me_output_en.txt]
===============================================================================

General Notes & Output Path Customization:
- Every input and output path field on each tab is PRE-FILLED with its default
  location (or auto-detected from the game's `romfs` dump beside this repo),
  so everything works out of the box.
- All primary input/output paths on every tab CAN be changed manually (type
  directly or click "Folder...", "File...", "Dir", "CSV...", or "Out...").
- "Additional Output Folders (Extra Copy)" is available on ALL 5 tabs (1..5):
  * Leave it empty if you only want outputs saved to the main/default path.
  * If you specify one or more folders (separated by ';' or via Tambah.../'+'),
    every Extract / Audit / Export / Apply / Build run writes to the default
    destination AND automatically mirrors the generated files to every extra
    folder at once.
  * For RomFS patch outputs (`Config/*.datu8`, `System/*.spm/*.png`,
    `Script/*.binu8`), extra copies are written under `<extra_dir>/romfs/...`
    (or directly under `<extra_dir>/...` if the folder is already named "romfs").

Fixed / Staging Locations (Internal Defaults):
- Tab 4 title staging: `scratch/scenario_title_out/` and `scratch/bgm_title_out/`
  are always updated as internal staging folders so Tab 5 (`Build Patch Lengkap`)
  can bundle them automatically. Rendered PNGs and SPMs are still written to
  your chosen `Target Patch Folder`, `Edited PNG Folder`, `Eden`, and `Extra
  Copy` folders.
- ExeFS Eden sync on Tab 3 (`ExeFS Apply`) and Tab 5 (`--install`): automatically
  copies patched `main` to `%APPDATA%\eden\exefs\010041601B544000\main` (in
  addition to `<ExeFS Output Folder>/main` and any Extra Folders). On Tab 4, the
  `Eden ExeFS (sync)` directory is manually editable via `Dir`.
- Release ZIPs on Tab 5 (`Create Release ZIPs`): all 3 distribution ZIPs
  (`DC3PS_Indo_Patch_Atmosphere_Switch.zip`, `DC3PS_Indo_Patch_Emulators.zip`,
  `DC3PS_Indo_Patch_Ryujinx.zip`) plus `DC3PS_Translation_Patch.zip` are always
  written in the tool root directory, reading from your chosen `Output Patch
  Folder`.


-------------------------------------------------------------------------------
TAB 1: Extract (.binu8 -> .json)
-------------------------------------------------------------------------------
Purpose: Extract dialogue/monologue lines from binary .binu8 scripts to .json.

Path Settings (default -> editable manually):
- Input Script (.binu8) / File : defaults to `romfs/Script` (or auto-detected
                                 from `<dump>/010041601B544000/romfs/Script`;
                                 accepts either a single file or a folder).
- Output Folder (.json)        : defaults to `romfs/Json_New`.
- Additional Output Folders (;): optional extra copies of generated .json files.

Button & Output:
- Gas Extract! (.binu8 -> JSON)
  Output: one .json file per script (skipping `__global.binu8`) containing
  `{"message": "..."}` or `{"name": "...", "message": "..."}` entries in Output
  Folder (plus all Additional Output Folders if provided).


-------------------------------------------------------------------------------
TAB 2: Insert (.json -> .binu8)
-------------------------------------------------------------------------------
Purpose: Re-inject translated .json lines back into binary .binu8 scripts.

Path Settings (default -> editable manually):
- Base Original Folder (.binu8) : defaults to `romfs/Script` (MUST be original).
- Translated JSON Folder (Input): defaults to `romfs/Json_New`.
- Output Folder (.binu8 Mod)    : defaults to `romfs/Script_Mod`.
- Additional Output Folders (;) : optional extra copies of modified .binu8 files.
- WordWrap Length               : defaults to 56 (presets: 56 / 52 / 0).

Button & Output:
- Gas Insert! (JSON -> .binu8)
  Output:
  1. Modified .binu8 files in Output Folder (default: `romfs/Script_Mod`) plus
     copies to Additional Output Folders if specified.
  2. Automatically copies `romfs/Custom Config/system.datu8` (DC3PS Latin font
     config) to `<parent of Output Folder>/Config/system.datu8` if available.


-------------------------------------------------------------------------------
TAB 3: UI Translation
-------------------------------------------------------------------------------
Purpose: Extract and rebuild UI Config (.datu8), UI layout (.spm), UI text
textures (.png), and internal ExeFS (`main`) messages.

Path Settings (default -> editable manually):
- Source romfs Folder          : auto-detected dump `romfs` (`/System`, `/Config`).
- Target Patch Folder          : defaults to `DC3PS_Indo_Patch`.
- Extract/Audit Output Folder  : defaults to `scratch`.
- PNG Export Work Folder       : defaults to `png_work` (exports into `/src`).
- Config/SPM Translation CSV   : choose one or multiple .csv files.
- Edited PNG Folder            : defaults to `png_work/edited`.
- ExeFS Source main / Dump Dir : defaults to `scratch/exefs_dump` (Dir or File).
- ExeFS CSV                    : defaults to `scratch/exefs_messages.csv`.
- ExeFS Output Folder          : defaults to `scratch/exefs_patch`.
- Additional Output Folders (;): optional extra copies for all Tab 3 actions.

Button Functions & Outputs:
1. Extract UI (SPM+Config -> CSV)
   Reads `<Source romfs>/System/*.spm` and `<Source romfs>/Config/*.datu8`
   (automatically skips `Config/system.datu8` special DC3PS font table).
   Output in `<Extract/Audit Output Folder>` (+ Additional Folders if set):
   - `ui_strings_spm.csv`     (unique UI strings from .spm files)
   - `ui_strings_config.csv`  (strings from .datu8 per file/row/column)

2. Audit PNG (JP text candidates)
   Scans `<Source romfs>/System/*.png` using UI filename heuristics.
   Output in `<Extract/Audit Output Folder>` (+ Additional Folders if set):
   - `png_text_audit.csv`
   - `png_text_audit.html`    (visual review gallery for browser inspection)

3. Export PNG (to work/src)
   Copies candidate PNGs from `<Source romfs>/System` to `<PNG Export Work>/src`
   (plus Additional Folders if set), and writes `BACA_SAYA.txt`.

4. Apply Config (CSV -> .datu8)
   Applies the `indonesian_translation` column from selected CSVs onto original
   .datu8 files in `<Source romfs>/Config` (skipping `system.datu8`).
   Output: `<Target Patch Folder>/romfs/Config/*.datu8` (+ Extra/romfs/Config).

5. Apply SPM (CSV -> .spm)
   Applies CSV translations onto original .spm files in `<Source romfs>/System`
   (automatically handling UTF-8 vs Shift-JIS per file).
   Output: `<Target Patch Folder>/romfs/System/*.spm` (+ Extra/romfs/System).

6. Pack PNG (edited -> patch)
   Validates dimensions & converts PNG color formats from `<Edited PNG Folder>`
   to match original IHDR headers automatically.
   Output: `<Target Patch Folder>/romfs/System/*.png` (+ Extra/romfs/System).

7. Scan ExeFS (info messages)
   Decompresses NSO `main` (if LZ4-compressed) and logs matching CSV offsets in
   the Execution Log without modifying `main`.

8. Discover ExeFS (auto-fill CSV)
   Scans the `main` dump for new Japanese message strings, appends them (with
   blank translation) to the ExeFS CSV, writes `exefs_messages_BACA_SAYA.txt` in
   the CSV folder, and copies the CSV to Additional Folders if set.

9. ExeFS Apply (CSV -> main)
   Patches strings within safe byte limits (space-padded) into an uncompressed
   NSO `main` while preserving the original `build_id`.
   Output: `<ExeFS Output Folder>/main`, automatically copied to
   `%APPDATA%\eden\exefs\010041601B544000\main` if Eden exists, plus copied to
   Additional Output Folders if set.


-------------------------------------------------------------------------------
TAB 4: Scenario & Notifikasi
-------------------------------------------------------------------------------
Purpose: Manage all 4 DC3PS title & notification sources in one place:
  - Scenario Mode titles (`System/replaytitle1..4.png` + `replaytitle.spm`)
  - Music / BGM Mode titles (`bgmname`, `playbgmname`, `bgmtitle` `.png` + `.spm`)
  - Red error & green info notifications in system scripts (`.binu8`)
  - Bottom-left green toasts & system errors in ExeFS (`main`)

Path Settings (default -> editable manually):
- Source romfs Folder          : auto-detected dump `romfs`.
- Target Patch Folder          : defaults to `DC3PS_Indo_Patch`.
- Sync Eden RomFS (checkbox)   : defaults to `%APPDATA%\eden\load\010041601B544000\romfs\romfs`
                                 (editable manually via Dir).
- Eden ExeFS (sync)            : defaults to `%APPDATA%\eden\exefs\010041601B544000`
                                 (editable manually via Dir).
- Extra Copies (;)             : optional extra mirror folders.
- Scenario Titles CSV          : defaults to `scratch/scenario_titles.csv`.
- Music / BGM Titles CSV       : defaults to `scratch/bgm_titles.csv`.
- System Notifications CSV     : defaults to `scratch/system_notifications.csv`.
- Script_Mod Output Folder     : defaults to `romfs/Script_Mod`.
- ExeFS Source / CSV / Output  : defaults to `scratch/exefs_dump`,
                                 `scratch/exefs_messages.csv`,
                                 `scratch/exefs_patch`.

Button Functions & Outputs:
1. Extract Judul -> CSV
   Extracts all 443 scenario titles from `event.datu8` + `replaytitle.spm`
   (auto-filling existing event translations without overwriting manual edits).
   Output: `<Scenario Titles CSV>` (+ Extra Copies if set).

2. Build PNG & SPM
   Re-renders all 443 scenario titles using DC3PS styling (solid BLACK text with
   a 2px WHITE outline) onto `replaytitle1..4.png` with automatic font shrinking,
   and updates sprite rects/bounding boxes in `replaytitle.spm` (`SPM VER-2.02`).
   Output:
   - Tab 5 `Edited PNG Folder` (default: `png_work/edited/replaytitle1..4.png`)
   - `scratch/scenario_title_out/` (internal staging for Tab 5)
   - `<Target Patch Folder>/romfs/System/replaytitle1..4.png & replaytitle.spm`
   - (+ Eden RomFS & Extra Copies if enabled)

3. Extract BGM -> CSV & Build BGM PNG+SPM
   - `Extract BGM -> CSV` exports all 64 Music Mode tracks from `bgm.datu8` +
     `musicmode.datu8` into `<Music / BGM Titles CSV>` (+ Extra Copies if set).
   - `Build BGM PNG+SPM` renders all 64 track titles in original DC3PS style:
     * `bgmname_0001..0003.png` (list bar) & `playbgmname_0001..0003.png`
       (clean blue active bar): solid WHITE text + 2px BLACK outline.
     * `bgmtitle_0001..0003.png` (bottom player slot 225x40): solid WHITE text +
       1px BLACK outline.
     Outputs: `Edited PNG Folder` (`png_work/edited/`), `scratch/bgm_title_out/`
     (staging), `<Patch>/romfs/System/`, (+ Eden & Extra Copies if enabled).

4. Extract Notif -> CSV
   Extracts strings from the 4 non-story system scripts (`replaymode.binu8`,
   `eventmode.binu8`, `title.binu8`, `system.binu8`) with category labels
   (`Notif Merah (Error)` / `Notif Hijau (Pojok Kiri Bawah)` / `Menu / Pesan Sistem`).
   Output: `<System Notifications CSV>` (+ Extra Copies if set).

5. Apply -> .binu8
   Writes CSV edits back into those 4 system scripts without touching story
   dialogue scripts.
   Output:
   - `<Script_Mod Output Folder>/<file>.binu8`
   - `<Target Patch Folder>/romfs/Script/<file>.binu8`
   - (+ Eden RomFS & Extra Copies if enabled)

6. Extract/Scan ExeFS
   Discovers new info/error strings into `<ExeFS CSV>`, writes
   `exefs_messages_BACA_SAYA.txt` in the CSV folder (+ Extra Copies if set).

7. Apply ExeFS -> main
   Patches `main` to `<ExeFS Output Folder>/main` (+ copies to Eden ExeFS and
   Extra Copies if enabled).

8. Buka CSV
   Opens the selected CSV file in Windows' default editor.

9. Gabungkan Semua -> Build Patch Utuh!
   Switches straight to Tab 5 (`Build Patch Lengkap`).


-------------------------------------------------------------------------------
TAB 5: Build Patch Lengkap (Full Patch Builder)
-------------------------------------------------------------------------------
Purpose: Combine all translated components into one unified LayeredFS patch
folder (+ optional release ZIP archives & emulator auto-install).

Path Settings (default -> editable manually):
- Output Patch Folder          : defaults to `DC3PS_Indo_Patch`.
- Script Mod Folder (.binu8)   : defaults to `romfs/Script_Mod`.
- Component Checkboxes         : `script`, `ui-config`, `ui-spm`, `ui-png`,
                                 `video`, `exefs`.
- Config Translation CSV       : auto-prefers `scratch/ui_strings_config_id.csv`
                                 or `scratch/ui_strings_config.csv`.
- SPM Translation CSV          : auto-prefers `scratch/ui_strings_spm_id.csv`
                                 or `scratch/ui_strings_spm.csv`.
- Edited PNG Folder            : defaults to `png_work/edited`.
- OP Lyrics Video              : blank = auto-detects `romfs_mod/Movie/dc3ps_op.mp4`
                                 or `romfs/Movie/dc3ps_op.mp4`.
- ExeFS main / dump            : defaults to `scratch/exefs_dump` (File or Dir).
- ExeFS Messages CSV           : defaults to `scratch/exefs_messages.csv`.
- ExeFS Output main Folder     : defaults to `scratch/exefs_patch`.
- Custom Emulator Install Dir  : optional `--install` override (blank = auto
                                 `%APPDATA%\eden\load\010041601B544000\romfs\romfs`
                                 or `...\Da Capo III Plus Story Patch\romfs`).
- Extra Output Folders (;)     : optional extra folders to mirror built `romfs`.

Post-Build Options:
- Create Release ZIPs          : runs `build_release_packages.py` against
                                 `<Output Patch Folder>/romfs` and writes
                                 `DC3PS_Indo_Patch_Atmosphere_Switch.zip`,
                                 `DC3PS_Indo_Patch_Emulators.zip`,
                                 `DC3PS_Indo_Patch_Ryujinx.zip`, and
                                 `DC3PS_Translation_Patch.zip` in the tool root
                                 (ExeFS `main` is NEVER included in release ZIPs).
- Auto-Install to Emulator     : copies `romfs` patch to Eden (or Custom Dir)
                                 and patched `main` to
                                 `%APPDATA%\eden\exefs\010041601B544000\main`.

Button & Output:
- Gas Build Patch Lengkap!
  Main outputs in `<Output Patch Folder>/romfs/`:
  - `Script/*.binu8`          (story scripts & system notifications)
  - `Config/system.datu8`     (custom font) + translated `*.datu8` configs
  - `System/*.spm`            (UI layouts + `replaytitle`, `bgmname`, `bgmtitle`,
                              `playbgmname` from Tab 4 staging)
  - `System/*.png`            (UI textures & rendered title PNGs)
  - `Movie/dc3ps_op.mp4`      (subtitled OP video if present)
  - `<ExeFS Output>/main`     (patched NSO `main` if dump `main` is present)
===============================================================================
