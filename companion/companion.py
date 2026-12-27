#!/usr/bin/env python3
"""
Roblox VR (No Headset) -- head-tracking companion  v3.2.0

Reads your mouse + keyboard and writes a head/hand pose into the shared-memory
block that the OpenVR driver (driver_roblox_vr_emu.dll) reads. The driver then
feeds that pose to SteamVR, which makes Roblox think a VR headset is present and
renders the VR view to the SteamVR mirror window on your monitor.

Controls
--------
  Mouse move .......... look around (yaw / pitch)
  F .................. toggle mouse capture (so you can use the cursor normally)
  W / S .............. move forward / back (relative to where you look)
  A / D .............. strafe left / right
  Space / Shift ...... move up / down
  Q / E .............. roll left / right
  R .................. recenter / reset pose
  Left mouse ......... right-hand trigger
  Right mouse ........ right-hand grip
  1 / 2 .............. left-hand trigger / grip

Run this AFTER SteamVR has started (it loads the driver). Keep it running while
you play.
"""

import ctypes
import math
import mmap
import sys
import time

try:
    from pynput import mouse, keyboard
except ImportError:
    print("Missing dependency 'pynput'. Install it with:")
    print("    pip install -r requirements.txt")
    sys.exit(1)

from shared_state import SharedState, SHARED_MEM_NAME, SHARED_MEM_SIZE, ROBOXVR_MAGIC


# ---- Tunables -------------------------------------------------------------
LOOK_SENSITIVITY = 0.0022      # radians per pixel of mouse movement
MOVE_SPEED = 2.0               # meters / second
DT = 1.0 / 120.0              # control loop step
PITCH_LIMIT = math.radians(85)


# ---- Shared state written by the input handlers / loop ---------------------
state = {
    "yaw": 0.0,
    "pitch": 0.0,
    "roll": 0.0,
    "px": 0.0, "py": 1.6, "pz": 0.0,   # start ~1.6m above floor
    "keys": set(),                       # movement / action keys
    "mouse_left": False,
    "mouse_right": False,
    "capturing": True,
}


def toggle_capture():
    state["capturing"] = not state["capturing"]
    print(f"[companion] mouse capture {'ON' if state['capturing'] else 'OFF'}")


def reset_pose():
    state["yaw"] = state["pitch"] = state["roll"] = 0.0
    state["px"] = 0.0
    state["py"] = 1.6
    state["pz"] = 0.0
    print("[companion] pose reset")


# ---- Windows cursor helpers (for pointer-lock style mouse look) ------------
try:
    _user32 = ctypes.windll.user32
    SCREEN_W = _user32.GetSystemMetrics(0)
    SCREEN_H = _user32.GetSystemMetrics(1)
    CENTER_X = SCREEN_W // 2
    CENTER_Y = SCREEN_H // 2
    HAS_WIN32 = True
except Exception:
    HAS_WIN32 = False
    CENTER_X = CENTER_Y = 0


def _key_tag(key):
    """Map a pynput key to a stable string tag."""
    if key is None:
        return None
    if hasattr(key, "char") and key.char is not None:
        return key.char.lower()
    name = getattr(key, "name", None)
    if name:
        return name
    return str(key)


# ---- Input listeners ------------------------------------------------------
def on_move(x, y):
    if not state["capturing"]:
        return
    # Ignore the event we generate when re-centering the cursor.
    if HAS_WIN32 and x == CENTER_X and y == CENTER_Y:
        return
    dx = x - CENTER_X
    dy = y - CENTER_Y
    state["yaw"] -= dx * LOOK_SENSITIVITY
    state["pitch"] -= dy * LOOK_SENSITIVITY
    state["pitch"] = max(-PITCH_LIMIT, min(PITCH_LIMIT, state["pitch"]))
    if HAS_WIN32:
        _user32.SetCursorPos(CENTER_X, CENTER_Y)


def on_click(x, y, button, pressed):
    if button == mouse.Button.left:
        state["mouse_left"] = pressed
    elif button == mouse.Button.right:
        state["mouse_right"] = pressed


def on_press(key):
    tag = _key_tag(key)
    if tag == "f":
        toggle_capture()
        return
    if tag == "r":
        reset_pose()
        return
    if tag is not None:
        state["keys"].add(tag)


def on_release(key):
    tag = _key_tag(key)
    if tag is not None:
        state["keys"].discard(tag)


# ---- Main control loop ----------------------------------------------------
def main():
    # Open the shared-memory region (attach to the one the driver created, or
    # create it if the driver hasn't started yet).
    shm = mmap.mmap(-1, SHARED_MEM_SIZE, tagname=SHARED_MEM_NAME, access=mmap.ACCESS_WRITE)
    buf = SharedState.from_buffer(shm)
    buf.magic = ROBOXVR_MAGIC

    mouse_listener = mouse.Listener(on_move=on_move, on_click=on_click)
    key_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    mouse_listener.start()
    key_listener.start()

    print("[companion] running. Move the mouse to look around, WASD to move.")
    print("[companion] Press F to release the mouse, R to reset. Ctrl+C to quit.")

    try:
        while True:
            keys = state["keys"]
            yaw = state["yaw"]

            # Forward / right vectors from yaw (OpenVR: -Z is forward).
            fwd = (math.sin(yaw), 0.0, -math.cos(yaw))
            right = (math.cos(yaw), 0.0, math.sin(yaw))

            mx = my = mz = 0.0
            if "w" in keys:
                mx += fwd[0];  mz += fwd[2]
            if "s" in keys:
                mx -= fwd[0];  mz -= fwd[2]
            if "d" in keys:
                mx += right[0]; mz += right[2]
            if "a" in keys:
                mx -= right[0]; mz -= right[2]
            if "space" in keys:
                my += 1.0
            if "shift" in keys:
                my -= 1.0

            length = math.sqrt(mx * mx + my * my + mz * mz)
            if length > 0.0:
                step = MOVE_SPEED * DT / length
                state["px"] += mx * step
                state["py"] += my * step
                state["pz"] += mz * step

            if "q" in keys:
                state["roll"] += DT * 1.0
            if "e" in keys:
                state["roll"] -= DT * 1.0

            # Hand button bitmasks: bit0 = trigger, bit1 = grip.
            left_buttons = 0
            if "1" in keys:
                left_buttons |= (1 << 0)
            if "2" in keys:
                left_buttons |= (1 << 1)

            right_buttons = 0
            right_trigger = 0.0
            if state["mouse_left"]:
                right_buttons |= (1 << 0)
                right_trigger = 1.0
            if state["mouse_right"]:
                right_buttons |= (1 << 1)

            # Write the shared state.
            buf.yaw = state["yaw"]
            buf.pitch = state["pitch"]
            buf.roll = state["roll"]
            buf.posX = state["px"]
            buf.posY = state["py"]
            buf.posZ = state["pz"]
            buf.buttons[0] = left_buttons
            buf.buttons[1] = right_buttons
            buf.trigger[0] = 1.0 if ("1" in keys) else 0.0
            buf.trigger[1] = right_trigger
            buf.alive = 1

            time.sleep(DT)
    except KeyboardInterrupt:
        print("\n[companion] stopped.")
    finally:
        try:
            buf.alive = 0
        except Exception:
            pass
        mouse_listener.stop()
        key_listener.stop()


if __name__ == "__main__":
    main()
