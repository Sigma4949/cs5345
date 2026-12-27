// ---------------------------------------------------------------------------
// Roblox VR (No Headset) Emulator  --  OpenVR driver  v3.2.0
//
// This is a SteamVR "fake HMD" driver. When SteamVR loads it, it reports a
// head-mounted display (plus two controllers) that does not physically exist.
// The head/hand poses are driven entirely from a shared-memory block that the
// companion app (companion.py) fills using your mouse and keyboard.
//
// Because Roblox's VR mode activates whenever it sees a working OpenXR/OpenVR
// runtime with an HMD, this makes Roblox launch into VR mode and render to the
// SteamVR mirror window on your monitor -- no headset required.
//
// Build target: Windows DLL named driver_roblox_vr_emu.dll (see CMakeLists.txt).
// ---------------------------------------------------------------------------

#define NOMINMAX
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

#include <cmath>
#include <cstring>
#include <string>

#include <openvr_driver.h>

#include "shared_state.h"

namespace
{

// --------------------------------------------------------------------------
// Small math helpers
// --------------------------------------------------------------------------

vr::HmdQuaternion_t QuatFromYPR(float yaw, float pitch, float roll)
{
    // Intrinsic Yaw(Y) * Pitch(X) * Roll(Z) Euler angles -> quaternion.
    const float cy = std::cos(yaw * 0.5f);
    const float sy = std::sin(yaw * 0.5f);
    const float cx = std::cos(pitch * 0.5f);
    const float sx = std::sin(pitch * 0.5f);
    const float cz = std::cos(roll * 0.5f);
    const float sz = std::sin(roll * 0.5f);

    vr::HmdQuaternion_t q;
    q.w = cy * cx * cz + sy * sx * sz;
    q.x = cy * sx * cz + sy * cx * sz;
    q.y = sy * cx * cz - cy * sx * sz;
    q.z = cy * cx * sz - sy * sx * cz;
    return q;
}

void RotateVectorByQuat(const vr::HmdQuaternion_t& q, const float v[3], float out[3])
{
    // Rodrigues-style rotation: v' = v + 2w(u x v) + 2 u x (u x v), u = (x,y,z).
    // t = 2 * (u x v)
    const float tx = 2.0f * (q.y * v[2] - q.z * v[1]);
    const float ty = 2.0f * (q.z * v[0] - q.x * v[2]);
    const float tz = 2.0f * (q.x * v[1] - q.y * v[0]);
    // u x t
    const float cx = q.y * tz - q.z * ty;
    const float cy = q.z * tx - q.x * tz;
    const float cz = q.x * ty - q.y * tx;
    out[0] = v[0] + q.w * tx + cx;
    out[1] = v[1] + q.w * ty + cy;
    out[2] = v[2] + q.w * tz + cz;
}

// --------------------------------------------------------------------------
// Display component -- answers the questions SteamVR/compositor ask about the
// (fictional) HMD display. IVRDisplayComponent_002 (OpenVR 1.26.x).
// --------------------------------------------------------------------------

class CVRDisplayComponent : public vr::IVRDisplayComponent
{
public:
    void GetWindowBounds(int32_t* pnX, int32_t* pnY, uint32_t* pnWidth, uint32_t* pnHeight) override
    {
        *pnX = 0;
        *pnY = 0;
        *pnWidth = 1920;
        *pnHeight = 1080;
    }

    bool IsDisplayOnDesktop() override { return true; }
    bool IsDisplayRealDisplay() override { return false; }

    void GetRecommendedRenderTargetSize(uint32_t* pnWidth, uint32_t* pnHeight) override
    {
        // Per-eye size. App renders both eyes into a (2*W) x H target.
        *pnWidth = 1512;
        *pnHeight = 1680;
    }

    void GetEyeOutputViewport(vr::EVREye eEye, uint32_t* pnX, uint32_t* pnY, uint32_t* pnWidth, uint32_t* pnHeight) override
    {
        const uint32_t w = 1512;
        const uint32_t h = 1680;
        if (eEye == vr::Eye_Left)
        {
            *pnX = 0;
            *pnY = 0;
        }
        else
        {
            *pnX = w;
            *pnY = 0;
        }
        *pnWidth = w;
        *pnHeight = h;
    }

    void GetProjectionRaw(vr::EVREye eEye, float* pfLeft, float* pfRight, float* pfTop, float* pfBottom) override
    {
        (void)eEye;
        const float f = 1.19f; // ~100 deg horizontal/vertical FOV: tan(50deg)
        *pfLeft = -f;
        *pfRight = f;
        *pfTop = f;
        *pfBottom = -f;
    }

