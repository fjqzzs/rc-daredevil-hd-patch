# -*- coding: utf-8 -*-
"""RC Daredevil HD & Multi-Language Patcher (GitHub-safe, zero copyrighted files included).

Usage:
  python apply_patch.py --input <RCDAREDEVIL.ISO or RC_Daredevil/> --lang zh-CN --hd
  python apply_patch.py --input RC_Daredevil/ --output output/RC_Daredevil_HD --lang en --original-res
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
LOCALES_DIR = os.path.join(ROOT, "locales")
TEMPLATES_DIR = os.path.join(ROOT, "templates")

# Expected HUD TGA sizes in 1080p HD mode
HUD_TGA_SIZES = {
    "Score.tga": (126, 36, "yellow", True, False),
    "Throttle.tga": (110, 36, "yellow", True, True),
    "BBs.tga": (288, 108, "yellow", False, False),
    "Damage.tga": (540, 108, "yellow", False, False),
    "Graboids.tga": (594, 108, "yellow", False, False),
    "Lap.tga": (177, 90, "yellow", False, False),
    "AirRace.tga": (1191, 90, "red", False, False),
    "Balloons.tga": (1407, 180, "red", False, False),
    "Cheese.tga": (1332, 90, "yellow", False, False),
    "Dogfight.tga": (1215, 90, "red", False, False),
    "GameOver.tga": (645, 90, "yellow", False, False),
    "GetGraboids.tga": (1539, 90, "red", False, False),
    "Targets.tga": (1407, 180, "red", False, False),
    "Throttlehelp.tga": (624, 81, "yellow", False, False),
    "been_disrupted.tga": (1275, 90, "red", False, False),
    "been_flashed.tga": (1149, 90, "red", False, False),
    "plane_stalled.tga": (747, 90, "red", False, False),
    "practice_flying.tga": (807, 90, "yellow", False, False),
    "reversed_controls.tga": (1500, 90, "red", False, False),
    "signal_lost.tga": (633, 90, "red", False, False),
    "weak_signal.tga": (729, 90, "yellow", False, False),
}


def load_locale(lang_code):
    p = os.path.join(LOCALES_DIR, f"{lang_code}.json")
    if not os.path.exists(p):
        avail = sorted(os.path.splitext(f)[0] for f in os.listdir(LOCALES_DIR) if f.endswith(".json"))
        raise FileNotFoundError(f"Unknown locale '{lang_code}'. Available: {', '.join(avail)}")
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def list_locales():
    out = []
    for fn in sorted(os.listdir(LOCALES_DIR)):
        if fn.endswith(".json"):
            with open(os.path.join(LOCALES_DIR, fn), "r", encoding="utf-8") as f:
                data = json.load(f)
                out.append((data["code"], data["name"]))
    return out


def extract_or_copy_input(src_path, dst_dir):
    """Accept either an extracted game directory or an ISO image (Windows Mount-DiskImage)."""
    src_path = os.path.abspath(src_path)
    if os.path.isdir(src_path):
        if not os.path.exists(os.path.join(src_path, "RC Daredevil.exe")):
            raise FileNotFoundError(f"Missing 'RC Daredevil.exe' inside directory: {src_path}")
        if os.path.exists(dst_dir):
            print(f"[copy] Reusing existing output folder: {dst_dir}")
        else:
            print(f"[copy] Copying original folder -> {dst_dir} ...")
            shutil.copytree(src_path, dst_dir)
        return

    if src_path.lower().endswith(".iso"):
        if sys.platform != "win32":
            raise RuntimeError("Direct ISO mounting requires Windows. Please extract the ISO manually first.")
        print(f"[iso] Mounting {src_path} ...")
        cmd = (
            f"$img = Mount-DiskImage -ImagePath '{src_path}' -PassThru; "
            f"$vol = $img | Get-Volume; "
            f"$vol.DriveLetter"
        )
        res = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True)
        drive = res.stdout.strip()
        if not drive:
            raise RuntimeError(f"Failed to mount ISO: {res.stderr.strip()}")
        try:
            iso_root = f"{drive}:\\"
            # Check if game files are directly in root or a subfolder
            cand = iso_root
            if not os.path.exists(os.path.join(cand, "RC Daredevil.exe")):
                for sub in os.listdir(iso_root):
                    sp = os.path.join(iso_root, sub)
                    if os.path.isdir(sp) and os.path.exists(os.path.join(sp, "RC Daredevil.exe")):
                        cand = sp
                        break
            if not os.path.exists(os.path.join(cand, "RC Daredevil.exe")):
                raise FileNotFoundError("Could not find 'RC Daredevil.exe' inside mounted ISO.")
            if not os.path.exists(dst_dir):
                shutil.copytree(cand, dst_dir)
                print(f"[iso] Extracted game files -> {dst_dir}")
        finally:
            dismount = f"Dismount-DiskImage -ImagePath '{src_path}' | Out-Null"
            subprocess.run(["powershell", "-NoProfile", "-Command", dismount], capture_output=True)
        return

    raise ValueError(f"Input must be a game directory or .ISO file: {src_path}")


def patch_exe_safe(exe_path, hd_mode=True):
    """Apply safe byte-asserted patches:
    - Clear defunct http://www.sunstorm.net URL so exit never tries to launch a dead site.
    - In HD mode: apply 1920x1080 display mode, ClipCursor, and SDXDraw internal rect patches.
    """
    data = bytearray(open(exe_path, "rb").read())
    changed = 0

    def try_patch(off, old_hex, new_hex, label):
        nonlocal changed
        old = bytes.fromhex(old_hex)
        new = bytes.fromhex(new_hex)
        cur = bytes(data[off:off + len(old)])
        if cur == new:
            return
        if cur == old:
            data[off:off + len(new)] = new
            changed += 1
            print(f"  [exe] patched {label}")
        else:
            print(f"  [exe] skipped {label} (already modified or different version)")

    # 1. Remove defunct website URL
    url = b"http://www.sunstorm.net"
    pos = data.find(url)
    if pos >= 0:
        data[pos:pos + len(url)] = b"\x00" * len(url)
        changed += 1
        print(f"  [exe] cleared defunct URL http://www.sunstorm.net at {pos:#x}")

    # 1b. Instant clean exit at 0x44c9e (skip 30-second empty InterfaceQuit2/3/4 promo splash wait)
    quit_sig = bytes.fromhex("8b16508bceff9228020000e89d03ffff")
    quit_epilogue = bytes.fromhex("8d4c241c")
    if data[0x44c93:0x44ca3] == quit_sig and data[0x44d4f:0x44d53] == quit_epilogue:
        data[0x44c9e:0x44cad] = bytes.fromhex("8b168bceff9250020000e9a2000000")
        changed += 1
        print("  [exe] patched instant-quit (skip InterfaceQuit2/3/4 30s splash)")

    # 2. Optional 1920x1080 core patches
    if hd_mode:
        try_patch(0x3635f, "80020000", "80070000", "ClipCursor width 640->1920")
        try_patch(0x36366, "e0010000", "38040000", "ClipCursor height 480->1080")
        try_patch(0x3d886, "68e0010000", "6838040000", "SDXDraw height 480->1080")
        try_patch(0x3d88b, "6880020000", "6880070000", "SDXDraw width 640->1920")
        try_patch(0x3d8df, "c7867c01000080020000", "c7867c01000080070000", "SDXDraw mode width")
        try_patch(0x3d8e9, "c78680010000e0010000", "c7868001000038040000", "SDXDraw mode height")

    if changed:
        open(exe_path, "wb").write(data)
    print(f"  [exe] total changes={changed}, md5={hashlib.md5(data).hexdigest()}")


def patch_screens_scr(scr_path, hd_mode=True):
    """Remove defunct promo exit pages (InterfaceQuit2/3/4) & fix FontImages alpha transparency."""
    raw = open(scr_path, "rb").read()
    # Preserve original encoding safely
    text = raw.decode("gbk", errors="replace")
    removed = 0
    for sec in ("InterfaceQuit2", "InterfaceQuit3", "InterfaceQuit4"):
        pat = re.compile(rf"(^{sec}\r?\n\{{).*?(\r?\n\}})", re.M | re.S)
        m = pat.search(text)
        if m:
            text = text[:m.start()] + f"{sec}\r\n{{\r\n\t// removed defunct exit promo page\r\n}}" + text[m.end():]
            removed += 1
    # Fix any imgstretch("FontImages:...") -> img(...) so RGBA alpha is preserved
    fi_pat = re.compile(r'imgstretch\("(FontImages:[^"]+)",\s*(\d+),\s*(\d+),\s*\d+,\s*\d+\)')
    n_fi = len(fi_pat.findall(text))
    if n_fi:
        text = fi_pat.sub(r'img("\1", \2, \3)', text)
    text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    open(scr_path, "wb").write(text.encode("gbk", errors="replace"))
    print(f"  [scr] cleared {removed} defunct exit pages, fixed {n_fi} FontImages alpha calls")


def rebuild_hud_tgas(dst_dir, locale, hd_mode=True):
    """Generate centered, dark-outlined HUD labels & banners in the chosen language."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("  [hud] Pillow not installed; skipping HUD TGA generation (pip install pillow)")
        return

    fdir = os.path.join(dst_dir, "Home", "2D Art", "Interface", "Fonts")
    if not os.path.isdir(fdir):
        print(f"  [hud] Fonts dir not found: {fdir}")
        return

    font_path = None
    if locale.get("font_file"):
        cand = os.path.join(ROOT, locale["font_file"])
        if os.path.exists(cand):
            font_path = cand
    if not font_path:
        for sys_f in ("C:/Windows/Fonts/meiryo.ttc", "C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/arial.ttf"):
            if os.path.exists(sys_f):
                font_path = sys_f
                break

    scale = 1.0 if hd_mode else (1.0 / 3.0)
    hud_map = locale.get("hud_tga", {})
    count = 0
    for fn, (w, h, color_key, small, right_align) in HUD_TGA_SIZES.items():
        lines = hud_map.get(fn)
        if not lines:
            continue
        tw = max(18, int(round(w * scale)))
        th = max(16, int(round(h * scale)))
        fill = (255, 240, 40, 255) if color_key == "yellow" else (255, 58, 42, 255)
        outline = (10, 10, 20, 255)
        stroke = 2 if (small or not hd_mode) else 4

        im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        avail_w = tw - stroke * 2 - 6
        avail_h = th - stroke * 2 - 4

        if len(lines) == 1:
            sz = th
            while sz > 8:
                f = ImageFont.truetype(font_path, sz)
                bb = d.textbbox((0, 0), lines[0], font=f, stroke_width=stroke)
                if bb[2] - bb[0] <= avail_w and bb[3] - bb[1] <= avail_h:
                    break
                sz -= 2
            f = ImageFont.truetype(font_path, sz)
            bb = d.textbbox((0, 0), lines[0], font=f, stroke_width=stroke)
            x = (tw - (bb[2] - bb[0]) - 6 - bb[0]) if right_align else ((tw - (bb[2] - bb[0])) / 2 - bb[0])
            y = (th - (bb[3] - bb[1])) / 2 - bb[1]
            d.text((x, y), lines[0], font=f, fill=fill, stroke_width=stroke, stroke_fill=outline)
        else:
            sz1 = max(10, int(th * 0.48))
            while sz1 > 10:
                f1 = ImageFont.truetype(font_path, sz1)
                f2 = ImageFont.truetype(font_path, max(8, int(sz1 * 0.56)))
                b1 = d.textbbox((0, 0), lines[0], font=f1, stroke_width=stroke)
                b2 = d.textbbox((0, 0), lines[1], font=f2, stroke_width=max(1, stroke - 1))
                if max(b1[2] - b1[0], b2[2] - b2[0]) <= avail_w and (b1[3] - b1[1]) + 4 + (b2[3] - b2[1]) <= avail_h:
                    break
                sz1 -= 2
            f1 = ImageFont.truetype(font_path, sz1)
            f2 = ImageFont.truetype(font_path, max(8, int(sz1 * 0.56)))
            b1 = d.textbbox((0, 0), lines[0], font=f1, stroke_width=stroke)
            b2 = d.textbbox((0, 0), lines[1], font=f2, stroke_width=max(1, stroke - 1))
            h1, h2 = b1[3] - b1[1], b2[3] - b2[1]
            y0 = (th - (h1 + 4 + h2)) / 2
            d.text(((tw - (b1[2] - b1[0])) / 2 - b1[0], y0 - b1[1]), lines[0], font=f1, fill=fill, stroke_width=stroke, stroke_fill=outline)
            d.text(((tw - (b2[2] - b2[0])) / 2 - b2[0], y0 + h1 + 4 - b2[1]), lines[1], font=f2, fill=fill, stroke_width=max(1, stroke - 1), stroke_fill=outline)

        im.save(os.path.join(fdir, fn), "TGA")
        count += 1
    print(f"  [hud] rebuilt {count} localized TGA labels/banners ({locale['code']})")


