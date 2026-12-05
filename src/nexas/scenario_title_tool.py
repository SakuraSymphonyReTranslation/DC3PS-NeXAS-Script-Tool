"""
scenario_title_tool.py — Extract & build Judul Scenario (replaytitle1..4.png + .spm),
Judul Music Mode (bgmname / playbgmname / bgmtitle .png + .spm),
dan Notifikasi Sistem .binu8 (notifikasi error merah & info hijau pojok kiri bawah)
untuk Da Capo III Plus Story (NeXAS Switch, TID 010041601B544000).
"""
import csv
import os
import re
import shutil
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BASE = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE))
import nexas_tool  # noqa: E402
import ui_translation_tool as uit  # noqa: E402

TID = '010041601B544000'
MOD_NAME = 'Da Capo III Plus Story Patch'
SPM_MAGIC = b'SPM VER-2.02\x00'

DEFAULT_PATCH_DIR = BASE / 'DC3PS_Indo_Patch'
DEFAULT_SCENARIO_CSV = BASE / 'scratch' / 'scenario_titles.csv'
DEFAULT_BGM_CSV = BASE / 'scratch' / 'bgm_titles.csv'
DEFAULT_SYSNOTIF_CSV = BASE / 'scratch' / 'system_notifications.csv'
DEFAULT_SYS_SCRIPTS = (
    'replaymode.binu8',
    'eventmode.binu8',
    'title.binu8',
    'system.binu8',
)

FONT_CANDIDATES = (
    r'C:\Windows\Fonts\YuGothB.ttc',
    r'C:\Windows\Fonts\meiryob.ttc',
    r'C:\Windows\Fonts\segoeuib.ttf',
    r'C:\Windows\Fonts\arialbd.ttf',
)

REPLAY_CATEGORY_NAMES = {
    0: 'Ricca',
    1: 'Charles',
    2: 'Himeno',
    3: 'Sara',
    4: 'Aoi',
    5: 'etc...',
    6: 'Side Episode',
}


def default_romfs_dir() -> Path:
    """Deteksi otomatis folder romfs dump game DC3PS (yang memuat System/ & Config/)."""
    env = os.environ.get('DC3PS_ROMFS') or os.environ.get('NEXAS_ROMFS')
    cands: list[Path] = []
    if env:
        cands.append(Path(env))
    cands.extend([
        BASE.parent.parent / 'romfs',   # <dump>/<TID>/romfs (layout dump Eden)
        BASE.parent / 'romfs',          # ../romfs
        BASE / 'romfs',                 # romfs/ di dalam repo
    ])
    for cand in cands:
        if (cand / 'System').is_dir() and (cand / 'Config').is_dir():
            return cand
    for cand in cands:
        if cand.is_dir():
            return cand
    return BASE.parent.parent / 'romfs'


def default_eden_romfs() -> Path:
    """Folder romfs mod Eden untuk DC3PS."""
    appdata = Path(os.environ.get('APPDATA', ''))
    load_tid = appdata / 'eden' / 'load' / TID
    for cand in (
        load_tid / 'romfs' / 'romfs',
        load_tid / MOD_NAME / 'romfs',
    ):
        if cand.is_dir():
            return cand
    return load_tid / 'romfs' / 'romfs'


def default_eden_exefs() -> Path:
    appdata = Path(os.environ.get('APPDATA', ''))
    return appdata / 'eden' / 'exefs' / TID


def parse_extra_dirs(extra) -> list[Path]:
    """Parse daftar folder ekstra dari string berpemisah ';' atau list/tuple."""
    if not extra:
        return []
    items = extra.split(';') if isinstance(extra, str) else list(extra)
    out: list[Path] = []
    seen = set()
    for raw in items:
        s = str(raw).strip()
        if not s:
            continue
        p = Path(s)
        key = os.path.normcase(os.path.abspath(s))
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def mirror_patch_file(src_file: Path, rel_inside_romfs: str | Path, extra_dirs, log=print) -> list[str]:
    """Salin file hasil patch (relatif terhadap folder romfs/) ke setiap folder ekstra."""
    copied = []
    rel = Path(rel_inside_romfs)
    for d in parse_extra_dirs(extra_dirs):
        base = d if d.name.lower() == 'romfs' else (d / 'romfs')
        dst = base / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dst)
        copied.append(str(dst))
        log(f'     [Ekstra] -> {dst}')
    return copied


def mirror_plain_file(src_file: Path, rel_path: str | Path | None, extra_dirs, log=print) -> list[str]:
    """Salin file langsung (CSV/JSON/PNG/main) ke setiap folder ekstra."""
    copied = []
    rel = Path(rel_path) if rel_path else Path(src_file.name)
    for d in parse_extra_dirs(extra_dirs):
        dst = d / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dst)
        copied.append(str(dst))
        log(f'     [Ekstra] -> {dst}')
    return copied