    vr::DistortionCoordinates_t ComputeDistortion(vr::EVREye eEye, float fU, float fV) override
    {
        (void)eEye;
        vr::DistortionCoordinates_t c;
        c.rfRed[0] = fU;   c.rfRed[1] = fV;
        c.rfGreen[0] = fU; c.rfGreen[1] = fV;
        c.rfBlue[0] = fU;  c.rfBlue[1] = fV;
        return c;
    }
};

// --------------------------------------------------------------------------
// HMD device
// --------------------------------------------------------------------------

class CHMDDevice : public vr::ITrackedDeviceServerDriver
{
public:
    CHMDDevice() : m_unObjectId(vr::k_unTrackedDeviceIndexInvalid) {}

    vr::EVRInitError Activate(uint32_t unObjectId) override
    {
        m_unObjectId = unObjectId;
        m_ulPropertyContainer = vr::VRProperties()->TrackedDeviceToPropertyContainer(unObjectId);

        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_TrackingSystemName_String, "roblox-vr-emu");
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_ModelNumber_String, "RobloxVRNoHeadset");
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_SerialNumber_String, "ROBLOXVR-EMU-HMD");
        vr::VRProperties()->SetBoolProperty(m_ulPropertyContainer, vr::Prop_WillDriftInYaw_Bool, false);
        vr::VRProperties()->SetBoolProperty(m_ulPropertyContainer, vr::Prop_DeviceIsWireless_Bool, false);
        vr::VRProperties()->SetBoolProperty(m_ulPropertyContainer, vr::Prop_DeviceIsCharging_Bool, false);
        vr::VRProperties()->SetFloatProperty(m_ulPropertyContainer, vr::Prop_DeviceBatteryPercentage_Float, 1.0f);
        vr::VRProperties()->SetBoolProperty(m_ulPropertyContainer, vr::Prop_HasDisplayComponent_Bool, true);
        vr::VRProperties()->SetBoolProperty(m_ulPropertyContainer, vr::Prop_IsOnDesktop_Bool, true);
        vr::VRProperties()->SetFloatProperty(m_ulPropertyContainer, vr::Prop_UserIpdMeters_Float, 0.063f);
        vr::VRProperties()->SetFloatProperty(m_ulPropertyContainer, vr::Prop_DisplayFrequency_Float, 90.0f);
        vr::VRProperties()->SetFloatProperty(m_ulPropertyContainer, vr::Prop_SecondsFromVsyncToPhotons_Float, 0.0f);
        vr::VRProperties()->SetUint64Property(m_ulPropertyContainer, vr::Prop_GraphicsAdapterLuid_Uint64, 0);
        vr::VRProperties()->SetBoolProperty(m_ulPropertyContainer, vr::Prop_DriverDirectModeSendsVsyncEvents_Bool, false);
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_ResourceRoot_String, "roblox-vr-emu");
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_RegisteredDeviceType_String, "roblox-vr-emu_hmd");
        vr::VRProperties()->SetInt32Property(m_ulPropertyContainer, vr::Prop_ExpectedControllerCount_Int32, 2);
        vr::VRProperties()->SetInt32Property(m_ulPropertyContainer, vr::Prop_ExpectedTrackerCount_Int32, 0);
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_InputProfilePath_String,
                                              "{roblox-vr-emu}/input/vr_emulator_profile.json");
        return vr::VRInitError_None;
    }

    void Deactivate() override { m_unObjectId = vr::k_unTrackedDeviceIndexInvalid; }
    void EnterStandby() override {}

    void* GetComponent(const char* pchComponentNameAndVersion) override
    {
        if (!strcmp(vr::IVRDisplayComponent_Version, pchComponentNameAndVersion))
            return &m_displayComponent;
        return nullptr;
    }

    void DebugRequest(const char*, char*, uint32_t) override {}
    vr::DriverPose_t GetPose() override { return m_pose; }

    void UpdateFromShared(const RobloxVRSharedState& s)
    {
        m_pose = {0};
        m_pose.poseTimeOffset = 0.0;
        m_pose.qWorldFromDriverRotation = {1.0, 0.0, 0.0, 0.0};
        m_pose.qDriverFromHeadRotation = {1.0, 0.0, 0.0, 0.0};
        m_pose.vecPosition[0] = s.posX;
        m_pose.vecPosition[1] = s.posY;
        m_pose.vecPosition[2] = s.posZ;
        m_pose.qRotation = QuatFromYPR(s.yaw, s.pitch, s.roll);
        m_pose.result = vr::TrackingResult_Running_OK;
        m_pose.poseIsValid = true;
        m_pose.deviceIsConnected = true;

        if (m_unObjectId != vr::k_unTrackedDeviceIndexInvalid)
        {
            vr::VRServerDriverHost()->TrackedDevicePoseUpdated(m_unObjectId, m_pose, sizeof(m_pose));
        }
    }

