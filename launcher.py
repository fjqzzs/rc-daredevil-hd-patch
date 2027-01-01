# -*- coding: utf-8 -*-
"""RC Daredevil HD & Multi-Language GUI Launcher.
- Pick your own original RCDAREDEVIL.ISO or extracted RC_Daredevil/ folder.
- Choose language (English, 简体中文, 繁體中文, 日本語, Español) and HD 1080p borderless mode.
- Launches game with 1ms Windows multimedia timer & HIGH_PRIORITY_CLASS for smooth frame pacing.
"""
import ctypes
import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import apply_patch

ROOT = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(ROOT, "output", "RC_Daredevil_HD")
HIGH_PRIORITY_CLASS = 0x00000080


def launch_game(game_dir, font_rel=None):
    exe = os.path.join(game_dir, "RC Daredevil.exe")
    if not os.path.exists(exe):
        messagebox.showerror("Error", f"RC Daredevil.exe not found in:\n{game_dir}")
        return
    added = False
    timer_on = False
    font_path = os.path.join(game_dir, os.path.basename(font_rel)) if font_rel else None
    try:
        if font_path and os.path.exists(font_path):
            added = ctypes.windll.gdi32.AddFontResourceW(font_path) > 0
        try:
            ctypes.windll.winmm.timeBeginPeriod(1)
            timer_on = True
        except Exception:
            pass
        p = subprocess.Popen([exe], cwd=game_dir, creationflags=HIGH_PRIORITY_CLASS)
        p.wait()
    finally:
        if timer_on:
            try:
                ctypes.windll.winmm.timeEndPeriod(1)
            except Exception:
                pass
        if added and font_path:
            try:
                ctypes.windll.gdi32.RemoveFontResourceW(font_path)
            except Exception:
                pass


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("RC Daredevil HD & Multi-Language Launcher")
        self.geometry("560x320")
        self.resizable(False, False)

        self.langs = apply_patch.list_locales()
        self.lang_var = tk.StringVar(value=f"{self.langs[0][0]} - {self.langs[0][1]}")
        self.input_var = tk.StringVar(value="")
        self.hd_var = tk.BooleanVar(value=True)
        self.status_var = tk.StringVar(value="Select your original ISO or game folder to begin.")

        pad = {"padx": 14, "pady": 6}
        ttk.Label(self, text="Original Game (.ISO or folder):", font=("Segoe UI", 10, "bold")).pack(anchor="w", **pad)
        row = ttk.Frame(self)
        row.pack(fill="x", padx=14)
        ttk.Entry(row, textvariable=self.input_var).pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="ISO...", command=self.pick_iso, width=7).pack(side="left", padx=(6, 2))
        ttk.Button(row, text="Folder...", command=self.pick_dir, width=9).pack(side="left")

        opt = ttk.Frame(self)
        opt.pack(fill="x", padx=14, pady=14)
        ttk.Label(opt, text="Language / 语言:", font=("Segoe UI", 10)).pack(side="left")
        ttk.Combobox(
            opt,
            textvariable=self.lang_var,
            values=[f"{c} - {n}" for c, n in self.langs],
            state="readonly",
            width=22,
        ).pack(side="left", padx=8)
        ttk.Checkbutton(opt, text="1080p HD Borderless", variable=self.hd_var).pack(side="left", padx=8)

        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=14, pady=(12, 4))
        ttk.Button(btns, text="Apply Patch Only", command=lambda: self.run(launch=False)).pack(side="left", expand=True, fill="x", padx=(0, 4))
        ttk.Button(btns, text="Apply & Launch HD", command=lambda: self.run(launch=True)).pack(side="left", expand=True, fill="x", padx=4)
        ttk.Button(btns, text="Launch Original", command=self.launch_orig).pack(side="left", expand=True, fill="x", padx=(4, 0))

        ttk.Label(self, textvariable=self.status_var, foreground="#245").pack(anchor="w", padx=14, pady=(10, 4))
        ttk.Label(
            self,
            text="Note: No copyrighted game files are bundled. Keep original controls & settings intact.",
            foreground="#666",
            font=("Segoe UI", 8),
        ).pack(anchor="w", padx=14, pady=(16, 4))

    def pick_iso(self):
        p = filedialog.askopenfilename(title="Select RCDAREDEVIL.ISO", filetypes=[("ISO Image", "*.iso *.ISO"), ("All", "*.*")])
        if p:
            self.input_var.set(p)

    def pick_dir(self):
        p = filedialog.askdirectory(title="Select extracted RC_Daredevil folder")
        if p:
            self.input_var.set(p)

    def run(self, launch=False):
        src = self.input_var.get().strip()
        if not src:
            messagebox.showwarning("Input Required", "Please choose your original .ISO or extracted game folder first.")
            return
        code = self.lang_var.get().split(" - ", 1)[0].strip()
        hd = self.hd_var.get()
        try:
            self.status_var.set(f"Patching ({code}, HD={hd}) ...")
            self.update_idletasks()
            apply_patch.build(src, DEFAULT_OUT, lang_code=code, hd_mode=hd, keep_orig_settings=True)
            self.status_var.set(f"Done! Output: {DEFAULT_OUT}")
            if launch:
                loc = apply_patch.load_locale(code)
                self.withdraw()
                launch_game(DEFAULT_OUT, loc.get("font_file"))
                self.deiconify()
        except Exception as e:
            self.status_var.set("Error.")
            messagebox.showerror("Patch Failed", str(e))

    def launch_orig(self):
        src = self.input_var.get().strip()
        if not src or not os.path.isdir(src) or not os.path.exists(os.path.join(src, "RC Daredevil.exe")):
            messagebox.showwarning("Original Folder Required", "Select an extracted original game folder containing RC Daredevil.exe.")
            return
        self.withdraw()
        launch_game(src)
        self.deiconify()


if __name__ == "__main__":
    App().mainloop()
