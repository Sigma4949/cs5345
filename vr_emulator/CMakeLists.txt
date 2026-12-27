cmake_minimum_required(VERSION 3.16)
project(roblox_vr_emu VERSION 3.2.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# ---- Pull in the OpenVR SDK (headers only) at configure time ----
include(FetchContent)
FetchContent_Declare(
    openvr
    GIT_REPOSITORY https://github.com/ValveSoftware/openvr.git
    GIT_TAG        v1.26.7
)
FetchContent_MakeAvailable(openvr)

# ---- The driver DLL ----
add_library(driver_roblox_vr_emu SHARED src/driver.cpp)

target_include_directories(driver_roblox_vr_emu PRIVATE
    ${openvr_SOURCE_DIR}/headers
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

# VR_API_EXPORT makes HmdDriverFactory dllexport on Windows.
target_compile_definitions(driver_roblox_vr_emu PRIVATE VR_API_EXPORT)

# SteamVR expects: drivers/<name>/bin/win64/driver_<name>.dll
set_target_properties(driver_roblox_vr_emu PROPERTIES
    PREFIX ""
    OUTPUT_NAME "driver_roblox_vr_emu"
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin/win64"
)