def find_font_path(custom_font: str | None = None) -> str:
    if custom_font and os.path.isfile(custom_font):
        return custom_font
    for cand in FONT_CANDIDATES:
        if os.path.isfile(cand):
            return cand
    raise FileNotFoundError('Tidak ditemukan file font TTF/TTC yang valid.')


# =====================================================================
# 1. SPM VER-2.02 Parser / Builder Lossless (mendukung entri variabel)
# =====================================================================
def parse_spm_exact(data: bytes) -> dict:
    """Parse halaman, tekstur, dan daftar frame/animasi SPM VER-2.02 secara lossless."""
    if not data.startswith(SPM_MAGIC):
        raise ValueError('Format .spm tidak dikenali (bukan SPM VER-2.02).')
    num_pages, = struct.unpack_from('<i', data, len(SPM_MAGIC))
    off = len(SPM_MAGIC) + 4
    pages = []
    for _ in range(num_pages):
        nchips, pw, ph, l, t, r, b = struct.unpack_from('<7i', data, off)
        mid16 = data[off + 28:off + 44]
        flag = data[off + 44]
        off += 45
        chips = []
        for _c in range(nchips):
            pre28 = struct.unpack_from('<7i', data, off)
            sx1, sy1, sx2, sy2 = struct.unpack_from('<4i', data, off + 28)
            post13 = data[off + 44:off + 57]
            chips.append({
                'pre28': list(pre28),
                'sx1': sx1, 'sy1': sy1, 'sx2': sx2, 'sy2': sy2,
                'post13': post13,
            })
            off += 57
        pages.append({
            'nchips': nchips,
            'pw': pw, 'ph': ph,
            'l': l, 't': t, 'r': r, 'b': b,
            'mid16': mid16,
            'flag': flag,
            'chips': chips,
        })

    tail = data[off:]
    tex_count, = struct.unpack_from('<i', tail, 0)
    toff = 4
    textures = []
    for _ in range(tex_count):
        nul = tail.index(b'\x00', toff)
        textures.append(tail[toff:nul])
        toff = nul + 1

    num_anims, = struct.unpack_from('<i', tail, toff)
    toff += 4
    anims = []
    for _a in range(num_anims):
        num_entries, = struct.unpack_from('<i', tail, toff)
        toff += 4
        entries = []
        for _e in range(num_entries):
            nul = tail.index(b'\x00', toff)
            name_bytes = tail[toff:nul]
            toff = nul + 1
            cnt, u1, u2 = struct.unpack_from('<3i', tail, toff)
            toff += 12
            items = []
            for _k in range(cnt):
                p1, p2 = struct.unpack_from('<2i', tail, toff)
                toff += 8
                items.append((p1, p2))
            entries.append({
                'name': name_bytes,
                'cnt': cnt,
                'u1': u1,
                'u2': u2,
                'items': items,
            })
        anims.append(entries)

    return {
        'pages': pages,
        'textures': textures,
        'anims': anims,
        'extra_tail': tail[toff:],
    }


def build_spm_exact(parsed: dict) -> bytes:
    """Bangun ulang bytes SPM VER-2.02 secara identik/lossless dari dict hasil parse."""
    out = [SPM_MAGIC, struct.pack('<i', len(parsed['pages']))]
    for pg in parsed['pages']:
        out.append(struct.pack(
            '<7i',
            pg['nchips'], pg['pw'], pg['ph'],
            pg['l'], pg['t'], pg['r'], pg['b'],
        ))
        out.append(pg['mid16'])
        out.append(bytes([pg['flag']]))
        for ch in pg['chips']:
            out.append(struct.pack('<7i', *ch['pre28']))
            out.append(struct.pack('<4i', ch['sx1'], ch['sy1'], ch['sx2'], ch['sy2']))
            out.append(ch['post13'])

    out.append(struct.pack('<i', len(parsed['textures'])))
    for tex in parsed['textures']:
        out.append(tex + b'\x00')

    out.append(struct.pack('<i', len(parsed['anims'])))
    for entries in parsed['anims']:
        out.append(struct.pack('<i', len(entries)))
        for ent in entries:
            out.append(ent['name'] + b'\x00')
            out.append(struct.pack('<3i', ent['cnt'], ent['u1'], ent['u2']))
            for p1, p2 in ent['items']:
                out.append(struct.pack('<2i', p1, p2))

    if parsed.get('extra_tail'):
        out.append(parsed['extra_tail'])
    return b''.join(out)