private:
    CVRDisplayComponent m_displayComponent;
    vr::PropertyContainerHandle_t m_ulPropertyContainer = vr::k_ulInvalidPropertyContainer;
    uint32_t m_unObjectId = vr::k_unTrackedDeviceIndexInvalid;
    vr::DriverPose_t m_pose = {0};
};

// --------------------------------------------------------------------------
// Controller device (left / right hand)
// --------------------------------------------------------------------------

class CControllerDevice : public vr::ITrackedDeviceServerDriver
{
public:
    CControllerDevice(vr::ETrackedControllerRole role, const char* serial)
        : m_role(role), m_serial(serial), m_unObjectId(vr::k_unTrackedDeviceIndexInvalid) {}

    vr::EVRInitError Activate(uint32_t unObjectId) override
    {
        m_unObjectId = unObjectId;
        m_ulPropertyContainer = vr::VRProperties()->TrackedDeviceToPropertyContainer(unObjectId);

        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_TrackingSystemName_String, "roblox-vr-emu");
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_ModelNumber_String, "RobloxVRNoHeadset Controller");
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_SerialNumber_String, m_serial.c_str());
        vr::VRProperties()->SetBoolProperty(m_ulPropertyContainer, vr::Prop_WillDriftInYaw_Bool, false);
        vr::VRProperties()->SetBoolProperty(m_ulPropertyContainer, vr::Prop_DeviceIsWireless_Bool, false);
        vr::VRProperties()->SetBoolProperty(m_ulPropertyContainer, vr::Prop_DeviceIsCharging_Bool, false);
        vr::VRProperties()->SetFloatProperty(m_ulPropertyContainer, vr::Prop_DeviceBatteryPercentage_Float, 1.0f);
        vr::VRProperties()->SetBoolProperty(m_ulPropertyContainer, vr::Prop_HasDisplayComponent_Bool, false);
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_ControllerType_String, "roblox-vr-emu");
        vr::VRProperties()->SetInt32Property(m_ulPropertyContainer, vr::Prop_ControllerRoleHint_Int32, (int32_t)m_role);
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_ResourceRoot_String, "roblox-vr-emu");
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_RegisteredDeviceType_String,
            m_role == vr::TrackedControllerRole_LeftHand ? "roblox-vr-emu_left" : "roblox-vr-emu_right");
        vr::VRProperties()->SetStringProperty(m_ulPropertyContainer, vr::Prop_InputProfilePath_String,
                                              "{roblox-vr-emu}/input/vr_emulator_profile.json");

        // Create simple boolean input components (trigger / grip) for each hand.
        vr::VRDriverInput()->CreateBooleanComponent(m_ulPropertyContainer, "/input/trigger/click", &m_trigger);
        vr::VRDriverInput()->CreateBooleanComponent(m_ulPropertyContainer, "/input/grip/click", &m_grip);

        return vr::VRInitError_None;
    }

    void Deactivate() override { m_unObjectId = vr::k_unTrackedDeviceIndexInvalid; }
    void EnterStandby() override {}
    void* GetComponent(const char*) override { return nullptr; }
    void DebugRequest(const char*, char*, uint32_t) override {}
    vr::DriverPose_t GetPose() override { return m_pose; }

    void UpdateFromShared(const RobloxVRSharedState& s, const vr::DriverPose_t& hmdPose)
    {
        // Place the hand slightly below and in front of the head, offset to the
        // correct side. Offset is rotated by the head orientation.
        const float side = (m_role == vr::TrackedControllerRole_LeftHand) ? -0.2f : 0.2f;
        const float off[3] = { side, -0.4f, -0.5f };
        float rot[3];
        RotateVectorByQuat(hmdPose.qRotation, off, rot);

        m_pose = {0};
        m_pose.poseTimeOffset = 0.0;
        m_pose.qWorldFromDriverRotation = {1.0, 0.0, 0.0, 0.0};
        m_pose.qDriverFromHeadRotation = {1.0, 0.0, 0.0, 0.0};
        m_pose.vecPosition[0] = hmdPose.vecPosition[0] + rot[0];
        m_pose.vecPosition[1] = hmdPose.vecPosition[1] + rot[1];
        m_pose.vecPosition[2] = hmdPose.vecPosition[2] + rot[2];
        m_pose.qRotation = hmdPose.qRotation;
        m_pose.result = vr::TrackingResult_Running_OK;
        m_pose.poseIsValid = true;
        m_pose.deviceIsConnected = true;

        const int idx = (m_role == vr::TrackedControllerRole_LeftHand) ? 0 : 1;

        if (m_unObjectId != vr::k_unTrackedDeviceIndexInvalid)
        {
            vr::VRServerDriverHost()->TrackedDevicePoseUpdated(m_unObjectId, m_pose, sizeof(m_pose));

            const bool trigger = (s.trigger[idx] > 0.5f) || (s.buttons[idx] & (1u << 0));
            const bool grip = (s.buttons[idx] & (1u << 1)) != 0;
            vr::VRDriverInput()->UpdateBooleanComponent(m_trigger, trigger, 0.0);
            vr::VRDriverInput()->UpdateBooleanComponent(m_grip, grip, 0.0);
        }
    }

