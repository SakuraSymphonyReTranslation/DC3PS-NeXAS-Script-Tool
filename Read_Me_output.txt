===============================================================================
  PANDUAN FUNGSI & OUTPUT — NeXAS Script Tool (run_gui.bat / gui.py)
  Game: D.C.III P.S. ~Da Capo III Plus Story~ (Nintendo Switch / Emulator)
  Title ID: 010041601B544000 (Tanpa project SwitchRECOMP)
  [Bahasa Indonesia: Read_Me_output.txt | English: Read_Me_output_en.txt]
===============================================================================

Catatan Umum & Pengaturan Lokasi Output:
- Semua kolom lokasi (input & output) di setiap tab SUDAH terisi jalur default
  (atau otomatis terdeteksi dari dump `romfs` game di atas repo ini),
  sehingga bisa langsung dipakai tanpa mengubah apa pun.
- Semua lokasi utama di setiap tab BISA diubah manual (ketik langsung atau
  klik tombol "Folder...", "File...", "Dir", "CSV...", "Out...").
- Fitur "Folder Output Tambahan (Salin Ekstra)" tersedia di SEMUA tab (1 s/d 5):
  * Kosongkan bila hanya ingin output di folder default/utama saja.
  * Bila diisi satu atau beberapa folder tujuan lain (pisahkan dengan ';' atau
    klik tombol "Tambah..." / '+'), setiap proses Extract / Audit / Export /
    Apply / Build tetap menulis ke lokasi utama DAN otomatis menyalin hasil
    yang sama ke seluruh folder tambahan tersebut sekaligus.
  * Khusus file patch RomFS (Config/*.datu8, System/*.spm/*.png, Script/*.binu8),
    salinan ekstra ditempatkan di <folder_ekstra>/romfs/... (atau langsung
    <folder_ekstra>/... bila nama foldernya memang sudah "romfs").

Daftar Lokasi yang Tetap Bersifat Default/Tetap (Internal/Staging):
- Tab 4 staging judul: `scratch/scenario_title_out/` dan `scratch/bgm_title_out/`
  selalu ditulis sebagai area staging agar Tab 5 (`Build Patch Lengkap`) bisa
  menemukannya otomatis saat mengemas patch utuh. Selain itu, hasil PNG & SPM
  tetap ditulis ke `Folder Patch Tujuan`, `Folder PNG Hasil Edit`, `Eden`, dan
  `Salinan Ekstra` sesuai pengaturanmu.
- ExeFS Sync pada Tab 3 (`ExeFS Apply`) dan Tab 5 (`--install`): otomatis
  menyalin ke `%APPDATA%\eden\exefs\010041601B544000\main` (di samping
  `ExeFS Output Folder main` dan `Folder Output Tambahan` bila diisi). Di Tab 4,
  tujuan `Eden ExeFS (sync)` bisa diubah manual melalui tombol `Dir`.
- File ZIP Rilis pada Tab 5 (`Buat paket ZIP rilis`): ketiga paket ZIP
  (`DC3PS_Indo_Patch_Atmosphere_Switch.zip`, `DC3PS_Indo_Patch_Emulators.zip`,
  `DC3PS_Indo_Patch_Ryujinx.zip`) dan `DC3PS_Translation_Patch.zip` selalu
  dibuat di folder utama tool ini (dengan membaca sumber dari `Folder Patch
  Output` yang kamu pilih).


-------------------------------------------------------------------------------
TAB 1: Extract (.binu8 -> .json)
-------------------------------------------------------------------------------
Tujuan: Mengekstrak teks dialog/monolog dari skrip biner .binu8 ke file .json.

Pengaturan Lokasi (default -> bisa diubah manual):
- Folder Script (.binu8) / File Input : default `romfs/Script` (atau auto-detect
                                        dari `<dump>/010041601B544000/romfs/Script`;
                                        mendukung file tunggal maupun folder).
- Folder Output (.json)               : default `romfs/Json_New`.
- Folder Output Tambahan (;)          : opsional, salinan ekstra file .json.

Tombol & Output:
- Gas Extract! (.binu8 -> JSON)
  Output: file .json per skrip (melewati `__global.binu8`) berisi array
  `{"message": "..."}` atau `{"name": "...", "message": "..."}` di Folder
  Output (plus semua Folder Output Tambahan bila diisi).


-------------------------------------------------------------------------------
TAB 2: Insert (.json -> .binu8)
-------------------------------------------------------------------------------
Tujuan: Memasukkan kembali terjemahan .json ke skrip biner .binu8 baru.

Pengaturan Lokasi (default -> bisa diubah manual):
- Folder Asli (.binu8) Base           : default `romfs/Script` (WAJIB file asli).
- Folder JSON Terjemahan (Input)      : default `romfs/Json_New`.
- Folder Output (.binu8 Mod)          : default `romfs/Script_Mod`.
- Folder Output Tambahan (;)          : opsional, salin ekstra .binu8 hasil Insert.
- Panjang WordWrap                    : default 56 (pilihan cepat: 56 / 52 / 0).

Tombol & Output:
- Gas Insert! (JSON -> .binu8)
  Output:
  1. File .binu8 termodifikasi di Folder Output (default: `romfs/Script_Mod`)
     serta disalin ke Folder Output Tambahan bila diisi.
  2. Otomatis menyalin `romfs/Custom Config/system.datu8` (konfigurasi font
     Latin DC3PS) ke `<induk Folder Output>/Config/system.datu8` bila tersedia.


-------------------------------------------------------------------------------
TAB 3: UI Translation
-------------------------------------------------------------------------------
Tujuan: Ekstrak dan bangun ulang terjemahan UI Config (.datu8), layout (.spm),
gambar teks UI (.png), serta pesan ExeFS (main).

Pengaturan Lokasi (default -> bisa diubah manual):
- Folder romfs Sumber Asli     : auto-detect dump `romfs` (dibaca dari
                                 subfolder `/System` dan `/Config`).
- Folder Patch Tujuan          : default `DC3PS_Indo_Patch`.
- Folder Output Extract/Audit  : default `scratch`.
- Folder Export PNG (work)     : default `png_work` (file diekspor ke `/src`).
- CSV Terjemahan Config/SPM    : pilih satu atau beberapa file .csv.
- Folder PNG Hasil Edit        : default `png_work/edited`.
- ExeFS Sumber main / Dump     : default `scratch/exefs_dump` (bisa Dir/File).
- ExeFS CSV                    : default `scratch/exefs_messages.csv`.
- ExeFS Output Folder          : default `scratch/exefs_patch`.
- Folder Output Tambahan (;)   : opsional, salin ekstra untuk semua tombol di Tab 3.

Fungsi Tiap Tombol & Outputnya:
1. Extract UI (SPM+Config -> CSV)
   Membaca `<romfs Sumber>/System/*.spm` dan `<romfs Sumber>/Config/*.datu8`
   (otomatis melewati `Config/system.datu8` karena merupakan format font khusus DC3PS).
   Output di `<Folder Output Extract/Audit>` (+ Salinan Ekstra bila diisi):
   - `ui_strings_spm.csv`     (daftar teks UI dari .spm)
   - `ui_strings_config.csv`  (daftar teks dari .datu8 per file/baris/kolom)

2. Audit PNG (kandidat teks JP)
   Memindai `<romfs Sumber>/System/*.png` berdasarkan heuristik nama file UI.
   Output di `<Folder Output Extract/Audit>` (+ Salinan Ekstra bila diisi):
   - `png_text_audit.csv`
   - `png_text_audit.html`    (galeri preview gambar untuk dicek di browser)

3. Export PNG (ke folder work/src)
   Menyalin kandidat PNG dari `<romfs Sumber>/System` ke `<Folder Export PNG>/src`
   (dan ke Salinan Ekstra bila diisi), serta membuat `BACA_SAYA.txt`.

4. Apply Config (CSV -> .datu8)
   Menerapkan kolom `indonesian_translation` dari CSV terpilih ke file .datu8 asli
   di `<romfs Sumber>/Config` (melewati `system.datu8`).
   Output: `<Folder Patch Tujuan>/romfs/Config/*.datu8` (+ Salinan Ekstra/romfs/Config).

5. Apply SPM (CSV -> .spm)
   Menerapkan terjemahan teks di CSV terpilih ke file .spm asli di
   `<romfs Sumber>/System` (otomatis mendeteksi UTF-8 vs Shift-JIS).
   Output: `<Folder Patch Tujuan>/romfs/System/*.spm` (+ Salinan Ekstra/romfs/System).

6. Pack PNG (edited -> patch)
   Memvalidasi dimensi & mengonversi format warna PNG dari `<Folder PNG Hasil Edit>`
   agar cocok dengan header IHDR aslinya.
   Output: `<Folder Patch Tujuan>/romfs/System/*.png` (+ Salinan Ekstra/romfs/System).

7. Scan ExeFS (pesan info)
   Mendekompresi NSO `main` (bila terkompresi LZ4) dan mencari offset string dari
   ExeFS CSV di Execution Log (tanpa memodifikasi file `main`).

8. Discover ExeFS (isi CSV otomatis)
   Memindai string pesan Jepang baru di dump `main` lalu menambahkannya (dengan
   terjemahan kosong) ke ExeFS CSV, menulis `exefs_messages_BACA_SAYA.txt` di
   folder CSV tersebut, dan menyalin CSV ke Salinan Ekstra bila diisi.

9. ExeFS Apply (CSV -> main)
   Mem-patch string dengan panjang byte aman (dipad spasi) ke NSO `main` tak
   terkompresi (`build_id` tetap dipertahankan).
   Output: `<ExeFS Output Folder>/main`, otomatis disalin ke
   `%APPDATA%\eden\exefs\010041601B544000\main` bila folder Eden ada, serta
   disalin ke Salinan Ekstra bila diisi.


-------------------------------------------------------------------------------
TAB 4: Scenario & Notifikasi
-------------------------------------------------------------------------------
Tujuan: Mengelola 4 komponen judul & notifikasi khusus DC3PS dalam satu tempat:
  - Judul Scenario di Scenario Mode (`System/replaytitle1..4.png` + `replaytitle.spm`)
  - Judul Musik / BGM Mode (`bgmname`, `playbgmname`, `bgmtitle` `.png` + `.spm`)
  - Notifikasi error merah & info hijau dari skrip sistem (`.binu8`)
  - Notifikasi hijau pojok kiri bawah & error sistem dari ExeFS (`main`)

Pengaturan Lokasi (default -> bisa diubah manual):
- Folder romfs Sumber Asli     : auto-detect dump `romfs`.
- Folder Patch Tujuan          : default `DC3PS_Indo_Patch`.
- Sync Eden RomFS (checkbox)   : default `%APPDATA%\eden\load\010041601B544000\romfs\romfs`
                                 (bisa diubah manual via Dir).
- Eden ExeFS (sync)            : default `%APPDATA%\eden\exefs\010041601B544000`
                                 (bisa diubah manual via Dir).
- Salinan Ekstra (;)           : opsional, salin hasil ke folder tambahan lain.
- CSV Judul Scenario           : default `scratch/scenario_titles.csv`.
- CSV Judul BGM Mode           : default `scratch/bgm_titles.csv`.
- CSV Notif Sistem (.binu8)    : default `scratch/system_notifications.csv`.
- Output Folder Script_Mod     : default `romfs/Script_Mod`.
- ExeFS Sumber / CSV / Output  : default `scratch/exefs_dump`,
                                 `scratch/exefs_messages.csv`,
                                 `scratch/exefs_patch`.

Fungsi Tiap Tombol & Outputnya:
1. Extract Judul -> CSV
   Mengekstrak seluruh 443 judul scenario dari `event.datu8` + `replaytitle.spm`
   (mengisi otomatis terjemahan yang sudah ada tanpa menimpa editan CSV sebelumnya).
   Output: `<CSV Judul Scenario>` (+ Salinan Ekstra bila diisi).

2. Build PNG & SPM
   Merender ulang semua 443 judul scenario ke gaya asli DC3PS (teks hitam solid
   dengan garis tepi putih 2px) pada `replaytitle1..4.png` dengan auto-shrink font
   + memperbarui bounding box & koordinat `replaytitle.spm` (`SPM VER-2.02`).
   Output:
   - `Folder PNG Hasil Edit` Tab 5 (default `png_work/edited/replaytitle1..4.png`)
   - `scratch/scenario_title_out/` (area staging internal untuk Tab 5)
   - `<Folder Patch Tujuan>/romfs/System/replaytitle1..4.png & replaytitle.spm`
   - (+ Eden RomFS & Salinan Ekstra bila aktif)

3. Extract BGM -> CSV & Build BGM PNG+SPM
   - `Extract BGM -> CSV` mengekspor ke-64 lagu Music Mode dari `bgm.datu8` +
     `musicmode.datu8` ke `<CSV Judul BGM Mode>` (+ Salinan Ekstra bila diisi).
   - `Build BGM PNG+SPM` merender ulang 64 judul lagu sesuai gaya asli DC3PS:
     * `bgmname_0001..0003.png` (tombol daftar) & `playbgmname_0001..0003.png`
       (tombol aktif biru bersih): teks PUTIH solid + garis tepi HITAM 2px.
     * `bgmtitle_0001..0003.png` (bar pemutar bawah 225x40): teks PUTIH solid +
       garis tepi HITAM 1px.
     Output: `Folder PNG Hasil Edit` (default `png_work/edited/`),
     `scratch/bgm_title_out/` (staging), `<Patch>/romfs/System/`, (+ Eden &
     Salinan Ekstra bila aktif).

4. Extract Notif -> CSV
   Mengekstrak string dari 4 skrip sistem non-cerita (`replaymode.binu8`,
   `eventmode.binu8`, `title.binu8`, `system.binu8`) dengan label kategori
   (`Notif Merah (Error)` / `Notif Hijau (Pojok Kiri Bawah)` / `Menu / Pesan Sistem`).
   Output: `<CSV Notif Sistem>` (+ Salinan Ekstra bila diisi).

5. Apply -> .binu8
   Mengembalikan editan CSV ke 4 file skrip sistem tanpa menyentuh naskah cerita.
   Output:
   - `<Output Folder Script_Mod>/<file>.binu8`
   - `<Folder Patch Tujuan>/romfs/Script/<file>.binu8`
   - (+ Eden RomFS & Salinan Ekstra bila aktif)

6. Extract/Scan ExeFS
   Menjalankan discover pesan info/error baru ke `<ExeFS CSV>` + membuat panduan
   `exefs_messages_BACA_SAYA.txt` di folder yang sama (+ Salinan Ekstra bila diisi).

7. Apply ExeFS -> main
   Mem-patch `main` ke `<ExeFS Output Folder>/main` (+ menyalin ke Eden ExeFS
   dan Salinan Ekstra bila aktif).

8. Buka CSV
   Membuka langsung file CSV yang dipilih memakai aplikasi default Windows.

9. Gabungkan Semua -> Build Patch Utuh!
   Memindahkan tampilan langsung ke Tab 5 (`Build Patch Lengkap`).


-------------------------------------------------------------------------------
TAB 5: Build Patch Lengkap
-------------------------------------------------------------------------------
Tujuan: Menggabungkan seluruh komponen terjemahan menjadi satu folder patch utuh
(+ opsi ZIP distribusi & pasang otomatis ke emulator Eden).

Pengaturan Lokasi (default -> bisa diubah manual):
- Folder Patch Output          : default `DC3PS_Indo_Patch`.
- Folder Script Mod (.binu8)   : default `romfs/Script_Mod`.
- Checkbox Komponen            : `script`, `ui-config`, `ui-spm`, `ui-png`,
                                 `video`, `exefs`.
- CSV Config terjemahan        : otomatis mendeteksi `scratch/ui_strings_config_id.csv`
                                 atau `scratch/ui_strings_config.csv`.
- CSV SPM terjemahan           : otomatis mendeteksi `scratch/ui_strings_spm_id.csv`
                                 atau `scratch/ui_strings_spm.csv`.
- Folder PNG Hasil Edit        : default `png_work/edited`.
- Video Lirik OP               : kosong = auto-detect `romfs_mod/Movie/dc3ps_op.mp4`
                                 atau `romfs/Movie/dc3ps_op.mp4`.
- ExeFS file main / dump       : default `scratch/exefs_dump` (Dir atau File).
- ExeFS CSV pesan info         : default `scratch/exefs_messages.csv`.
- ExeFS Output Folder main     : default `scratch/exefs_patch`.
- Folder Pasang Emulator Kustom: opsional override `--install` (kosong = otomatis
                                 `%APPDATA%\eden\load\010041601B544000\romfs\romfs`
                                 atau `...\Da Capo III Plus Story Patch\romfs`).
- Folder Output Tambahan (;)   : opsional, menyalin salinan lengkap `romfs` hasil
                                 build ke satu atau beberapa folder ekstra.

Opsi Pasca-Build:
- Buat paket ZIP rilis         : menjalankan `build_release_packages.py` memakai
                                 sumber `<Folder Patch Output>/romfs` lalu membuat
                                 `DC3PS_Indo_Patch_Atmosphere_Switch.zip`,
                                 `DC3PS_Indo_Patch_Emulators.zip`,
                                 `DC3PS_Indo_Patch_Ryujinx.zip`, dan
                                 `DC3PS_Translation_Patch.zip` di folder tool
                                 (file ExeFS `main` TIDAK ikut ZIP rilis).
- Pasang otomatis ke Eden      : menyalin patch `romfs` ke folder Eden (atau
                                 Folder Pasang Kustom) dan file `main` hasil patch
                                 ke `%APPDATA%\eden\exefs\010041601B544000\main`.

Tombol & Output:
- Gas Build Patch Lengkap!
  Output utama di `<Folder Patch Output>/romfs/`:
  - `Script/*.binu8`          (naskah cerita & notifikasi sistem)
  - `Config/system.datu8`     (font kustom) + `*.datu8` hasil UI Config
  - `System/*.spm`            (layout UI + `replaytitle`, `bgmname`, `bgmtitle`,
                              `playbgmname` dari staging Tab 4)
  - `System/*.png`            (tekstur UI + PNG judul dari `Folder PNG Hasil Edit`)
  - `Movie/dc3ps_op.mp4`      (video lirik OP bila tersedia)
  - `<ExeFS Output>/main`     (NSO `main` ter-patch bila dump `main` tersedia)
===============================================================================