def _load_existing_csv_map(csv_path: Path, key_col: str, val_col: str) -> dict:
    existing = {}
    if csv_path.is_file():
        with open(csv_path, 'r', encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                k = (r.get(key_col) or '').strip()
                v = (r.get(val_col) or '').strip()
                if k and v:
                    existing[k] = v
    return existing


def _load_config_translations(table_name: str, src_romfs: Path) -> dict[int, str]:
    """Ambil terjemahan yang sudah ada dari patch Config/*.datu8 atau CSV UI di scratch."""
    out: dict[int, str] = {}
    patch_tbl = DEFAULT_PATCH_DIR / 'romfs' / 'Config' / table_name
    orig_tbl = src_romfs / 'Config' / table_name
    if patch_tbl.is_file() and orig_tbl.is_file():
        _, orig_rows = uit.datu8_parse(orig_tbl.read_bytes())
        _, mod_rows = uit.datu8_parse(patch_tbl.read_bytes())
        for idx, (ro, rm) in enumerate(zip(orig_rows, mod_rows)):
            jp = uit.split_string_bytes(ro[1])[0].decode('utf-8', 'replace')
            tr = uit.split_string_bytes(rm[1])[0].decode('utf-8', 'replace')
            if tr and tr != jp:
                out[idx] = tr

    for cand in (
        BASE / 'scratch' / 'ui_strings_config_id.csv',
        BASE / 'scratch' / 'translated' / 'ui_strings_config.csv',
        BASE / 'scratch' / 'ui_strings_config.csv',
    ):
        if not cand.is_file():
            continue
        with open(cand, 'r', encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                if (r.get('file') or '').strip() != table_name:
                    continue
                tr = (r.get('indonesian_translation') or '').strip()
                if tr:
                    try:
                        out.setdefault(int(r['row_index']), tr)
                    except (KeyError, ValueError):
                        pass
    return out


def _render_glyph(
    text: str,
    font_file: str,
    start_size: int,
    min_size: int,
    max_width: int,
    fill: tuple,
    stroke_width: int = 0,
    stroke_fill: tuple | None = None,
) -> Image.Image:
    dummy = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    ddraw = ImageDraw.Draw(dummy)
    chosen_font, chosen_bbox, chosen_w = None, None, 0
    for sz in range(start_size, min_size - 1, -1):
        font = ImageFont.truetype(font_file, sz)
        bbox = ddraw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
        w = bbox[2] - bbox[0]
        chosen_font, chosen_bbox, chosen_w = font, bbox, w
        if w <= max_width or sz == min_size:
            break
    tmp = Image.new('RGBA', (max(chosen_w + 40, 64), 96), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(tmp)
    tdraw.text(
        (10 - chosen_bbox[0], 10 - chosen_bbox[1]),
        text,
        font=chosen_font,
        fill=fill,
        stroke_width=stroke_width,
        stroke_fill=stroke_fill,
    )
    tb = tmp.getbbox()
    return tmp.crop(tb) if tb else tmp.crop((0, 0, 1, 1))


# =====================================================================
# 2. Extract & Build Judul Scenario (replaytitle1..4.png + replaytitle.spm)
# =====================================================================
def extract_scenario_titles_csv(
    csv_out: str | Path = DEFAULT_SCENARIO_CSV,
    preserve_existing: bool = True,
    romfs_dir: str | Path | None = None,
    log=print,
) -> Path:
    """Ekstrak ke-443 slot judul scenario DC3PS ke CSV untuk diterjemahkan."""
    csv_path = Path(csv_out)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    src_romfs = Path(romfs_dir) if romfs_dir else default_romfs_dir()

    orig_ev = src_romfs / 'Config' / 'event.datu8'
    orig_rm = src_romfs / 'Config' / 'replaymode.datu8'
    orig_spm = src_romfs / 'System' / 'replaytitle.spm'
    for p in (orig_ev, orig_rm, orig_spm):
        if not p.is_file():
            raise FileNotFoundError(f'File sumber tidak ditemukan: {p}')

    _, erows = uit.datu8_parse(orig_ev.read_bytes())
    _, rm_rows = uit.datu8_parse(orig_rm.read_bytes())
    spm = parse_spm_exact(orig_spm.read_bytes())
    entries = spm['anims'][0]
    tex_names = [t.decode('utf-8', 'replace').lower() for t in spm['textures']]

    existing = _load_existing_csv_map(csv_path, 'slot_idx', 'indonesian_translation') if preserve_existing else {}
    known_tr = _load_config_translations('event.datu8', src_romfs)

    rows_out = []
    for slot_idx, rm_row in enumerate(rm_rows):
        cat_id = struct.unpack('<i', rm_row[0])[0]
        ev_idx = struct.unpack('<i', rm_row[2])[0]
        jp_title = uit.split_string_bytes(erows[ev_idx][1])[0].decode('utf-8', 'replace')
        script = uit.split_string_bytes(erows[ev_idx][4])[0].decode('utf-8', 'replace')

        ent = entries[slot_idx]
        pg_idx = ent['items'][0][1]
        pg = spm['pages'][pg_idx]
        tex_idx = pg['chips'][0]['pre28'][0] if pg['chips'] else -1
        tex_file = tex_names[tex_idx] if 0 <= tex_idx < len(tex_names) else ''

        tr = existing.get(str(slot_idx)) or known_tr.get(ev_idx, '')
        rows_out.append({
            'slot_idx': str(slot_idx),
            'category': REPLAY_CATEGORY_NAMES.get(cat_id, f'Cat-{cat_id}'),
            'spm_page': str(pg_idx),
            'tex_file': tex_file,
            'event_row': str(ev_idx),
            'script': script,
            'spm_w': str(pg['pw']),
            'spm_h': str(pg['ph']),
            'japanese_title': jp_title,
            'indonesian_translation': tr,
        })

    fields = [
        'slot_idx', 'category', 'spm_page', 'tex_file', 'event_row',
        'script', 'spm_w', 'spm_h', 'japanese_title', 'indonesian_translation',
    ]
    with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows_out)

    filled = sum(1 for r in rows_out if r['indonesian_translation'].strip())
    log(f'[OK] Extract Judul Scenario DC3PS: {len(rows_out)} judul diekspor ({filled} sudah terisi) -> {csv_path}')
    return csv_path


def build_scenario_titles(
    csv_path: str | Path = DEFAULT_SCENARIO_CSV,
    out_patch: str | Path = DEFAULT_PATCH_DIR,
    romfs_dir: str | Path | None = None,
    font_path: str | None = None,
    max_width: int = 760,
    sync_eden: bool = False,
    eden_romfs_dir: str | Path | None = None,
    png_edited_dir: str | Path | None = None,
    extra_dirs=None,
    log=print,
) -> dict:
    """Render ke-443 judul scenario DC3PS ke replaytitle1..4.png & replaytitle.spm."""
    csv_p = Path(csv_path)
    if not csv_p.is_file():
        raise FileNotFoundError(f'CSV judul scenario tidak ditemukan: {csv_p}')
    src_romfs = Path(romfs_dir) if romfs_dir else default_romfs_dir()
    sys_dir = src_romfs / 'System'

    orig_spm = sys_dir / 'replaytitle.spm'
    if not orig_spm.is_file():
        raise FileNotFoundError(f'File asli {orig_spm} tidak ditemukan.')

    font_file = find_font_path(font_path)
    spm = parse_spm_exact(orig_spm.read_bytes())
    entries = spm['anims'][0]

    # Siapkan kanvas transparan baru untuk tiap tekstur aktif (ReplayTitle1..4.png)
    tex_names_lower = [t.decode('utf-8', 'replace').lower() for t in spm['textures']]
    canvases: dict[int, Image.Image] = {}
    for pg in spm['pages']:
        for ch in pg['chips']:
            ti = ch['pre28'][0]
            if ti not in canvases:
                orig_png = sys_dir / tex_names_lower[ti]
                if not orig_png.is_file():
                    raise FileNotFoundError(f'Tekstur {orig_png} tidak ditemukan.')
                with Image.open(orig_png) as src_im:
                    canvases[ti] = Image.new('RGBA', src_im.size, (0, 0, 0, 0))

    with open(csv_p, 'r', encoding='utf-8-sig', newline='') as f:
        csv_rows = list(csv.DictReader(f))

    translated_count = 0
    for r in csv_rows:
        slot_idx = int(r['slot_idx'])
        pg_idx = entries[slot_idx]['items'][0][1]
        pg = spm['pages'][pg_idx]
        if pg['nchips'] == 0 or not pg['chips']:
            continue

        jp = (r.get('japanese_title') or '').strip()
        tr = (r.get('indonesian_translation') or '').strip()
        text = tr if tr else jp
        if tr:
            translated_count += 1
        if not text:
            continue

        chip = pg['chips'][0]
        ti = chip['pre28'][0]
        canvas = canvases[ti]
        canvas_w, canvas_h = canvas.size

        orig_sy1, orig_sy2 = chip['sy1'], chip['sy2']
        slot_cy = (orig_sy1 + orig_sy2) // 2
        orig_sx1 = chip['sx1']

        # Gaya asli DC3PS Scenario Mode: teks hitam solid + outline putih 2px
        glyph_im = _render_glyph(
            text, font_file, start_size=34, min_size=18, max_width=max_width,
            fill=(0, 0, 0, 255), stroke_width=2, stroke_fill=(255, 255, 255, 255),
        )
        pw, ph = glyph_im.size

        sx1 = min(orig_sx1, max(4, canvas_w - pw - 4))
        sy1 = max(0, min(canvas_h - ph, slot_cy - (ph // 2)))
        sx2 = sx1 + pw
        sy2 = sy1 + ph
        canvas.alpha_composite(glyph_im, (sx1, sy1))

        # Perbarui metrik rata tengah & UV di SPM VER-2.02
        left = -(pw // 2)
        right = left + pw
        top = -(ph // 2)
        bottom = top + ph
        pg['pw'], pg['ph'] = pw, ph
        pg['l'], pg['t'], pg['r'], pg['b'] = left, top, right, bottom
        chip['pre28'][1:7] = [left, top, right, bottom, pw, ph]
        chip['sx1'], chip['sy1'], chip['sx2'], chip['sy2'] = sx1, sy1, sx2, sy2

    spm_bytes = build_spm_exact(spm)

    png_edited = Path(png_edited_dir) if png_edited_dir else (BASE / 'png_work' / 'edited')
    png_edited.mkdir(parents=True, exist_ok=True)
    stage_dir = BASE / 'scratch' / 'scenario_title_out'
    stage_dir.mkdir(parents=True, exist_ok=True)

    out_png_names: list[str] = []
    for ti, canvas in sorted(canvases.items()):
        fname = tex_names_lower[ti]
        canvas.save(png_edited / fname, format='PNG')
        canvas.save(stage_dir / fname, format='PNG')
        out_png_names.append(fname)
    (stage_dir / 'replaytitle.spm').write_bytes(spm_bytes)

    targets_copied = []
    out_files = out_png_names + ['replaytitle.spm']

    def _copy_to(dst_sys: Path):
        dst_sys.mkdir(parents=True, exist_ok=True)
        for fn in out_files:
            shutil.copy2(stage_dir / fn, dst_sys / fn)
        targets_copied.append(str(dst_sys))

    patch_sys = Path(out_patch) / 'romfs' / 'System'
    _copy_to(patch_sys)

    if sync_eden:
        ed_root = Path(eden_romfs_dir) if (eden_romfs_dir and str(eden_romfs_dir).strip()) else default_eden_romfs()
        if ed_root.parent.is_dir() or (eden_romfs_dir and str(eden_romfs_dir).strip()):
            _copy_to(ed_root / 'System')

    for fn in out_files:
        targets_copied.extend(mirror_patch_file(stage_dir / fn, Path('System') / fn, extra_dirs, log=lambda *a: None))

    log(f'[OK] Build Judul Scenario DC3PS: {translated_count}/{len(csv_rows)} judul di-render ({", ".join(out_png_names)}, {Path(font_file).name})')
    for t in targets_copied:
        log(f'     -> {t}')
    return {
        'pngs': [str(patch_sys / fn) for fn in out_png_names],
        'spm': str(patch_sys / 'replaytitle.spm'),
        'translated': translated_count,
        'total': len(csv_rows),
        'targets': targets_copied,
    }


# =====================================================================
# 3. Extract & Build Judul Music Mode (bgmname + playbgmname + bgmtitle)
# =====================================================================
def extract_bgm_titles_csv(
    csv_out: str | Path = DEFAULT_BGM_CSV,
    preserve_existing: bool = True,
    romfs_dir: str | Path | None = None,
    log=print,
) -> Path:
    """Ekstrak ke-64 judul lagu Music Mode DC3PS ke CSV untuk diterjemahkan."""
    csv_path = Path(csv_out)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    src_romfs = Path(romfs_dir) if romfs_dir else default_romfs_dir()

    bgm_p = src_romfs / 'Config' / 'bgm.datu8'
    mm_p = src_romfs / 'Config' / 'musicmode.datu8'
    bn_spm_p = src_romfs / 'System' / 'bgmname.spm'
    pb_spm_p = src_romfs / 'System' / 'playbgmname.spm'
    bt_spm_p = src_romfs / 'System' / 'bgmtitle.spm'
    for p in (bgm_p, mm_p, bn_spm_p, pb_spm_p, bt_spm_p):
        if not p.is_file():
            raise FileNotFoundError(f'File Music Mode tidak ditemukan: {p}')

    _, brows = uit.datu8_parse(bgm_p.read_bytes())
    _, mrows = uit.datu8_parse(mm_p.read_bytes())
    mm_indices = [struct.unpack_from('<i', r[1])[0] for r in mrows]

    bn_spm = parse_spm_exact(bn_spm_p.read_bytes())
    bn_entries = bn_spm['anims'][0]

    existing = _load_existing_csv_map(csv_path, 'slot_idx', 'indonesian_translation') if preserve_existing else {}
    known_tr = _load_config_translations('bgm.datu8', src_romfs)

    rows_out = []
    for slot_idx, bi in enumerate(mm_indices):
        bgm_id = uit.split_string_bytes(brows[bi][0])[0].decode('utf-8', 'replace')
        jp = uit.split_string_bytes(brows[bi][1])[0].decode('utf-8', 'replace')
        ent = bn_entries[bi]
        if ent['cnt'] <= 0:
            raise ValueError(f'Entri bgmname.spm untuk bgm_row={bi} ({bgm_id}) kosong/欠番.')
        pg_idx = ent['items'][0][1]
        tex_idx = bn_spm['pages'][pg_idx]['chips'][0]['pre28'][0]
        tr = existing.get(str(slot_idx)) or known_tr.get(bi, '')
        rows_out.append({
            'slot_idx': str(slot_idx),
            'bgm_row': str(bi),
            'bgm_id': bgm_id,
            'spm_page': str(pg_idx),
            'tex_idx': str(tex_idx),
            'japanese_title': jp,
            'indonesian_translation': tr,
        })

    fields = [
        'slot_idx', 'bgm_row', 'bgm_id', 'spm_page',
        'tex_idx', 'japanese_title', 'indonesian_translation',
    ]
    with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows_out)

    filled = sum(1 for r in rows_out if r['indonesian_translation'].strip())
    log(f'[OK] Extract Judul BGM Mode DC3PS: {len(rows_out)} lagu diekspor ({filled} sudah terisi) -> {csv_path}')
    return csv_path


def build_bgm_titles(
    csv_path: str | Path = DEFAULT_BGM_CSV,
    out_patch: str | Path = DEFAULT_PATCH_DIR,
    romfs_dir: str | Path | None = None,
    font_path: str | None = None,
    sync_eden: bool = False,
    eden_romfs_dir: str | Path | None = None,
    png_edited_dir: str | Path | None = None,
    extra_dirs=None,
    log=print,
) -> dict:
    """Render seluruh 64 judul lagu Music Mode DC3PS ke bgmname/playbgmname/bgmtitle PNG & SPM.

    Menggunakan gaya warna asli DC3PS:
    - bgmname_0001..0003.png (tombol daftar): teks PUTIH (255,255,255) + outline HITAM (0,0,0) 2px
    - playbgmname_0001..0003.png (tombol aktif biru): latar tombol bunga sakura bersih + teks PUTIH + outline HITAM 2px
    - bgmtitle_0001..0003.png (bar pemutar bawah): teks PUTIH + outline HITAM 1px dalam slot 225x40
    """
    csv_p = Path(csv_path)
    if not csv_p.is_file():
        raise FileNotFoundError(f'CSV judul BGM tidak ditemukan: {csv_p}')
    src_romfs = Path(romfs_dir) if romfs_dir else default_romfs_dir()
    sys_dir = src_romfs / 'System'
    font_file = find_font_path(font_path)

    bn_bytes = (sys_dir / 'bgmname.spm').read_bytes()
    pb_bytes = (sys_dir / 'playbgmname.spm').read_bytes()
    bt_bytes = (sys_dir / 'bgmtitle.spm').read_bytes()
    bn_spm = parse_spm_exact(bn_bytes)
    pb_spm = parse_spm_exact(pb_bytes)
    bt_spm = parse_spm_exact(bt_bytes)

    bn_tex_names = [t.decode('utf-8', 'replace').lower() for t in bn_spm['textures']]
    pb_tex_names = [t.decode('utf-8', 'replace').lower() for t in pb_spm['textures']]
    bt_tex_names = [t.decode('utf-8', 'replace').lower() for t in bt_spm['textures']]

    # Ambil template tombol aktif polos (tanpa teks) dari playbgmname_0003.png strip ke-16 (y=1328..1411)
    with Image.open(sys_dir / pb_tex_names[2]) as im_pb3:
        blank_btn = im_pb3.convert('RGBA').crop((0, 16 * 83, 527, 17 * 83))

    bn_canvases = [Image.open(sys_dir / fn).convert('RGBA') for fn in bn_tex_names]
    pb_canvases = [Image.open(sys_dir / fn).convert('RGBA') for fn in pb_tex_names]
    bt_canvases = [Image.open(sys_dir / fn).convert('RGBA') for fn in bt_tex_names]

    with open(csv_p, 'r', encoding='utf-8-sig', newline='') as f:
        csv_rows = list(csv.DictReader(f))

    rendered = 0
    translated = 0
    for r in csv_rows:
        pg_idx = int(r['spm_page'])
        jp = (r.get('japanese_title') or '').strip()
        tr = (r.get('indonesian_translation') or '').strip()
        text = tr if tr else jp
        if tr:
            translated += 1
        if not text:
            continue
        rendered += 1

        # Koordinat strip dari halaman SPM asli
        ch_bn = bn_spm['pages'][pg_idx]['chips'][0]
        ti = ch_bn['pre28'][0]
        bx1_slot, by1_slot, bx2_slot, by2_slot = ch_bn['sx1'], ch_bn['sy1'], ch_bn['sx2'], ch_bn['sy2']
        slot_w = bx2_slot - bx1_slot  # 527
        slot_h = by2_slot - by1_slot  # 83

        # Bersihkan strip lama
        bn_canvases[ti].paste(Image.new('RGBA', (slot_w, slot_h), (0, 0, 0, 0)), (bx1_slot, by1_slot))
        pb_canvases[ti].paste(blank_btn, (bx1_slot, by1_slot))

        # 1) Render tombol daftar & tombol aktif (x=82..506 agar aman dari ikon kelopak sakura di kiri)
        g_big = _render_glyph(
            text, font_file, start_size=28, min_size=14, max_width=412,
            fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255),
        )
        gw, gh = g_big.size
        gx = bx1_slot + max(82, min(slot_w - gw - 12, 290 - (gw // 2)))
        gy = by1_slot + max(4, (slot_h - gh) // 2)
        bn_canvases[ti].alpha_composite(g_big, (gx, gy))
        pb_canvases[ti].alpha_composite(g_big, (gx, gy))

        # 2) Render bar pemutar bawah (bgmtitle: slot 225x40)
        ch_bt = bt_spm['pages'][pg_idx]['chips'][0]
        t_ti = ch_bt['pre28'][0]
        tx1_slot, ty1_slot, tx2_slot, ty2_slot = ch_bt['sx1'], ch_bt['sy1'], ch_bt['sx2'], ch_bt['sy2']
        tslot_w = tx2_slot - tx1_slot  # 225
        tslot_h = ty2_slot - ty1_slot  # 40
        bt_canvases[t_ti].paste(Image.new('RGBA', (tslot_w, tslot_h), (0, 0, 0, 0)), (tx1_slot, ty1_slot))

        g_sm = _render_glyph(
            text, font_file, start_size=18, min_size=10, max_width=212,
            fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255),
        )
        sw, sh = g_sm.size
        sx = tx1_slot + max(4, (tslot_w - sw) // 2)
        sy = ty1_slot + max(2, 22 - (sh // 2))
        bt_canvases[t_ti].alpha_composite(g_sm, (sx, sy))

    png_ed = Path(png_edited_dir) if png_edited_dir else (BASE / 'png_work' / 'edited')
    png_ed.mkdir(parents=True, exist_ok=True)
    stage = BASE / 'scratch' / 'bgm_title_out'
    stage.mkdir(parents=True, exist_ok=True)

    out_pngs: list[str] = []
    for name_list, canvases in (
        (bn_tex_names, bn_canvases),
        (pb_tex_names, pb_canvases),
        (bt_tex_names, bt_canvases),
    ):
        for fn, cv in zip(name_list, canvases):
            cv.save(png_ed / fn, format='PNG')
            cv.save(stage / fn, format='PNG')
            out_pngs.append(fn)

    (stage / 'bgmname.spm').write_bytes(bn_bytes)
    (stage / 'playbgmname.spm').write_bytes(pb_bytes)
    (stage / 'bgmtitle.spm').write_bytes(bt_bytes)

    out_files = out_pngs + ['bgmname.spm', 'playbgmname.spm', 'bgmtitle.spm']
    targets: list[str] = []

    def _copy_all(dst_dir: Path):
        dst_dir.mkdir(parents=True, exist_ok=True)
        for fn in out_files:
            shutil.copy2(stage / fn, dst_dir / fn)
        targets.append(str(dst_dir))

    _copy_all(Path(out_patch) / 'romfs' / 'System')

    if sync_eden:
        ed_root = Path(eden_romfs_dir) if (eden_romfs_dir and str(eden_romfs_dir).strip()) else default_eden_romfs()
        if ed_root.parent.is_dir() or (eden_romfs_dir and str(eden_romfs_dir).strip()):
            _copy_all(ed_root / 'System')

    for fn in out_files:
        targets.extend(mirror_patch_file(stage / fn, Path('System') / fn, extra_dirs, log=lambda *a: None))

    log(f'[OK] Build Judul BGM Mode DC3PS: {rendered}/{len(csv_rows)} lagu ({translated} diterjemahkan, {Path(font_file).name})')
    for t in targets:
        log(f'     -> {t}')
    return {
        'files': out_files,
        'count': rendered,
        'translated': translated,
        'total': len(csv_rows),
        'targets': targets,
    }


# =====================================================================
# 4. Extract & Apply Notifikasi Sistem .binu8 (Error Merah & Info Hijau)
# =====================================================================
def _classify_sys_string(jp: str) -> str:
    if any(k in jp for k in ('使用できません', 'セーブできません', 'エラー', '失敗')):
        return 'Notif Merah (Error)'
    if '戻りました' in jp:
        return 'Notif Hijau (Pojok Kiri Bawah)'
    return 'Menu / Pesan Sistem'


def extract_system_notifications_csv(
    csv_out: str | Path = DEFAULT_SYSNOTIF_CSV,
    preserve_existing: bool = True,
    romfs_dir: str | Path | None = None,
    log=print,
) -> Path:
    """Ekstrak string notifikasi error merah, info hijau, & menu dari skrip sistem .binu8."""
    csv_path = Path(csv_out)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    src_romfs = Path(romfs_dir) if romfs_dir else default_romfs_dir()

    existing = {}
    if preserve_existing and csv_path.is_file():
        with open(csv_path, 'r', encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                k = ((r.get('file') or '').strip(), (r.get('str_idx') or '').strip())
                v = (r.get('indonesian_translation') or '').strip()
                if k[0] and k[1] and v:
                    existing[k] = v

    rows_out = []
    for fn in DEFAULT_SYS_SCRIPTS:
        orig_p = src_romfs / 'Script' / fn
        if not orig_p.is_file():
            continue
        parsed_orig = nexas_tool.parse_binu8(str(orig_p))
        mod_strings = None
        for cand in (
            src_romfs / 'Script_Mod' / fn,
            BASE / 'romfs' / 'Script_Mod' / fn,
            DEFAULT_PATCH_DIR / 'romfs' / 'Script' / fn,
        ):
            if cand.is_file():
                mod_strings = nexas_tool.parse_binu8(str(cand))['strings']
                break

        for idx, s in enumerate(parsed_orig['strings']):
            if nexas_tool.is_asset_or_system_string(s):
                continue
            if s.startswith('Win-') or not re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', s):
                continue
            curr_mod = mod_strings[idx] if (mod_strings and idx < len(mod_strings)) else ''
            if curr_mod == s:
                curr_mod = ''
            tr = existing.get((fn, str(idx))) or curr_mod
            rows_out.append({
                'file': fn,
                'str_idx': str(idx),
                'category': _classify_sys_string(s),
                'japanese_text': s,
                'indonesian_translation': tr,
            })

    fields = ['file', 'str_idx', 'category', 'japanese_text', 'indonesian_translation']
    with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows_out)

    log(f'[OK] Extract Notif Sistem DC3PS: {len(rows_out)} string dari {len(DEFAULT_SYS_SCRIPTS)} skrip -> {csv_path}')
    return csv_path


def apply_system_notifications_csv(
    csv_path: str | Path = DEFAULT_SYSNOTIF_CSV,
    out_patch: str | Path = DEFAULT_PATCH_DIR,
    romfs_dir: str | Path | None = None,
    script_mod_dir: str | Path | None = None,
    sync_eden: bool = False,
    eden_romfs_dir: str | Path | None = None,
    extra_dirs=None,
    log=print,
) -> dict:
    """Terapkan CSV notifikasi sistem langsung ke Script_Mod & folder patch tanpa menyentuh naskah cerita."""
    csv_p = Path(csv_path)
    if not csv_p.is_file():
        raise FileNotFoundError(f'CSV notifikasi sistem tidak ditemukan: {csv_p}')
    src_romfs = Path(romfs_dir) if romfs_dir else default_romfs_dir()
    dst_script_mod = Path(script_mod_dir) if script_mod_dir else (BASE / 'romfs' / 'Script_Mod')

    edits_by_file: dict[str, dict[int, str]] = {}
    with open(csv_p, 'r', encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            fn = (r.get('file') or '').strip()
            tr = (r.get('indonesian_translation') or '').strip()
            if not fn or not tr:
                continue
            edits_by_file.setdefault(fn, {})[int(r['str_idx'])] = tr

    updated_files = []
    for fn, edits in sorted(edits_by_file.items()):
        orig_p = src_romfs / 'Script' / fn
        if not orig_p.is_file():
            log(f'[LEWATI] {fn} tidak ditemukan di {src_romfs / "Script"}')
            continue

        parsed = nexas_tool.parse_binu8(str(orig_p))
        new_strings = list(parsed['strings'])
        applied = 0
        for sidx, tr in edits.items():
            if 0 <= sidx < len(new_strings):
                new_strings[sidx] = tr
                applied += 1

        mod_p = dst_script_mod / fn
        mod_p.parent.mkdir(parents=True, exist_ok=True)
        with open(mod_p, 'wb') as out_f:
            out_f.write(parsed['header_prefix'])
            out_f.write(struct.pack('<L', len(new_strings)))
            for s in new_strings:
                sb = s.encode('utf-8')
                out_f.write(struct.pack('<L', len(sb) + 1))
                out_f.write(sb)
                out_f.write(b'\x00')
            out_f.write(parsed['footer_bytes'])

        patch_scr = Path(out_patch) / 'romfs' / 'Script' / fn
        patch_scr.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mod_p, patch_scr)

        if sync_eden:
            ed_root = Path(eden_romfs_dir) if (eden_romfs_dir and str(eden_romfs_dir).strip()) else default_eden_romfs()
            eden_scr = ed_root / 'Script' / fn
            if ed_root.parent.is_dir() or (eden_romfs_dir and str(eden_romfs_dir).strip()):
                eden_scr.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(mod_p, eden_scr)

        mirror_patch_file(mod_p, Path('Script') / fn, extra_dirs, log=log)

        updated_files.append((fn, applied))
        log(f'[OK] {fn}: {applied} string diterapkan -> {dst_script_mod.name} & {Path(out_patch).name}')

    return {'files': updated_files, 'count': len(updated_files)}


# =====================================================================
# 5. Helper sinkronisasi ExeFS ke Eden & Folder Ekstra
# =====================================================================
def sync_exefs_outputs(
    patched_main: str | Path,
    sync_eden: bool = False,
    eden_exefs_dir: str | Path | None = None,
    extra_dirs=None,
    log=print,
) -> list[str]:
    src = Path(patched_main)
    if not src.is_file():
        return []
    copied = []
    if sync_eden:
        appdata = Path(os.environ.get('APPDATA', ''))
        targets = []
        if eden_exefs_dir and str(eden_exefs_dir).strip():
            targets.append(Path(eden_exefs_dir) / 'main')
        elif (appdata / 'eden').is_dir():
            targets.append(appdata / 'eden' / 'exefs' / TID / 'main')
            targets.append(appdata / 'eden' / 'load' / TID / 'exefs' / 'exefs' / 'main')
        for dst in targets:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(str(dst))
            log(f'[OK] ExeFS disalin ke Eden: {dst}')

    copied.extend(mirror_plain_file(src, 'main', extra_dirs, log=log))
    return copied
