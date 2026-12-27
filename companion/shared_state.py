"""Shared-memory layout, mirrored from vr_emulator/include/shared_state.h.

Keep the field order/types in sync with that C struct.
"""

import ctypes

# Must match ROBOXVR_SHARED_MEM_NAME in shared_state.h
SHARED_MEM_NAME = "RobloxVRNoHeadset_Shared"
SHARED_MEM_SIZE = 64
ROBOXVR_MAGIC = 0x5256454D


class SharedState(ctypes.Structure):
    # _pack_=4 keeps the layout identical to the C struct (all 4-byte aligned).
    _pack_ = 4
    _fields_ = [
        ("magic", ctypes.c_uint32),
        ("yaw", ctypes.c_float),
        ("pitch", ctypes.c_float),
        ("roll", ctypes.c_float),
        ("posX", ctypes.c_float),
        ("posY", ctypes.c_float),
        ("posZ", ctypes.c_float),
        ("buttons", ctypes.c_uint32 * 2),
        ("trigger", ctypes.c_float * 2),
        ("alive", ctypes.c_uint8),
        ("reset", ctypes.c_uint8),
        ("_pad", ctypes.c_uint8 * 2),
    ]
