#!/usr/bin/env python3
"""
Roblox VR (No Headset) -- Launcher  v3.2.0

A tiny GUI that wires everything together on a Windows PC:

  1. Install the OpenVR driver into SteamVR.
  2. Set SteamVR as the system OpenXR runtime (so Roblox uses it).
  3. Start SteamVR (this loads the fake HMD driver).
  4. Start the head-tracking companion (mouse / keyboard -> head pose).
  5. Open Roblox and join a VR-capable experience, then enable VR in-game.

Everything here only automates official SteamVR / Roblox steps -- it does not
modify Roblox or give any unfair advantage. It simply provides a VR runtime
(a virtual headset) so Roblox's existing VR mode can run on a normal monitor.
"""

import os
import shutil
import subprocess
import sys
import threading
import webbrowser

try:
    import tkinter as tk
    from tkinter import filedialog, scrolledtext, messagebox
except ImportError:
    print("This launcher needs tkinter (standard on Windows Python).")
    sys.exit(1)


HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
VR_EMU_DIR = os.path.join(REPO_ROOT, "vr_emulator")
COMPANION = os.path.join(REPO_ROOT, "companion", "companion.py")

DEFAULT_STEAMVR = [
    r"C:\Program Files (x86)\Steam\steamapps\common\SteamVR",
    r"C:\Program Files\Steam\steamapps\common\SteamVR",
]


def find_steamvr():
    for p in DEFAULT_STEAMVR:
        if os.path.isdir(p):
            return p
    return ""


def log(box, msg):
    box.configure(state="normal")
    box.insert("end", msg + "\n")
    box.see("end")
    box.configure(state="disabled")


def run_cmd(cmd, box):
    log(box, "> " + " ".join(cmd))
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, shell=False, timeout=120)
        if out.stdout.strip():
            log(box, out.stdout.strip())
        if out.returncode != 0:
            log(box, "!! exit code " + str(out.returncode))
            if out.stderr.strip():
                log(box, out.stderr.strip())
        return out.returncode == 0
    except Exception as e:  # noqa: BLE001
        log(box, "!! error: " + str(e))
        return False


def install_driver(steamvr, box):
    if not steamvr or not os.path.isdir(steamvr):
        messagebox.showerror("SteamVR not found", "Set the SteamVR folder first.")
        return
    dest = os.path.join(steamvr, "drivers", "roblox_vr_emu")
    os.makedirs(dest, exist_ok=True)

    # Copy manifest + resources.
    shutil.copy2(os.path.join(VR_EMU_DIR, "driver.vrdrivermanifest"), os.path.join(dest, "driver.vrdrivermanifest"))
    res_src = os.path.join(VR_EMU_DIR, "resources")
    if os.path.isdir(res_src):
        shutil.copytree(res_src, os.path.join(dest, "resources"), dirs_exist_ok=True)

    # Locate the built DLL and copy it to drivers/roblox_vr_emu/bin/win64/.
    dll = None
    for root, _dirs, files in os.walk(VR_EMU_DIR):
        for f in files:
            if f.lower() == "driver_roblox_vr_emu.dll":
                dll = os.path.join(root, f)
                break
        if dll:
            break
    if dll:
        bin_dir = os.path.join(dest, "bin", "win64")
        os.makedirs(bin_dir, exist_ok=True)
        shutil.copy2(dll, os.path.join(bin_dir, "driver_roblox_vr_emu.dll"))
        log(box, "Driver installed to: " + dest)
        log(box, "DLL: " + dll)
    else:
        log(box, "WARNING: driver_roblox_vr_emu.dll not found. Build it first:")
        log(box, "  open vr_emulator\\build.bat  (needs Visual Studio + CMake)")


def set_openxr(steamvr, box):
    vrpathreg = os.path.join(steamvr, "bin", "win64", "vrpathreg.exe")
    runtime_json = os.path.join(steamvr, "steamxr_win64.json")
    if not os.path.isfile(vrpathreg):
        log(box, "vrpathreg.exe not found in " + steamvr)
        return
    if not os.path.isfile(runtime_json):
        log(box, "steamxr_win64.json not found in " + steamvr)
        return
    run_cmd([vrpathreg, "setopenxrruntime", runtime_json], box)


def start_steamvr(steamvr, box):
    vrstartup = os.path.join(steamvr, "bin", "win64", "vrstartup.exe")
    if not os.path.isfile(vrstartup):
        log(box, "vrstartup.exe not found in " + steamvr)
        return
    subprocess.Popen([vrstartup])
    log(box, "SteamVR starting... wait until the status is 'Ready'.")


def start_companion(box):
    if not os.path.isfile(COMPANION):
        log(box, "companion.py not found at " + COMPANION)
        return
    subprocess.Popen([sys.executable, COMPANION])
    log(box, "Head-tracking companion started (a console window opened).")


def open_roblox(box):
    webbrowser.open("https://www.roblox.com/home")
    log(box, "Opened Roblox. Join a VR-capable experience, then in-game open")
    log(box, "Menu (Esc) > Settings > VR > ON, and rejoin to switch into VR.")


def build_gui():
    root = tk.Tk()
    root.title("Roblox VR (No Headset) Emulator  v3.2.0")
    root.geometry("720x520")

    tk.Label(root, text="SteamVR folder:").grid(row=0, column=0, sticky="w", padx=8, pady=4)
    steamvr_var = tk.StringVar(value=find_steamvr())
    entry = tk.Entry(root, textvariable=steamvr_var, width=60)
    entry.grid(row=0, column=1, padx=4, pady=4)
    tk.Button(root, text="Browse", command=lambda: steamvr_var.set(
        filedialog.askdirectory(title="Select SteamVR folder") or steamvr_var.get())
    ).grid(row=0, column=2, padx=4, pady=4)

    log_box = scrolledtext.ScrolledText(root, height=18, state="disabled")
    log_box.grid(row=1, column=0, columnspan=3, padx=8, pady=8, sticky="nsew")

    def safe(fn):
        threading.Thread(target=fn, daemon=True).start()

    row = 2
    tk.Button(root, text="1. Install driver", width=22,
              command=lambda: safe(lambda: install_driver(steamvr_var.get(), log_box))).grid(row=row, column=0, padx=8, pady=4)
    tk.Button(root, text="2. Set SteamVR as OpenXR", width=22,
              command=lambda: safe(lambda: set_openxr(steamvr_var.get(), log_box))).grid(row=row, column=1, padx=4, pady=4)
    row += 1
    tk.Button(root, text="3. Start SteamVR", width=22,
              command=lambda: safe(lambda: start_steamvr(steamvr_var.get(), log_box))).grid(row=row, column=0, padx=8, pady=4)
    tk.Button(root, text="4. Start companion", width=22,
              command=lambda: safe(lambda: start_companion(log_box))).grid(row=row, column=1, padx=4, pady=4)
    row += 1
    tk.Button(root, text="5. Open Roblox", width=22,
              command=lambda: safe(lambda: open_roblox(log_box))).grid(row=row, column=0, padx=8, pady=4)
    tk.Button(root, text="Clear log", width=22,
              command=lambda: log_box.configure(state="normal") or log_box.delete("1.0", "end") or log_box.configure(state="disabled")
    ).grid(row=row, column=1, padx=4, pady=4)

    log(log_box, "Ready. Click the steps in order 1 -> 5.")
    log(log_box, "Tip: keep the companion console focused so it receives mouse/keyboard.")

    root.mainloop()


if __name__ == "__main__":
    build_gui()