def apply_config_and_dgv(dst_dir, hd_mode=True, keep_orig_settings=True):
    """Write dgVoodoo.conf template and update only resolution/fullscreen in config.cfg."""
    tpl = os.path.join(TEMPLATES_DIR, "dgVoodoo.conf")
    if hd_mode and os.path.exists(tpl):
        shutil.copy2(tpl, os.path.join(dst_dir, "dgVoodoo.conf"))
        print("  [dgv] wrote borderless fake-fullscreen dgVoodoo.conf (remember to place DDraw.dll & D3DImm.dll)")

    cfg_p = os.path.join(dst_dir, "config.cfg")
    if os.path.exists(cfg_p):
        lines = open(cfg_p, "r", encoding="gbk", errors="replace").read().splitlines()
        for i, l in enumerate(lines):
            s = l.strip()
            if s.startswith("set gfx_fullscreen "):
                lines[i] = f'set gfx_fullscreen "{"1" if hd_mode else "0"}"'
            elif s.startswith("set gfx_res "):
                lines[i] = f'set gfx_res "{"1920 1080" if hd_mode else "640 480"}"'
            elif not keep_orig_settings and s.startswith("set det_setting "):
                lines[i] = 'set det_setting "2"'
        open(cfg_p, "w", encoding="gbk", errors="replace").write("\r\n".join(lines) + "\r\n")
        print(f"  [cfg] updated display settings (hd_mode={hd_mode}, keep_orig_settings={keep_orig_settings})")


