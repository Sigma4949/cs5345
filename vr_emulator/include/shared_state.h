#pragma once

#include <cstdint>

// ---------------------------------------------------------------------------
// Shared memory layout exchanged between the OpenVR driver (C++) and the
// head-tracking companion app (Python).
//
// IMPORTANT: keep this struct in sync with companion/shared_state.py
// ---------------------------------------------------------------------------

// Name of the named shared-memory region (must match companion/shared_state.py).
#define ROBOXVR_SHARED_MEM_NAME "RobloxVRNoHeadset_Shared"

// Magic value written by the companion to mark the region as valid ('RVEM').
#define ROBOXVR_MAGIC 0x5256454D

// Size of the shared region in bytes (must be >= sizeof(RobloxVRSharedState)).
#define ROBOXVR_SHARED_MEM_SIZE 64

struct RobloxVRSharedState
{
    uint32_t magic;                 // ROBOXVR_MAGIC
    float    yaw;                   // head yaw   (radians)
    float    pitch;                 // head pitch (radians)
    float    roll;                  // head roll  (radians)
    float    posX;                  // head position (meters, OpenVR world space)
    float    posY;
    float    posZ;
    uint32_t buttons[2];            // per-hand button bitmask: [0]=left, [1]=right
    float    trigger[2];           // per-hand trigger analog 0..1: [0]=left, [1]=right
    uint8_t  alive;                 // companion heartbeat (1 = running)
    uint8_t  reset;                 // 1 = companion requests a pose reset (driver clears)
    uint8_t  _pad[2];               // alignment padding
};