private:
    vr::ETrackedControllerRole m_role;
    std::string m_serial;
    vr::PropertyContainerHandle_t m_ulPropertyContainer = vr::k_ulInvalidPropertyContainer;
    uint32_t m_unObjectId = vr::k_unTrackedDeviceIndexInvalid;
    vr::DriverPose_t m_pose = {0};
    vr::VRInputComponentHandle_t m_trigger = 0;
    vr::VRInputComponentHandle_t m_grip = 0;
};

// --------------------------------------------------------------------------
// Server tracked-device provider (the driver entry point SteamVR talks to)
// --------------------------------------------------------------------------

class CServerDriver : public vr::IServerTrackedDeviceProvider
{
public:
    vr::EVRInitError Init(vr::IVRDriverContext* pContext) override
    {
        VR_INIT_SERVER_DRIVER_CONTEXT(pContext);

        // Open (or create) the shared-memory block the companion writes to.
        m_hMap = CreateFileMappingA(INVALID_HANDLE_VALUE, nullptr, PAGE_READWRITE,
                                    0, ROBOXVR_SHARED_MEM_SIZE, ROBOXVR_SHARED_MEM_NAME);
        if (m_hMap)
        {
            m_pShared = static_cast<RobloxVRSharedState*>(
                MapViewOfFile(m_hMap, FILE_MAP_ALL_ACCESS, 0, 0, ROBOXVR_SHARED_MEM_SIZE));
            if (m_pShared)
                std::memset(m_pShared, 0, sizeof(RobloxVRSharedState));
        }

        // Register our devices. HMD is mandatory; controllers are best-effort.
        vr::VRServerDriverHost()->TrackedDeviceAdded("ROBLOXVR-EMU-HMD", vr::TrackedDeviceClass_HMD, &m_hmd);
        vr::VRServerDriverHost()->TrackedDeviceAdded("ROBLOXVR-EMU-LEFT", vr::TrackedDeviceClass_Controller, &m_left);
        vr::VRServerDriverHost()->TrackedDeviceAdded("ROBLOXVR-EMU-RIGHT", vr::TrackedDeviceClass_Controller, &m_right);

        return vr::VRInitError_None;
    }

    void Cleanup() override
    {
        if (m_pShared)
        {
            UnmapViewOfFile(m_pShared);
            m_pShared = nullptr;
        }
        if (m_hMap)
        {
            CloseHandle(m_hMap);
            m_hMap = nullptr;
        }
        VR_CLEANUP_SERVER_DRIVER_CONTEXT();
    }

    const char* const* GetInterfaceVersions() override { return vr::k_InterfaceVersions; }

    void RunFrame() override
    {
        RobloxVRSharedState s;
        if (m_pShared)
            s = *m_pShared;
        else
            std::memset(&s, 0, sizeof(s));

        m_hmd.UpdateFromShared(s);
        const vr::DriverPose_t hmdPose = m_hmd.GetPose();
        m_left.UpdateFromShared(s, hmdPose);
        m_right.UpdateFromShared(s, hmdPose);
    }

    bool ShouldBlockStandbyMode() override { return false; }
    void EnterStandby() override {}
    void LeaveStandby() override {}

private:
    CHMDDevice m_hmd;
    CControllerDevice m_left{ vr::TrackedControllerRole_LeftHand, "ROBLOXVR-EMU-LEFT" };
    CControllerDevice m_right{ vr::TrackedControllerRole_RightHand, "ROBLOXVR-EMU-RIGHT" };
    HANDLE m_hMap = nullptr;
    RobloxVRSharedState* m_pShared = nullptr;
};

} // namespace

// --------------------------------------------------------------------------
// Exported factory -- SteamVR calls this to get the server provider.
// --------------------------------------------------------------------------

VR_INTERFACE void* HmdDriverFactory(const char* pInterfaceAndVersion, void* pReturnCallback)
{
    (void)pReturnCallback;
    if (!strcmp(vr::IServerTrackedDeviceProvider_Version, pInterfaceAndVersion))
    {
        static CServerDriver g_serverDriver;
        return &g_serverDriver;
    }
    return nullptr;
}