def copy_locale_font(dst_dir, locale):
    if locale.get("font_file"):
        src = os.path.join(ROOT, locale["font_file"])
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(dst_dir, os.path.basename(src)))
            print(f"  [font] copied {os.path.basename(src)}")


def build(input_path, output_dir, lang_code="en", hd_mode=True, keep_orig_settings=True):
    locale = load_locale(lang_code)
    print(f"=== RC Daredevil HD & Multi-Language Patch ===")
    print(f"  Input : {input_path}")
    print(f"  Output: {output_dir}")
    print(f"  Lang  : {locale['code']} ({locale['name']})")
    print(f"  HD    : {hd_mode}")

    extract_or_copy_input(input_path, output_dir)
    copy_locale_font(output_dir, locale)
    patch_exe_safe(os.path.join(output_dir, "RC Daredevil.exe"), hd_mode=hd_mode)
    patch_screens_scr(os.path.join(output_dir, "screens.scr"), hd_mode=hd_mode)
    rebuild_hud_tgas(output_dir, locale, hd_mode=hd_mode)
    apply_config_and_dgv(output_dir, hd_mode=hd_mode, keep_orig_settings=keep_orig_settings)

    # Save active patch metadata
    meta = {"lang": lang_code, "hd_mode": hd_mode, "font_file": locale.get("font_file")}
    with open(os.path.join(output_dir, "patch_state.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print("DONE! Ready to launch via launcher.py")


def main():
    ap = argparse.ArgumentParser(description="Apply RC Daredevil HD & Multi-Language Patch")
    ap.add_argument("--input", help="Path to original RCDAREDEVIL.ISO or extracted game folder")
    ap.add_argument("--output", default=os.path.join(ROOT, "output", "RC_Daredevil_HD"), help="Output directory")
    ap.add_argument("--lang", default="zh-CN", help="Locale code (en, zh-CN, zh-TW, ja, es)")
    ap.add_argument("--hd", action="store_true", default=True, help="Enable 1080p HD mode (default)")
    ap.add_argument("--original-res", action="store_true", help="Keep original 640x480 resolution")
    ap.add_argument("--list-langs", action="store_true", help="List available language packs")
    args = ap.parse_args()

    if args.list_langs:
        for code, name in list_locales():
            print(f"  {code:8s} {name}")
        return
    if not args.input:
        ap.error("--input is required (or use --list-langs)")
    build(args.input, args.output, lang_code=args.lang, hd_mode=not args.original_res)


if __name__ == "__main__":
    main()
