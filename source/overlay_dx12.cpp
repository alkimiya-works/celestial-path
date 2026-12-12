/* Celestial Path -- Standalone DX12 Present/SwapChain + Dear ImGui Celestial Atlas overlay (PoC #1.5, PoC #2 run panel).
 *
 * Designed for clean coexistence with ReShade (bin64\dxgi.dll), Streamline / DLSS Frame Generation,
 * AMD FSR Frame Generation, and third-party ASI overlays:
 *   - Hooks IDXGISwapChain::Present, IDXGISwapChain::ResizeBuffers, and ID3D12CommandQueue::ExecuteCommandLists
 *     only after CrimsonDesert.exe's FrameLoop has ticked (never inside DllMain).
 *   - Captures the DIRECT command queue whose parent ID3D12Device matches the game's active SwapChain.
 *   - Uses native SwapChain RTV format (non-typeless mapped) to stay HDR/RenoDX compatible.
 *   - Synchronizes each backbuffer command allocator with a per-frame GPU fence value to avoid TDRs.
 *   - Loads high-resolution star-chart PNG/JPG artwork via Windows Imaging Component (WIC) into a
 *     DX12 SRV descriptor heap, with automatic procedural ImDrawList fallback if artwork is absent.
 *   - Zero GPU/CPU draw work and zero WndProc input interception while the Atlas UI is closed.
 *
 * Must be compiled with -DWIDL_EXPLICIT_AGGREGATE_RETURNS on x86_64-windows-gnu so MinGW-w64 DX12
 * headers match MSVC's hidden-return-pointer COM ABI for aggregate-returning methods.
 */
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <d3d12.h>
#include <dxgi1_4.h>
#include <wincodec.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

#include "MinHook.h"
#include "imgui.h"
#include "imgui_impl_win32.h"
#include "imgui_impl_dx12.h"
#include "overlay_bridge.h"

#ifdef CP_HAS_EMBEDDED_ATLAS_BG
#include "embedded_atlas_bg.h"
#endif

extern IMGUI_IMPL_API LRESULT ImGui_ImplWin32_WndProcHandler(HWND hWnd, UINT msg, WPARAM wParam, LPARAM lParam);

namespace {

constexpr uint32_t kMaxBackBuffers = 8;
constexpr uint32_t kSrvHeapCapacity = 64;
constexpr float kPi = 3.14159265358979323846f;

typedef BOOL(WINAPI *SetCursorPosFn)(int x, int y);
typedef BOOL(WINAPI *ClipCursorFn)(const RECT *rect);
typedef HRESULT(STDMETHODCALLTYPE *PresentFn)(IDXGISwapChain *sc, UINT sync_interval, UINT flags);
typedef HRESULT(STDMETHODCALLTYPE *Present1Fn)(IDXGISwapChain1 *sc, UINT sync_interval, UINT flags,
                                               const DXGI_PRESENT_PARAMETERS *present_params);
typedef HRESULT(STDMETHODCALLTYPE *ResizeBuffersFn)(IDXGISwapChain *sc, UINT buffer_count, UINT width, UINT height,
                                                    DXGI_FORMAT new_format, UINT swap_chain_flags);
typedef HRESULT(STDMETHODCALLTYPE *ResizeBuffers1Fn)(IDXGISwapChain3 *sc, UINT buffer_count, UINT width, UINT height,
                                                     DXGI_FORMAT format, UINT swap_chain_flags,
                                                     const UINT *creation_node_mask, IUnknown *const *present_queue);
typedef void(STDMETHODCALLTYPE *ExecuteCommandListsFn)(ID3D12CommandQueue *queue, UINT num_lists,
                                                       ID3D12CommandList *const *lists);

struct FrameContext {
    ID3D12CommandAllocator *allocator = nullptr;
    ID3D12Resource *back_buffer = nullptr;
    D3D12_CPU_DESCRIPTOR_HANDLE rtv_handle = {};
    UINT64 fence_value = 0;
};

struct SrvHeapAllocator {
    ID3D12DescriptorHeap *heap = nullptr;
    D3D12_CPU_DESCRIPTOR_HANDLE cpu_start = {};
    D3D12_GPU_DESCRIPTOR_HANDLE gpu_start = {};
    UINT descriptor_size = 0;
    bool used[kSrvHeapCapacity] = {};
    CRITICAL_SECTION lock = {};
    bool lock_init = false;

    void init(ID3D12Device *device, ID3D12DescriptorHeap *h) {
        if (!lock_init) {
            InitializeCriticalSection(&lock);
            lock_init = true;
        }
        EnterCriticalSection(&lock);
        heap = h;
        cpu_start = h->GetCPUDescriptorHandleForHeapStart();
        gpu_start = h->GetGPUDescriptorHandleForHeapStart();
        descriptor_size = device->GetDescriptorHandleIncrementSize(D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV);
        memset(used, 0, sizeof(used));
        LeaveCriticalSection(&lock);
    }

    bool alloc(D3D12_CPU_DESCRIPTOR_HANDLE *out_cpu, D3D12_GPU_DESCRIPTOR_HANDLE *out_gpu) {
        EnterCriticalSection(&lock);
        for (uint32_t i = 0; i < kSrvHeapCapacity; ++i) {
            if (!used[i]) {
                used[i] = true;
                out_cpu->ptr = cpu_start.ptr + (SIZE_T)i * descriptor_size;
                out_gpu->ptr = gpu_start.ptr + (UINT64)i * descriptor_size;
                LeaveCriticalSection(&lock);
                return true;
            }
        }
        LeaveCriticalSection(&lock);
        return false;
    }

    void free(D3D12_CPU_DESCRIPTOR_HANDLE cpu_handle) {
        if (!lock_init || descriptor_size == 0 || cpu_handle.ptr < cpu_start.ptr) return;
        EnterCriticalSection(&lock);
        SIZE_T idx = (cpu_handle.ptr - cpu_start.ptr) / descriptor_size;
        if (idx < kSrvHeapCapacity) used[idx] = false;
        LeaveCriticalSection(&lock);
    }
};

struct AtlasNode {
    const char *id;
    const char *title;
    const char *subtitle;
    const char *tier_roman;
    const char *lore;
    const char *modifiers[3];
    float norm_x; /* 0..1 on canvas */
    float norm_y;
    uint32_t action;           /* CpUiAction */
    uint32_t target_field_key; /* 1, 200, 300 */
    bool use_abyss_preset;
    bool locked;
    uint32_t accent_rgba; /* IM_COL32(r,g,b,a) */
    uint32_t run_profile; /* CpRunProfile of the auto-started Chronicle run */
    bool auto_start;      /* start a Chronicle run after arrival (PoC #2) */
};

static const AtlasNode kAtlasNodes[] = {
    {
        "hub_library",
        "Great Library of the Abyss",
        "Primary Anchor  |  MainField (1)",
        "HUB",
        "Alustin's sanctuary above the void. Return safely to your recorded MainField coordinates with full NPC and merchant interactions restored.",
        {"Save-Neutral Return Anchor", "Restores MainField NPCs & Merchants", "No Inventory Rollback"},
        0.50f, 0.50f,
        CP_UI_ACTION_RETURN_MAIN, 1u, false, false,
        IM_COL32(238, 198, 114, 255),
        CP_RUN_PROFILE_STANDARD, false
    },
    {
        "outskirts_200",
        "Fractured Pywel Outskirts",
        "Current Location  |  RoguelikeField (200)",
        "I",
        "Opens a twisted mirror of your current outdoor location. Vanilla NPCs and story triggers are stripped away while ground looting remains active.",
        {"Primary PoE Mapping Field (200)", "Ground Looting Enabled (_isLootable=1)", "Save-Blocked & Auto-Spawn Disabled"},
        0.31f, 0.36f,
        CP_UI_ACTION_ENTER_FIELD_HERE, 200u, false, false,
        IM_COL32(102, 224, 255, 255),
        CP_RUN_PROFILE_STANDARD, false
    },
    {
        "crimson_siege_300",
        "Crimson Siege Rift",
        "Current Location  |  BossRushField (300)",
        "II",
        "An unforgiving instance fracture at your current coordinates with instant-revive disabled, suited for hardcore gauntlets and apex boss fights.",
        {"Hardcore Trial Field (300)", "Instant Revive Disabled", "Region Alerts Suppressed"},
        0.69f, 0.36f,
        CP_UI_ACTION_ENTER_FIELD_HERE, 300u, false, false,
        IM_COL32(236, 108, 96, 255),
        CP_RUN_PROFILE_STANDARD, false
    },
    {
        "abyss_sky_200",
        "Echoes of the Abyss Sky",
        "Garden of Trials  |  RoguelikeField (200)",
        "II",
        "Channels the Astrolabe directly to the suspended Abyss islands above Pywel as a clean lootable combat instance.",
        {"Abyss Preset [-10661, 1801, -3881]", "Primary Mapping Field (200)", "Save-Blocked Instance"},
        0.32f, 0.67f,
        CP_UI_ACTION_ENTER_FIELD_POS, 200u, true, false,
        IM_COL32(126, 212, 240, 255),
        CP_RUN_PROFILE_STANDARD, false
    },
    {
        "garden_apex_300",
        "Garden of Trials - Apex Rift",
        "Garden of Trials  |  BossRushField (300)",
        "III",
        "Opens the Garden of Trials entrance inside the BossRush instance shell for high-stakes single-life boss encounters.",
        {"Abyss Preset [-10661, 1801, -3881]", "Hardcore BossRush Field (300)", "No Instant Revive"},
        0.68f, 0.67f,
        CP_UI_ACTION_ENTER_FIELD_POS, 300u, true, false,
        IM_COL32(230, 148, 84, 255),
        CP_RUN_PROFILE_STANDARD, false
    },
    {
        "umbra_horizon",
        "Umbra's Shattered Horizon",
        "Twisted Chronicle  |  RoguelikeField (200)  |  PoC #2",
        "V",
        "An unstable Tier V fracture at your current location. Bandit warbands march with twisted soldiers of allied banners; "
        "purge every pack to draw out the warband leader, then claim the relic cache it guards.",
        {"Multi-Pack Purge + Map Boss (auto-start)", "Twisted Allies Turn Hostile (run-scoped)", "Ground Loot Payout on Boss Kill"},
        0.50f, 0.19f,
        CP_UI_ACTION_ENTER_FIELD_HERE, 200u, false, false,
        IM_COL32(174, 128, 224, 255),
        CP_RUN_PROFILE_TWISTED, true
    }
};

static const int kAtlasEdges[][2] = {
    {0, 1}, {0, 2}, {0, 3}, {0, 4},
    {1, 5}, {2, 5}, {1, 3}, {2, 4}
};

/* Global overlay runtime state */
static wchar_t g_asi_dir[MAX_PATH] = {};
static volatile LONG g_overlay_enabled = 0;
static volatile LONG g_started = 0;
static volatile LONG g_game_tick_seen = 0;
static volatile LONG g_hooks_installed = 0;
static volatile LONG g_atlas_open = 0;
static volatile LONG g_pending_toggle = 0;
static volatile LONG g_pending_set_state = -1; /* -1=none, 0=close, 1=open */
static volatile LONG g_present_frames = 0;
static volatile LONG g_rendered_frames = 0;
static volatile LONG g_resize_count = 0;
static volatile LONG g_init_failed = 0;

static PresentFn g_orig_present = nullptr;
static Present1Fn g_orig_present1 = nullptr;
static ResizeBuffersFn g_orig_resize_buffers = nullptr;
static ResizeBuffers1Fn g_orig_resize_buffers1 = nullptr;
static ExecuteCommandListsFn g_orig_execute_cmd_lists = nullptr;
static SetCursorPosFn g_orig_set_cursor_pos = nullptr;
static ClipCursorFn g_orig_clip_cursor = nullptr;
static thread_local bool t_in_present = false;
static thread_local bool t_in_resize = false;
static float g_ui_scale = 1.0f;

static CRITICAL_SECTION g_render_lock = {};
static CRITICAL_SECTION g_state_lock = {};
static bool g_locks_ready = false;

static CpOverlaySnapshot g_snapshot = {};
static CpOverlayLaunchRequest g_pending_launch = {};
static bool g_has_pending_launch = false;

/* Active DX12 objects */
static IDXGISwapChain *g_swap_chain = nullptr;
static HWND g_hwnd = nullptr;
static WNDPROC g_orig_wndproc = nullptr;
static ID3D12Device *g_device = nullptr;
static ID3D12CommandQueue *g_cmd_queue = nullptr;
static ID3D12DescriptorHeap *g_rtv_heap = nullptr;
static ID3D12DescriptorHeap *g_srv_heap = nullptr;
static SrvHeapAllocator g_srv_alloc = {};
static ID3D12GraphicsCommandList *g_cmd_list = nullptr;
static ID3D12Fence *g_fence = nullptr;
static HANDLE g_fence_event = nullptr;
static UINT64 g_fence_next_value = 0;

static FrameContext g_frames[kMaxBackBuffers] = {};
static uint32_t g_buffer_count = 0;
static uint32_t g_width = 0;
static uint32_t g_height = 0;
static DXGI_FORMAT g_rtv_format = DXGI_FORMAT_R8G8B8A8_UNORM;
static bool g_imgui_ready = false;
static bool g_rtvs_valid = false;
static bool g_tex_attempted = false;

/* High-res star-chart SRV texture */
static ID3D12Resource *g_atlas_tex = nullptr;
static D3D12_CPU_DESCRIPTOR_HANDLE g_atlas_tex_cpu = {};
static D3D12_GPU_DESCRIPTOR_HANDLE g_atlas_tex_gpu = {};
static uint32_t g_atlas_tex_w = 0;
static uint32_t g_atlas_tex_h = 0;

/* Interactive Atlas UI state (render thread only) */
static int g_selected_node = 1; /* Default to Fractured Pywel Outskirts (Field 200) */
static float g_atlas_zoom = 1.0f;
static ImVec2 g_atlas_pan = ImVec2(0.0f, 0.0f);
static bool g_was_open_last_frame = false;

void ensure_locks() {
    if (!g_locks_ready) {
        InitializeCriticalSection(&g_render_lock);
        InitializeCriticalSection(&g_state_lock);
        g_locks_ready = true;
    }
}

void log_module_for_addr(const char *label, void *addr) {
    HMODULE mod = nullptr;
    wchar_t path[MAX_PATH] = {};
    if (addr && GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                                   (LPCWSTR)addr, &mod) &&
        GetModuleFileNameW(mod, path, MAX_PATH) > 0) {
        const wchar_t *base = wcsrchr(path, L'\\');
        base = base ? base + 1 : path;
        char utf8[260] = {};
        WideCharToMultiByte(CP_UTF8, 0, base, -1, utf8, (int)sizeof(utf8), nullptr, nullptr);
        uintptr_t rva = (uintptr_t)addr - (uintptr_t)mod;
        cp_core_log("Overlay DX12: %s = %p (%s+0x%llX).", label, addr, utf8, (unsigned long long)rva);
    } else {
        cp_core_log("Overlay DX12: %s = %p (unknown module).", label, addr);
    }
}

void imgui_srv_alloc(ImGui_ImplDX12_InitInfo *, D3D12_CPU_DESCRIPTOR_HANDLE *out_cpu, D3D12_GPU_DESCRIPTOR_HANDLE *out_gpu) {
    if (!g_srv_alloc.alloc(out_cpu, out_gpu)) {
        out_cpu->ptr = 0;
        out_gpu->ptr = 0;
    }
}

void imgui_srv_free(ImGui_ImplDX12_InitInfo *, D3D12_CPU_DESCRIPTOR_HANDLE cpu_handle, D3D12_GPU_DESCRIPTOR_HANDLE) {
    g_srv_alloc.free(cpu_handle);
}

void wait_for_gpu_idle() {
    if (!g_cmd_queue || !g_fence || !g_fence_event) return;
    UINT64 target = ++g_fence_next_value;
    if (SUCCEEDED(g_cmd_queue->Signal(g_fence, target))) {
        if (g_fence->GetCompletedValue() < target) {
            if (SUCCEEDED(g_fence->SetEventOnCompletion(target, g_fence_event))) {
                WaitForSingleObject(g_fence_event, 2000);
            }
        }
    }
}

void release_backbuffers() {
    for (uint32_t i = 0; i < kMaxBackBuffers; ++i) {
        if (g_frames[i].back_buffer) {
            g_frames[i].back_buffer->Release();
            g_frames[i].back_buffer = nullptr;
        }
    }
    g_rtvs_valid = false;
}

bool create_backbuffer_rtvs(IDXGISwapChain *sc) {
    release_backbuffers();
    DXGI_SWAP_CHAIN_DESC desc = {};
    if (FAILED(sc->GetDesc(&desc))) return false;
    g_buffer_count = desc.BufferCount;
    if (g_buffer_count == 0 || g_buffer_count > kMaxBackBuffers) g_buffer_count = kMaxBackBuffers;
    g_width = desc.BufferDesc.Width;
    g_height = desc.BufferDesc.Height;
    g_rtv_format = (DXGI_FORMAT)cp_dxgi_format_non_typeless((uint32_t)desc.BufferDesc.Format);

    UINT rtv_inc = g_device->GetDescriptorHandleIncrementSize(D3D12_DESCRIPTOR_HEAP_TYPE_RTV);
    D3D12_CPU_DESCRIPTOR_HANDLE rtv_start = g_rtv_heap->GetCPUDescriptorHandleForHeapStart();

    D3D12_RENDER_TARGET_VIEW_DESC rtv_desc = {};
    rtv_desc.Format = g_rtv_format;
    rtv_desc.ViewDimension = D3D12_RTV_DIMENSION_TEXTURE2D;
    rtv_desc.Texture2D.MipSlice = 0;
    rtv_desc.Texture2D.PlaneSlice = 0;

    for (uint32_t i = 0; i < g_buffer_count; ++i) {
        ID3D12Resource *bb = nullptr;
        if (FAILED(sc->GetBuffer(i, IID_PPV_ARGS(&bb))) || !bb) {
            release_backbuffers();
            return false;
        }
        g_frames[i].back_buffer = bb;
        g_frames[i].rtv_handle.ptr = rtv_start.ptr + (SIZE_T)i * rtv_inc;
        g_device->CreateRenderTargetView(bb, &rtv_desc, g_frames[i].rtv_handle);
    }
    g_rtvs_valid = true;
    return true;
}

bool load_image_rgba_wic(const wchar_t *file_path, uint8_t **out_rgba, uint32_t *out_w, uint32_t *out_h) {
    *out_rgba = nullptr;
    *out_w = 0;
    *out_h = 0;

    HRESULT com_hr = CoInitializeEx(nullptr, COINIT_MULTITHREADED);
    bool should_uninit = (com_hr == S_OK || com_hr == S_FALSE);

    IWICImagingFactory *factory = nullptr;
    IWICBitmapDecoder *decoder = nullptr;
    IWICBitmapFrameDecode *frame = nullptr;
    IWICFormatConverter *converter = nullptr;
    UINT w = 0, h = 0;
    bool ok = false;

    HRESULT hr = CoCreateInstance(CLSID_WICImagingFactory, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(&factory));
    if (FAILED(hr) || !factory) goto cleanup;

    hr = factory->CreateDecoderFromFilename(file_path, nullptr, GENERIC_READ, WICDecodeMetadataCacheOnLoad, &decoder);
    if (FAILED(hr) || !decoder) goto cleanup;

    hr = decoder->GetFrame(0, &frame);
    if (FAILED(hr) || !frame) goto cleanup;

    hr = frame->GetSize(&w, &h);
    if (FAILED(hr) || w == 0 || h == 0 || w > 8192 || h > 8192) goto cleanup;

    hr = factory->CreateFormatConverter(&converter);
    if (FAILED(hr) || !converter) goto cleanup;

    hr = converter->Initialize(frame, GUID_WICPixelFormat32bppRGBA, WICBitmapDitherTypeNone, nullptr, 0.0,
                               WICBitmapPaletteTypeCustom);
    if (FAILED(hr)) goto cleanup;

    {
        SIZE_T stride = (SIZE_T)w * 4u;
        SIZE_T total = stride * (SIZE_T)h;
        uint8_t *buf = (uint8_t *)HeapAlloc(GetProcessHeap(), 0, total);
        if (!buf) goto cleanup;
        hr = converter->CopyPixels(nullptr, (UINT)stride, (UINT)total, buf);
        if (FAILED(hr)) {
            HeapFree(GetProcessHeap(), 0, buf);
            goto cleanup;
        }
        *out_rgba = buf;
        *out_w = (uint32_t)w;
        *out_h = (uint32_t)h;
        ok = true;
    }

cleanup:
    if (converter) converter->Release();
    if (frame) frame->Release();
    if (decoder) decoder->Release();
    if (factory) factory->Release();
    if (should_uninit) CoUninitialize();
    return ok;
}

bool load_image_rgba_wic_memory(const uint8_t *bytes, size_t byte_len, uint8_t **out_rgba, uint32_t *out_w, uint32_t *out_h) {
    *out_rgba = nullptr;
    *out_w = 0;
    *out_h = 0;
    if (!bytes || byte_len == 0 || byte_len > 64u * 1024u * 1024u) return false;

    HRESULT com_hr = CoInitializeEx(nullptr, COINIT_MULTITHREADED);
    bool should_uninit = (com_hr == S_OK || com_hr == S_FALSE);

    IWICImagingFactory *factory = nullptr;
    IWICStream *stream = nullptr;
    IWICBitmapDecoder *decoder = nullptr;
    IWICBitmapFrameDecode *frame = nullptr;
    IWICFormatConverter *converter = nullptr;
    UINT w = 0, h = 0;
    bool ok = false;

    HRESULT hr = CoCreateInstance(CLSID_WICImagingFactory, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(&factory));
    if (FAILED(hr) || !factory) goto cleanup;

    hr = factory->CreateStream(&stream);
    if (FAILED(hr) || !stream) goto cleanup;

    hr = stream->InitializeFromMemory(const_cast<BYTE *>(static_cast<const BYTE *>(bytes)), (DWORD)byte_len);
    if (FAILED(hr)) goto cleanup;

    hr = factory->CreateDecoderFromStream(stream, nullptr, WICDecodeMetadataCacheOnLoad, &decoder);
    if (FAILED(hr) || !decoder) goto cleanup;

    hr = decoder->GetFrame(0, &frame);
    if (FAILED(hr) || !frame) goto cleanup;

    hr = frame->GetSize(&w, &h);
    if (FAILED(hr) || w == 0 || h == 0 || w > 8192 || h > 8192) goto cleanup;

    hr = factory->CreateFormatConverter(&converter);
    if (FAILED(hr) || !converter) goto cleanup;

    hr = converter->Initialize(frame, GUID_WICPixelFormat32bppRGBA, WICBitmapDitherTypeNone, nullptr, 0.0,
                               WICBitmapPaletteTypeCustom);
    if (FAILED(hr)) goto cleanup;

    {
        SIZE_T stride = (SIZE_T)w * 4u;
        SIZE_T total = stride * (SIZE_T)h;
        uint8_t *buf = (uint8_t *)HeapAlloc(GetProcessHeap(), 0, total);
        if (!buf) goto cleanup;
        hr = converter->CopyPixels(nullptr, (UINT)stride, (UINT)total, buf);
        if (FAILED(hr)) {
            HeapFree(GetProcessHeap(), 0, buf);
            goto cleanup;
        }
        *out_rgba = buf;
        *out_w = (uint32_t)w;
        *out_h = (uint32_t)h;
        ok = true;
    }

cleanup:
    if (converter) converter->Release();
    if (frame) frame->Release();
    if (decoder) decoder->Release();
    if (stream) stream->Release();
    if (factory) factory->Release();
    if (should_uninit) CoUninitialize();
    return ok;
}

bool upload_rgba_texture_dx12(const uint8_t *rgba, uint32_t width, uint32_t height,
                              ID3D12Resource **out_tex,
                              D3D12_CPU_DESCRIPTOR_HANDLE *out_cpu,
                              D3D12_GPU_DESCRIPTOR_HANDLE *out_gpu) {
    if (!g_device || !g_cmd_queue || !rgba || width == 0 || height == 0) return false;

    D3D12_HEAP_PROPERTIES default_heap = {};
    default_heap.Type = D3D12_HEAP_TYPE_DEFAULT;
    default_heap.CPUPageProperty = D3D12_CPU_PAGE_PROPERTY_UNKNOWN;
    default_heap.MemoryPoolPreference = D3D12_MEMORY_POOL_UNKNOWN;

    D3D12_RESOURCE_DESC tex_desc = {};
    tex_desc.Dimension = D3D12_RESOURCE_DIMENSION_TEXTURE2D;
    tex_desc.Alignment = 0;
    tex_desc.Width = width;
    tex_desc.Height = height;
    tex_desc.DepthOrArraySize = 1;
    tex_desc.MipLevels = 1;
    tex_desc.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
    tex_desc.SampleDesc.Count = 1;
    tex_desc.SampleDesc.Quality = 0;
    tex_desc.Layout = D3D12_TEXTURE_LAYOUT_UNKNOWN;
    tex_desc.Flags = D3D12_RESOURCE_FLAG_NONE;

    ID3D12Resource *tex = nullptr;
    if (FAILED(g_device->CreateCommittedResource(&default_heap, D3D12_HEAP_FLAG_NONE, &tex_desc,
                                                 D3D12_RESOURCE_STATE_COPY_DEST, nullptr, IID_PPV_ARGS(&tex))) || !tex) {
        return false;
    }

    UINT upload_pitch = ((width * 4u) + D3D12_TEXTURE_DATA_PITCH_ALIGNMENT - 1u) & ~(D3D12_TEXTURE_DATA_PITCH_ALIGNMENT - 1u);
    UINT64 upload_size = (UINT64)upload_pitch * (UINT64)height;

    D3D12_HEAP_PROPERTIES upload_heap = {};
    upload_heap.Type = D3D12_HEAP_TYPE_UPLOAD;
    upload_heap.CPUPageProperty = D3D12_CPU_PAGE_PROPERTY_UNKNOWN;
    upload_heap.MemoryPoolPreference = D3D12_MEMORY_POOL_UNKNOWN;

    D3D12_RESOURCE_DESC buf_desc = {};
    buf_desc.Dimension = D3D12_RESOURCE_DIMENSION_BUFFER;
    buf_desc.Alignment = 0;
    buf_desc.Width = upload_size;
    buf_desc.Height = 1;
    buf_desc.DepthOrArraySize = 1;
    buf_desc.MipLevels = 1;
    buf_desc.Format = DXGI_FORMAT_UNKNOWN;
    buf_desc.SampleDesc.Count = 1;
    buf_desc.Layout = D3D12_TEXTURE_LAYOUT_ROW_MAJOR;

    ID3D12Resource *upload_buf = nullptr;
    ID3D12CommandAllocator *up_alloc = nullptr;
    ID3D12GraphicsCommandList *up_list = nullptr;
    ID3D12Fence *up_fence = nullptr;
    HANDLE up_event = nullptr;
    bool ok = false;

    if (FAILED(g_device->CreateCommittedResource(&upload_heap, D3D12_HEAP_FLAG_NONE, &buf_desc,
                                                 D3D12_RESOURCE_STATE_GENERIC_READ, nullptr, IID_PPV_ARGS(&upload_buf))) || !upload_buf) {
        goto done;
    }

    {
        void *mapped = nullptr;
        D3D12_RANGE read_range = {0, 0};
        if (FAILED(upload_buf->Map(0, &read_range, &mapped)) || !mapped) goto done;
        for (uint32_t y = 0; y < height; ++y) {
            memcpy((uint8_t *)mapped + (SIZE_T)y * upload_pitch, rgba + (SIZE_T)y * width * 4u, (SIZE_T)width * 4u);
        }
        upload_buf->Unmap(0, nullptr);
    }

    if (FAILED(g_device->CreateCommandAllocator(D3D12_COMMAND_LIST_TYPE_DIRECT, IID_PPV_ARGS(&up_alloc))) || !up_alloc) goto done;
    if (FAILED(g_device->CreateCommandList(0, D3D12_COMMAND_LIST_TYPE_DIRECT, up_alloc, nullptr, IID_PPV_ARGS(&up_list))) || !up_list) goto done;
    if (FAILED(g_device->CreateFence(0, D3D12_FENCE_FLAG_NONE, IID_PPV_ARGS(&up_fence))) || !up_fence) goto done;
    up_event = CreateEventW(nullptr, FALSE, FALSE, nullptr);
    if (!up_event) goto done;

    {
        D3D12_TEXTURE_COPY_LOCATION src_loc = {};
        src_loc.pResource = upload_buf;
        src_loc.Type = D3D12_TEXTURE_COPY_TYPE_PLACED_FOOTPRINT;
        src_loc.PlacedFootprint.Offset = 0;
        src_loc.PlacedFootprint.Footprint.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
        src_loc.PlacedFootprint.Footprint.Width = width;
        src_loc.PlacedFootprint.Footprint.Height = height;
        src_loc.PlacedFootprint.Footprint.Depth = 1;
        src_loc.PlacedFootprint.Footprint.RowPitch = upload_pitch;

        D3D12_TEXTURE_COPY_LOCATION dst_loc = {};
        dst_loc.pResource = tex;
        dst_loc.Type = D3D12_TEXTURE_COPY_TYPE_SUBRESOURCE_INDEX;
        dst_loc.SubresourceIndex = 0;

        up_list->CopyTextureRegion(&dst_loc, 0, 0, 0, &src_loc, nullptr);

        D3D12_RESOURCE_BARRIER barrier = {};
        barrier.Type = D3D12_RESOURCE_BARRIER_TYPE_TRANSITION;
        barrier.Transition.pResource = tex;
        barrier.Transition.Subresource = D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES;
        barrier.Transition.StateBefore = D3D12_RESOURCE_STATE_COPY_DEST;
        barrier.Transition.StateAfter = D3D12_RESOURCE_STATE_PIXEL_SHADER_RESOURCE;
        up_list->ResourceBarrier(1, &barrier);

        if (FAILED(up_list->Close())) goto done;
        ID3D12CommandList *lists[1] = {up_list};
        if (g_orig_execute_cmd_lists) {
            g_orig_execute_cmd_lists(g_cmd_queue, 1, lists);
        } else {
            g_cmd_queue->ExecuteCommandLists(1, lists);
        }
        if (FAILED(g_cmd_queue->Signal(up_fence, 1))) goto done;
        if (up_fence->GetCompletedValue() < 1) {
            if (SUCCEEDED(up_fence->SetEventOnCompletion(1, up_event))) {
                WaitForSingleObject(up_event, 5000);
            }
        }
    }

    if (!g_srv_alloc.alloc(out_cpu, out_gpu)) goto done;
    {
        D3D12_SHADER_RESOURCE_VIEW_DESC srv_desc = {};
        srv_desc.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
        srv_desc.ViewDimension = D3D12_SRV_DIMENSION_TEXTURE2D;
        srv_desc.Shader4ComponentMapping = D3D12_DEFAULT_SHADER_4_COMPONENT_MAPPING;
        srv_desc.Texture2D.MipLevels = 1;
        g_device->CreateShaderResourceView(tex, &srv_desc, *out_cpu);
    }

    *out_tex = tex;
    tex = nullptr; /* Ownership transferred */
    ok = true;

done:
    if (up_event) CloseHandle(up_event);
    if (up_fence) up_fence->Release();
    if (up_list) up_list->Release();
    if (up_alloc) up_alloc->Release();
    if (upload_buf) upload_buf->Release();
    if (tex) tex->Release();
    return ok;
}

void try_load_atlas_background_texture() {
    if (g_tex_attempted || !g_asi_dir[0]) return;
    g_tex_attempted = true;

    const wchar_t *candidates[] = {
        L"\\CelestialPath\\celestial_atlas_bg.png",
        L"\\assets\\celestial_atlas_bg.png",
        L"\\celestial_atlas_bg.png",
        L"\\CelestialPath\\celestial_atlas_bg.jpg",
        L"\\assets\\celestial_atlas_bg.jpg",
        L"\\celestial_atlas_bg.jpg"
    };
    for (const wchar_t *rel : candidates) {
        wchar_t full[MAX_PATH] = {};
        _snwprintf(full, MAX_PATH - 1, L"%ls%ls", g_asi_dir, rel);
        if (GetFileAttributesW(full) == INVALID_FILE_ATTRIBUTES) continue;
        uint8_t *rgba = nullptr;
        uint32_t w = 0, h = 0;
        if (load_image_rgba_wic(full, &rgba, &w, &h)) {
            bool uploaded = upload_rgba_texture_dx12(rgba, w, h, &g_atlas_tex, &g_atlas_tex_cpu, &g_atlas_tex_gpu);
            HeapFree(GetProcessHeap(), 0, rgba);
            if (uploaded) {
                g_atlas_tex_w = w;
                g_atlas_tex_h = h;
                cp_core_log("Overlay DX12: loaded disk Atlas SRV texture (%ux%u, gpu=0x%llX).",
                            w, h, (unsigned long long)g_atlas_tex_gpu.ptr);
                return;
            }
            cp_core_log("Overlay DX12: decoded disk Atlas image (%ux%u) but DX12 SRV upload failed; trying fallback.", w, h);
        }
    }

#ifdef CP_HAS_EMBEDDED_ATLAS_BG
    {
        uint8_t *rgba = nullptr;
        uint32_t w = 0, h = 0;
        if (load_image_rgba_wic_memory(kEmbeddedAtlasBgPng, kEmbeddedAtlasBgPng_size, &rgba, &w, &h)) {
            bool uploaded = upload_rgba_texture_dx12(rgba, w, h, &g_atlas_tex, &g_atlas_tex_cpu, &g_atlas_tex_gpu);
            HeapFree(GetProcessHeap(), 0, rgba);
            if (uploaded) {
                g_atlas_tex_w = w;
                g_atlas_tex_h = h;
                cp_core_log("Overlay DX12: loaded embedded Atlas SRV texture (%ux%u, %zu B PNG, gpu=0x%llX).",
                            w, h, kEmbeddedAtlasBgPng_size, (unsigned long long)g_atlas_tex_gpu.ptr);
                return;
            }
            cp_core_log("Overlay DX12: decoded embedded Atlas PNG (%ux%u) but DX12 SRV upload failed.", w, h);
        } else {
            cp_core_log("Overlay DX12: WIC failed to decode embedded Atlas PNG.");
        }
    }
#endif
    cp_core_log("Overlay DX12: using procedural ImDrawList star-chart fallback.");
}

LRESULT CALLBACK hk_wndproc(HWND hwnd, UINT msg, WPARAM wparam, LPARAM lparam) {
    if (InterlockedCompareExchange(&g_atlas_open, 0, 0) != 0 && g_imgui_ready) {
        if (msg == WM_KEYDOWN && wparam == VK_ESCAPE) {
            InterlockedExchange(&g_atlas_open, 0);
            cp_core_log("Overlay UI: closed via ESC.");
            return 0;
        }
        ImGui_ImplWin32_WndProcHandler(hwnd, msg, wparam, lparam);
        switch (msg) {
        /* Always forward key-up and button-up events to the game so held keys
         * (e.g. Ctrl lantern hold from Ctrl+Alt+A) never remain stuck after closing. */
        case WM_KEYUP:
        case WM_SYSKEYUP:
        case WM_LBUTTONUP:
        case WM_RBUTTONUP:
        case WM_MBUTTONUP:
        case WM_XBUTTONUP:
            return CallWindowProcW(g_orig_wndproc, hwnd, msg, wparam, lparam);
        case WM_MOUSEMOVE:
        case WM_LBUTTONDOWN: case WM_LBUTTONDBLCLK:
        case WM_RBUTTONDOWN: case WM_RBUTTONDBLCLK:
        case WM_MBUTTONDOWN: case WM_MBUTTONDBLCLK:
        case WM_XBUTTONDOWN: case WM_XBUTTONDBLCLK:
        case WM_MOUSEWHEEL:  case WM_MOUSEHWHEEL:
        case WM_INPUT:
        case WM_KEYDOWN:
        case WM_SYSKEYDOWN:
        case WM_CHAR:
            return 0;
        case WM_SETCURSOR:
            if (LOWORD(lparam) == HTCLIENT) {
                SetCursor(LoadCursorW(nullptr, MAKEINTRESOURCEW(32512)));
                return TRUE;
            }
            break;
        default:
            break;
        }
    }
    return CallWindowProcW(g_orig_wndproc, hwnd, msg, wparam, lparam);
}

BOOL WINAPI hk_set_cursor_pos(int x, int y) {
    if (InterlockedCompareExchange(&g_atlas_open, 0, 0) != 0) {
        return TRUE;
    }
    return g_orig_set_cursor_pos(x, y);
}

BOOL WINAPI hk_clip_cursor(const RECT *rect) {
    if (InterlockedCompareExchange(&g_atlas_open, 0, 0) != 0 && rect != nullptr) {
        return g_orig_clip_cursor(nullptr);
    }
    return g_orig_clip_cursor(rect);
}

float compute_ui_scale(uint32_t height_px) {
    float s = (height_px > 0) ? ((float)height_px / 1080.0f) : 1.0f;
    if (s < 0.85f) s = 0.85f;
    if (s > 2.40f) s = 2.40f;
    return s;
}

void apply_celestial_theme(float scale) {
    ImGuiStyle &s = ImGui::GetStyle();
    s = ImGuiStyle();
    s.WindowRounding = 6.0f;
    s.ChildRounding = 5.0f;
    s.FrameRounding = 4.0f;
    s.PopupRounding = 4.0f;
    s.GrabRounding = 4.0f;
    s.WindowBorderSize = 1.5f;
    s.FrameBorderSize = 1.0f;
    s.WindowPadding = ImVec2(14.0f, 12.0f);
    s.ItemSpacing = ImVec2(10.0f, 7.0f);
    s.ScaleAllSizes(scale);

    ImVec4 *c = s.Colors;
    c[ImGuiCol_WindowBg]         = ImVec4(0.043f, 0.055f, 0.090f, 0.96f);
    c[ImGuiCol_ChildBg]          = ImVec4(0.055f, 0.070f, 0.114f, 0.92f);
    c[ImGuiCol_Border]           = ImVec4(0.765f, 0.620f, 0.345f, 0.65f);
    c[ImGuiCol_Text]             = ImVec4(0.937f, 0.910f, 0.840f, 1.00f);
    c[ImGuiCol_TextDisabled]     = ImVec4(0.580f, 0.560f, 0.510f, 1.00f);
    c[ImGuiCol_TitleBg]          = ImVec4(0.055f, 0.068f, 0.106f, 1.00f);
    c[ImGuiCol_TitleBgActive]    = ImVec4(0.078f, 0.098f, 0.153f, 1.00f);
    c[ImGuiCol_Button]           = ImVec4(0.560f, 0.420f, 0.180f, 0.85f);
    c[ImGuiCol_ButtonHovered]    = ImVec4(0.760f, 0.590f, 0.270f, 0.95f);
    c[ImGuiCol_ButtonActive]     = ImVec4(0.860f, 0.680f, 0.320f, 1.00f);
    c[ImGuiCol_FrameBg]          = ImVec4(0.090f, 0.110f, 0.170f, 0.90f);
    c[ImGuiCol_FrameBgHovered]   = ImVec4(0.130f, 0.160f, 0.240f, 0.95f);
    c[ImGuiCol_Header]           = ImVec4(0.220f, 0.280f, 0.400f, 0.70f);
    c[ImGuiCol_HeaderHovered]    = ImVec4(0.320f, 0.400f, 0.560f, 0.85f);
    c[ImGuiCol_Separator]        = ImVec4(0.765f, 0.620f, 0.345f, 0.35f);
}

bool init_dx12_imgui(IDXGISwapChain *sc) {
    if (g_imgui_ready) return true;
    if (!g_device || !g_cmd_queue || !g_hwnd) return false;

    DXGI_SWAP_CHAIN_DESC desc = {};
    if (FAILED(sc->GetDesc(&desc))) return false;
    g_buffer_count = desc.BufferCount;
    if (g_buffer_count == 0 || g_buffer_count > kMaxBackBuffers) g_buffer_count = kMaxBackBuffers;
    g_rtv_format = (DXGI_FORMAT)cp_dxgi_format_non_typeless((uint32_t)desc.BufferDesc.Format);

    D3D12_DESCRIPTOR_HEAP_DESC rtv_desc = {};
    rtv_desc.Type = D3D12_DESCRIPTOR_HEAP_TYPE_RTV;
    rtv_desc.NumDescriptors = kMaxBackBuffers;
    rtv_desc.Flags = D3D12_DESCRIPTOR_HEAP_FLAG_NONE;
    if (FAILED(g_device->CreateDescriptorHeap(&rtv_desc, IID_PPV_ARGS(&g_rtv_heap)))) return false;

    D3D12_DESCRIPTOR_HEAP_DESC srv_desc = {};
    srv_desc.Type = D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV;
    srv_desc.NumDescriptors = kSrvHeapCapacity;
    srv_desc.Flags = D3D12_DESCRIPTOR_HEAP_FLAG_SHADER_VISIBLE;
    if (FAILED(g_device->CreateDescriptorHeap(&srv_desc, IID_PPV_ARGS(&g_srv_heap)))) return false;
    g_srv_alloc.init(g_device, g_srv_heap);

    for (uint32_t i = 0; i < kMaxBackBuffers; ++i) {
        if (FAILED(g_device->CreateCommandAllocator(D3D12_COMMAND_LIST_TYPE_DIRECT, IID_PPV_ARGS(&g_frames[i].allocator)))) {
            return false;
        }
        g_frames[i].fence_value = 0;
    }

    if (FAILED(g_device->CreateCommandList(0, D3D12_COMMAND_LIST_TYPE_DIRECT, g_frames[0].allocator, nullptr,
                                           IID_PPV_ARGS(&g_cmd_list)))) {
        return false;
    }
    g_cmd_list->Close();

    if (FAILED(g_device->CreateFence(0, D3D12_FENCE_FLAG_NONE, IID_PPV_ARGS(&g_fence)))) return false;
    g_fence_event = CreateEventW(nullptr, FALSE, FALSE, nullptr);
    if (!g_fence_event) return false;

    if (!create_backbuffer_rtvs(sc)) return false;

    IMGUI_CHECKVERSION();
    ImGui::CreateContext();
    ImGuiIO &io = ImGui::GetIO();
    io.IniFilename = nullptr; /* Keep game folder clean */
    io.LogFilename = nullptr;
    io.ConfigFlags |= ImGuiConfigFlags_NavEnableKeyboard;
    g_ui_scale = compute_ui_scale(g_height);
    apply_celestial_theme(g_ui_scale);

    /* Load crisp Windows TrueType UI font scaled for native display height (1080p..5K2K). */
    {
        float font_px = 18.0f * g_ui_scale;
        if (font_px < 15.0f) font_px = 15.0f;
        if (font_px > 44.0f) font_px = 44.0f;
        const char *font_candidates[] = {
            "C:\\Windows\\Fonts\\segoeui.ttf",
            "C:\\Windows\\Fonts\\arial.ttf"
        };
        bool loaded_ttf = false;
        for (const char *fp : font_candidates) {
            if (GetFileAttributesA(fp) != INVALID_FILE_ATTRIBUTES) {
                ImFont *f = io.Fonts->AddFontFromFileTTF(fp, font_px);
                if (f) {
                    loaded_ttf = true;
                    cp_core_log("Overlay DX12: loaded TTF font %s @ %.1fpx (uiScale=%.2f).",
                                fp, (double)font_px, (double)g_ui_scale);
                    break;
                }
            }
        }
        if (!loaded_ttf) {
            io.FontGlobalScale = g_ui_scale;
        }
    }

    if (!ImGui_ImplWin32_Init(g_hwnd)) return false;

    ImGui_ImplDX12_InitInfo init_info = {};
    init_info.Device = g_device;
    init_info.CommandQueue = g_cmd_queue;
    init_info.NumFramesInFlight = (int)g_buffer_count;
    init_info.RTVFormat = g_rtv_format;
    init_info.DSVFormat = DXGI_FORMAT_UNKNOWN;
    init_info.SrvDescriptorHeap = g_srv_heap;
    init_info.SrvDescriptorAllocFn = imgui_srv_alloc;
    init_info.SrvDescriptorFreeFn = imgui_srv_free;
    if (!ImGui_ImplDX12_Init(&init_info)) return false;

    if (!g_orig_wndproc) {
        g_orig_wndproc = (WNDPROC)SetWindowLongPtrW(g_hwnd, GWLP_WNDPROC, (LONG_PTR)hk_wndproc);
    }

    try_load_atlas_background_texture();
    g_imgui_ready = true;
    cp_core_log("Overlay DX12: ImGui ready (hwnd=%p buffers=%u fmt=%u size=%ux%u tex=%s %ux%u).",
                (void *)g_hwnd, g_buffer_count, (unsigned)g_rtv_format, g_width, g_height,
                g_atlas_tex ? "SRV" : "procedural", g_atlas_tex_w, g_atlas_tex_h);
    return true;
}

void queue_launch_from_node(const AtlasNode &node, const CpOverlaySnapshot &snap) {
    if (node.locked || node.action == CP_UI_ACTION_NONE) return;
    EnterCriticalSection(&g_state_lock);
    memset(&g_pending_launch, 0, sizeof(g_pending_launch));
    g_pending_launch.action = node.action;
    g_pending_launch.target_field_key = node.target_field_key;
    if (node.use_abyss_preset) {
        g_pending_launch.pos[0] = snap.abyss_preset_pos[0];
        g_pending_launch.pos[1] = snap.abyss_preset_pos[1];
        g_pending_launch.pos[2] = snap.abyss_preset_pos[2];
    }
    snprintf(g_pending_launch.label, sizeof(g_pending_launch.label), "%s", node.title);
    g_pending_launch.run_profile = node.run_profile;
    g_pending_launch.auto_start = node.auto_start ? 1u : 0u;
    g_has_pending_launch = true;
    LeaveCriticalSection(&g_state_lock);
    InterlockedExchange(&g_atlas_open, 0);
    cp_core_log("Overlay UI: queued '%s' (action=%u targetField=%u autoRun=%u profile=%u) for client frame pump.",
                node.title, node.action, node.target_field_key, g_pending_launch.auto_start, node.run_profile);
}

/* PoC #2: start / abort a Chronicle run in the current instance field. */
void queue_combat_action(uint32_t action, uint32_t profile, const char *label, bool close_atlas) {
    EnterCriticalSection(&g_state_lock);
    memset(&g_pending_launch, 0, sizeof(g_pending_launch));
    g_pending_launch.action = action;
    g_pending_launch.run_profile = profile;
    snprintf(g_pending_launch.label, sizeof(g_pending_launch.label), "%s", label);
    g_has_pending_launch = true;
    LeaveCriticalSection(&g_state_lock);
    if (close_atlas) InterlockedExchange(&g_atlas_open, 0);
    cp_core_log("Overlay UI: queued combat action %u (profile=%u, '%s').", action, profile, label);
}

/* Spawn verification harness: spawn [TestSpawn] candidate `index` in front of the player. */
void queue_test_spawn(uint32_t index, const char *name) {
    EnterCriticalSection(&g_state_lock);
    memset(&g_pending_launch, 0, sizeof(g_pending_launch));
    g_pending_launch.action = CP_UI_ACTION_TEST_SPAWN;
    g_pending_launch.test_index = index;
    snprintf(g_pending_launch.label, sizeof(g_pending_launch.label), "Test spawn: %s", name);
    g_has_pending_launch = true;
    LeaveCriticalSection(&g_state_lock);
    InterlockedExchange(&g_atlas_open, 0);
    cp_core_log("Overlay UI: queued test spawn #%u (%s).", index, name);
}

static const char *combat_boss_label(uint32_t state) {
    switch (state) {
    case 1: return "ALIVE";
    case 2: return "SLAIN";
    case 3: return "VANISHED";
    case 4: return "REFUSED";
    case 5: return "OFF";
    default: return "-";
    }
}

static const char *combat_profile_label(uint32_t profile) {
    switch (profile) {
    case CP_RUN_PROFILE_STANDARD: return "STANDARD";
    case CP_RUN_PROFILE_TWISTED: return "TWISTED";
    case CP_RUN_PROFILE_DENSITY: return "DENSITY TEST";
    case CP_RUN_PROFILE_STRESS: return "STRESS TEST";
    default: return "?";
    }
}

static const char *combat_reward_label(uint32_t state) {
    switch (state) {
    case 1: return "PAID";
    case 2: return "REFUSED";
    default: return "-";
    }
}

/* Run HUD: drawn while the Atlas is closed and a run is live in Field 200 / 300 (cp_run_hud_visible).
 * The window takes no input, no focus and no navigation, and the cursor stays the game's. */
void draw_run_hud(const CpOverlaySnapshot &s) {
    ImGuiIO &io = ImGui::GetIO();
    ImVec2 disp = io.DisplaySize;
    if (disp.x < 320.0f || disp.y < 240.0f) return;
    float sc = g_ui_scale;
    ImGui::SetNextWindowPos(ImVec2(disp.x * s.hud_pos[0], disp.y * s.hud_pos[1]), ImGuiCond_Always);
    ImGui::SetNextWindowBgAlpha(0.60f);
    ImGuiWindowFlags flags = ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_NoInputs | ImGuiWindowFlags_NoNav |
                             ImGuiWindowFlags_AlwaysAutoResize | ImGuiWindowFlags_NoSavedSettings |
                             ImGuiWindowFlags_NoFocusOnAppearing | ImGuiWindowFlags_NoBringToFrontOnFocus;
    if (!ImGui::Begin("##CelestialRunHud", nullptr, flags)) {
        ImGui::End();
        return;
    }
    const ImVec4 gold(0.95f, 0.80f, 0.45f, 1.0f);
    const ImVec4 dim(0.70f, 0.68f, 0.62f, 1.0f);
    bool bench = s.combat_phase == 8u;
    ImGui::TextColored(gold, "CHRONICLE  -  %s", bench ? "POOL BENCH" : combat_profile_label(s.combat_profile));
    ImGui::SameLine();
    ImGui::TextColored(dim, "  %s", s.combat_phase_name[0] ? s.combat_phase_name : "?");
    ImGui::Separator();
    if (bench) {
        ImGui::Text("Bench actors alive: %d", s.combat_alive);
    } else {
        int32_t remaining =
            cp_run_remaining(s.combat_planned, s.combat_purge_kills, s.combat_purge_gone, s.combat_spawn_failed);
        ImGui::Text("Slain       %d / %d", s.combat_purge_kills, s.combat_planned);
        ImGui::Text("Remaining   %d", remaining);
        ImGui::SameLine();
        ImGui::TextColored(dim, "  (on field %d)", s.combat_purge_alive);
        float frac = s.combat_planned > 0 ? (float)s.combat_purge_kills / (float)s.combat_planned : 0.0f;
        if (frac > 1.0f) frac = 1.0f;
        ImGui::ProgressBar(frac, ImVec2(240.0f * sc, 6.0f * sc), "");
        if (s.combat_waves) {
            ImGui::Text("Pack        %u / %u", s.combat_wave, s.combat_waves);
            if (s.combat_wave < s.combat_waves && s.combat_phase == 1u) {
                ImGui::SameLine();
                ImGui::TextColored(dim, "  (next at %u left)", s.density_next_wave_at);
            }
        }
        if (s.combat_purge_gone > 0) ImGui::TextColored(dim, "Vanished    %d", s.combat_purge_gone);
        if (s.combat_spawn_failed > 0)
            ImGui::TextColored(ImVec4(0.98f, 0.62f, 0.40f, 1.0f), "Refused     %d spawns", s.combat_spawn_failed);
        if (s.combat_boss_state || s.combat_phase >= 3u)
            ImGui::Text("Boss        %s", combat_boss_label(s.combat_boss_state));
    }
    uint32_t secs = s.combat_run_ms / 1000u;
    if (s.client_fps)
        ImGui::TextColored(dim, "%u:%02u  |  %u fps  (worst %.0f ms)", secs / 60u, secs % 60u, s.client_fps,
                           (double)s.client_worst_us / 1000.0);
    else
        ImGui::TextColored(dim, "%u:%02u", secs / 60u, secs % 60u);
    if (s.combat_phase == 6u) ImGui::TextColored(ImVec4(0.55f, 0.92f, 0.62f, 1.0f), "RUN COMPLETE");
    if (s.combat_phase == 7u) ImGui::TextColored(ImVec4(0.98f, 0.45f, 0.40f, 1.0f), "RUN FAILED (see the log)");
    ImGui::End();
}

void draw_procedural_starfield(ImDrawList *dl, ImVec2 origin, ImVec2 size, float time_s) {
    ImVec2 center(origin.x + size.x * 0.5f, origin.y + size.y * 0.5f);
    dl->AddRectFilledMultiColor(origin, ImVec2(origin.x + size.x, origin.y + size.y),
                                IM_COL32(8, 12, 24, 255), IM_COL32(14, 16, 30, 255),
                                IM_COL32(18, 12, 26, 255), IM_COL32(9, 15, 28, 255));
    float max_r = (size.x < size.y ? size.x : size.y) * 0.45f;
    for (int i = 1; i <= 4; ++i) {
        float r = max_r * (float)i / 4.0f;
        dl->AddCircle(center, r, IM_COL32(196, 158, 86, 48 + i * 10), 96, (i == 4) ? 1.8f : 1.0f);
    }
    for (int i = 0; i < 12; ++i) {
        float a = (float)i * (kPi / 6.0f) + time_s * 0.01f;
        dl->AddLine(ImVec2(center.x + cosf(a) * max_r * 0.25f, center.y + sinf(a) * max_r * 0.25f),
                    ImVec2(center.x + cosf(a) * max_r, center.y + sinf(a) * max_r),
                    IM_COL32(196, 158, 86, 30), 1.0f);
    }
}

void draw_celestial_atlas_ui() {
    CpOverlaySnapshot snap = {};
    EnterCriticalSection(&g_state_lock);
    snap = g_snapshot;
    LeaveCriticalSection(&g_state_lock);

    ImGuiIO &io = ImGui::GetIO();
    ImVec2 disp = io.DisplaySize;
    if (disp.x < 320.0f || disp.y < 240.0f) return;

    /* Subtle dark backdrop dimmer */
    ImDrawList *bg_dl = ImGui::GetBackgroundDrawList();
    bg_dl->AddRectFilled(ImVec2(0, 0), disp, IM_COL32(3, 5, 11, 155));

    /* Resolution-aware widescreen layout (scales cleanly from 1080p to 4K/5K2K ultrawide). */
    float sc = g_ui_scale;
    float win_h = disp.y * 0.86f;
    float win_w = disp.x * 0.88f;
    float max_aspect_w = win_h * 1.95f; /* Keep balanced proportions on 21:9 / 32:9 ultrawides */
    if (win_w > max_aspect_w) win_w = max_aspect_w;
    ImVec2 win_size(win_w, win_h);
    ImVec2 win_pos((disp.x - win_size.x) * 0.5f, (disp.y - win_size.y) * 0.5f);

    ImGui::SetNextWindowPos(win_pos, ImGuiCond_Always);
    ImGui::SetNextWindowSize(win_size, ImGuiCond_Always);

    ImGuiWindowFlags flags = ImGuiWindowFlags_NoCollapse | ImGuiWindowFlags_NoResize |
                             ImGuiWindowFlags_NoMove | ImGuiWindowFlags_NoTitleBar;
    if (!ImGui::Begin("##CelestialAtlasRoot", nullptr, flags)) {
        ImGui::End();
        return;
    }

    /* Header bar */
    ImGui::TextColored(ImVec4(0.95f, 0.80f, 0.45f, 1.0f), "CELESTIAL PATH  //  CELESTIAL ATLAS (PoC #2)");
    ImGui::SameLine();
    ImGui::TextDisabled("  |  Wheel: Zoom  |  Right-Drag: Pan  |  ESC: Close");
    float close_btn_w = 128.0f * sc;
    ImGui::SameLine(ImGui::GetContentRegionAvail().x + ImGui::GetCursorPosX() - close_btn_w);
    if (ImGui::Button("Close (ESC)", ImVec2(close_btn_w, 0.0f))) {
        InterlockedExchange(&g_atlas_open, 0);
        cp_core_log("Overlay UI: closed via button.");
    }
    ImGui::Separator();

    ImVec2 avail = ImGui::GetContentRegionAvail();
    float sidebar_w = avail.x * 0.27f;
    if (sidebar_w < 330.0f * sc) sidebar_w = 330.0f * sc;
    if (sidebar_w > 460.0f * sc) sidebar_w = 460.0f * sc;
    float canvas_w = avail.x - sidebar_w - 12.0f * sc;
    if (canvas_w < 300.0f * sc) canvas_w = 300.0f * sc;

    /* ---------------- Left: Aspect-Preserving High-Res SRV Star-Chart Canvas + ImDrawList Graph ---------------- */
    ImGui::BeginChild("##AtlasCanvas", ImVec2(canvas_w, avail.y), true,
                      ImGuiWindowFlags_NoScrollbar | ImGuiWindowFlags_NoScrollWithMouse);
    {
        ImVec2 c_pos = ImGui::GetCursorScreenPos();
        ImVec2 c_size = ImGui::GetContentRegionAvail();
        ImDrawList *dl = ImGui::GetWindowDrawList();
        float time_s = (float)ImGui::GetTime();

        ImGui::InvisibleButton("##CanvasInteract", c_size,
                               ImGuiButtonFlags_MouseButtonLeft | ImGuiButtonFlags_MouseButtonRight | ImGuiButtonFlags_MouseButtonMiddle);
        bool hovered = ImGui::IsItemHovered();
        if (hovered && fabsf(io.MouseWheel) > 0.001f) {
            g_atlas_zoom += io.MouseWheel * 0.12f;
            if (g_atlas_zoom < 0.85f) g_atlas_zoom = 0.85f;
            if (g_atlas_zoom > 2.20f) g_atlas_zoom = 2.20f;
        }
        if (hovered && (ImGui::IsMouseDragging(ImGuiMouseButton_Right) || ImGui::IsMouseDragging(ImGuiMouseButton_Middle))) {
            g_atlas_pan.x += io.MouseDelta.x;
            g_atlas_pan.y += io.MouseDelta.y;
            float max_pan_x = c_size.x * 0.45f;
            float max_pan_y = c_size.y * 0.45f;
            if (g_atlas_pan.x < -max_pan_x) g_atlas_pan.x = -max_pan_x;
            if (g_atlas_pan.x >  max_pan_x) g_atlas_pan.x =  max_pan_x;
            if (g_atlas_pan.y < -max_pan_y) g_atlas_pan.y = -max_pan_y;
            if (g_atlas_pan.y >  max_pan_y) g_atlas_pan.y =  max_pan_y;
        }

        dl->PushClipRect(c_pos, ImVec2(c_pos.x + c_size.x, c_pos.y + c_size.y), true);

        /* Preserve exact native 16:9 texture aspect ratio so astrolabe rings remain perfect circles. */
        float tex_aspect = (g_atlas_tex_w > 0 && g_atlas_tex_h > 0)
                               ? ((float)g_atlas_tex_w / (float)g_atlas_tex_h)
                               : (16.0f / 9.0f);
        float canvas_aspect = (c_size.y > 1.0f) ? (c_size.x / c_size.y) : tex_aspect;
        float fit_w = c_size.x;
        float fit_h = c_size.y;
        if (canvas_aspect > tex_aspect) {
            fit_h = c_size.y;
            fit_w = fit_h * tex_aspect;
        } else {
            fit_w = c_size.x;
            fit_h = fit_w / tex_aspect;
        }

        ImVec2 center(c_pos.x + c_size.x * 0.5f + g_atlas_pan.x, c_pos.y + c_size.y * 0.5f + g_atlas_pan.y);
        ImVec2 scaled_half(fit_w * 0.5f * g_atlas_zoom, fit_h * 0.5f * g_atlas_zoom);
        ImVec2 img_min(center.x - scaled_half.x, center.y - scaled_half.y);
        ImVec2 img_max(center.x + scaled_half.x, center.y + scaled_half.y);

        dl->AddRectFilled(c_pos, ImVec2(c_pos.x + c_size.x, c_pos.y + c_size.y), IM_COL32(6, 8, 15, 255));
        if (g_atlas_tex && g_atlas_tex_gpu.ptr != 0) {
            dl->AddImage((ImTextureID)g_atlas_tex_gpu.ptr, img_min, img_max);
            /* Subtle dark tint to enhance foreground constellation contrast */
            dl->AddRectFilled(c_pos, ImVec2(c_pos.x + c_size.x, c_pos.y + c_size.y), IM_COL32(6, 8, 16, 40));
        } else {
            draw_procedural_starfield(dl, img_min, ImVec2(scaled_half.x * 2.0f, scaled_half.y * 2.0f), time_s);
        }

        auto node_screen_pos = [&](const AtlasNode &n) -> ImVec2 {
            return ImVec2(img_min.x + n.norm_x * (img_max.x - img_min.x),
                          img_min.y + n.norm_y * (img_max.y - img_min.y));
        };

        /* Constellation paths */
        for (const auto &edge : kAtlasEdges) {
            const AtlasNode &a = kAtlasNodes[edge[0]];
            const AtlasNode &b = kAtlasNodes[edge[1]];
            ImVec2 pa = node_screen_pos(a);
            ImVec2 pb = node_screen_pos(b);
            bool active_edge = (edge[0] == g_selected_node || edge[1] == g_selected_node);
            bool locked_edge = (a.locked || b.locked);
            ImU32 glow_col = locked_edge ? IM_COL32(130, 95, 190, 50)
                                         : (active_edge ? IM_COL32(240, 198, 108, 120) : IM_COL32(110, 185, 225, 55));
            ImU32 core_col = locked_edge ? IM_COL32(150, 115, 205, 120)
                                         : (active_edge ? IM_COL32(252, 224, 152, 235) : IM_COL32(170, 212, 235, 150));
            dl->AddLine(pa, pb, glow_col, (active_edge ? 6.0f : 3.5f) * sc);
            dl->AddLine(pa, pb, core_col, (active_edge ? 2.2f : 1.3f) * sc);
        }

        /* Interactive Atlas Nodes */
        ImVec2 mouse = io.MousePos;
        const int node_count = (int)(sizeof(kAtlasNodes) / sizeof(kAtlasNodes[0]));
        for (int i = 0; i < node_count; ++i) {
            const AtlasNode &n = kAtlasNodes[i];
            ImVec2 p = node_screen_pos(n);
            float base_r = (i == 0 ? 24.0f : 20.0f) * sc * (0.85f + 0.15f * g_atlas_zoom);
            float dx = mouse.x - p.x;
            float dy = mouse.y - p.y;
            float hit_r = base_r + 10.0f * sc;
            bool is_hov = hovered && (dx * dx + dy * dy) <= hit_r * hit_r;
            bool is_sel = (i == g_selected_node);

            if (is_hov && ImGui::IsMouseClicked(ImGuiMouseButton_Left)) {
                g_selected_node = i;
            }
            if (is_hov && ImGui::IsMouseDoubleClicked(ImGuiMouseButton_Left) && !n.locked) {
                queue_launch_from_node(n, snap);
            }

            float pulse = 0.5f + 0.5f * sinf(time_s * 3.0f + (float)i * 1.1f);
            if (is_sel || is_hov) {
                dl->AddCircle(p, base_r + (6.0f + pulse * 4.0f) * sc,
                              n.locked ? IM_COL32(174, 128, 224, 140) : IM_COL32(246, 208, 120, 180), 48, 2.2f * sc);
            }

            dl->AddCircleFilled(p, base_r + 3.0f * sc, IM_COL32(10, 13, 24, 235), 40);
            dl->AddCircleFilled(p, base_r - 2.0f * sc,
                                n.locked ? IM_COL32(42, 32, 62, 235) : IM_COL32(18, 26, 44, 240), 40);
            dl->AddCircle(p, base_r, n.accent_rgba, 40, (is_sel ? 3.0f : 2.0f) * sc);

            ImVec2 tsz = ImGui::CalcTextSize(n.tier_roman);
            dl->AddText(ImVec2(p.x - tsz.x * 0.5f, p.y - tsz.y * 0.5f),
                        n.locked ? IM_COL32(190, 165, 225, 220) : IM_COL32(250, 238, 205, 255),
                        n.tier_roman);

            /* Node title label pill underneath */
            ImVec2 lsz = ImGui::CalcTextSize(n.title);
            ImVec2 lp(p.x - lsz.x * 0.5f, p.y + base_r + 8.0f * sc);
            float pad_x = 8.0f * sc;
            float pad_y = 3.5f * sc;
            dl->AddRectFilled(ImVec2(lp.x - pad_x, lp.y - pad_y),
                              ImVec2(lp.x + lsz.x + pad_x, lp.y + lsz.y + pad_y),
                              is_sel ? IM_COL32(28, 22, 12, 230) : IM_COL32(8, 11, 20, 210), 4.0f * sc);
            dl->AddRect(ImVec2(lp.x - pad_x, lp.y - pad_y),
                        ImVec2(lp.x + lsz.x + pad_x, lp.y + lsz.y + pad_y),
                        is_sel ? IM_COL32(236, 194, 108, 210) : IM_COL32(160, 132, 80, 90), 4.0f * sc, 0, sc);
            dl->AddText(lp, is_sel ? IM_COL32(255, 236, 182, 255) : IM_COL32(222, 216, 202, 235), n.title);
        }

        /* Corner view status chip */
        ImVec2 badge_p(c_pos.x + 12.0f * sc, c_pos.y + c_size.y - 26.0f * sc);
        char hud_txt[160];
        snprintf(hud_txt, sizeof(hud_txt), "Zoom: %.0f%%  |  Texture: %s (%ux%u, 16:9 locked)  |  Scale: %.2fx",
                 (double)(g_atlas_zoom * 100.0f),
                 g_atlas_tex ? "DX12 SRV PNG" : "Procedural Fallback",
                 g_atlas_tex_w, g_atlas_tex_h, (double)sc);
        dl->AddText(badge_p, IM_COL32(190, 182, 160, 210), hud_txt);

        dl->PopClipRect();
    }
    ImGui::EndChild();

    ImGui::SameLine();

    /* ---------------- Right: Map Device Inspector & Telemetry Sidebar ---------------- */
    ImGui::BeginChild("##AtlasSidebar", ImVec2(sidebar_w, avail.y), true);
    {
        const AtlasNode &sel = kAtlasNodes[g_selected_node];
        ImGui::TextColored(ImVec4(0.96f, 0.82f, 0.48f, 1.0f), "%s", sel.title);
        ImGui::TextDisabled("%s", sel.subtitle);
        ImGui::Separator();

        ImGui::TextWrapped("%s", sel.lore);
        ImGui::Spacing();

        ImGui::TextColored(ImVec4(0.62f, 0.86f, 0.98f, 1.0f), "Chronicle Modifiers");
        for (const char *mod : sel.modifiers) {
            ImGui::BulletText("%s", mod);
        }
        ImGui::Spacing();
        ImGui::Separator();

        /* Launch / Return Action Buttons */
        if (sel.locked) {
            ImGui::BeginDisabled();
            ImGui::Button("LOCKED", ImVec2(-1.0f, 40.0f * sc));
            ImGui::EndDisabled();
        } else {
            const char *cta = (sel.action == CP_UI_ACTION_RETURN_MAIN)
                                  ? "RETURN TO MAINFIELD (1)"
                                  : sel.auto_start ? "OPEN CHRONICLE  (Field 200, run auto-starts)"
                                  : (sel.target_field_key == 200u ? "OPEN RIFT  (Field 200)" : "OPEN RIFT  (Field 300)");
            if (ImGui::Button(cta, ImVec2(-1.0f, 42.0f * sc))) {
                queue_launch_from_node(sel, snap);
            }
        }

        if (snap.in_instance) {
            ImGui::Spacing();
            if (ImGui::Button("Emergency Return to MainField (1)", ImVec2(-1.0f, 32.0f * sc))) {
                queue_launch_from_node(kAtlasNodes[0], snap);
            }
        }

        /* PoC #2: Chronicle run control + telemetry */
        if (snap.combat_enabled) {
            ImGui::Spacing();
            ImGui::Separator();
            ImGui::TextColored(ImVec4(0.80f, 0.62f, 0.98f, 1.0f), "Chronicle Run");
            bool run_active = snap.combat_phase >= 1u && snap.combat_phase <= 5u;
            bool bench_active = snap.combat_phase == 8u;
            bool in_run_field = snap.field_key == 200u || snap.field_key == 300u;
            ImGui::Text("Phase: %s%s%s", snap.combat_phase_name[0] ? snap.combat_phase_name : "IDLE",
                        (run_active || snap.combat_planned) ? "  |  " : "",
                        (run_active || snap.combat_planned) ? combat_profile_label(snap.combat_profile) : "");
            ImGui::Text("Slain: %d / %d  |  remaining %d  |  on field %d", snap.combat_purge_kills, snap.combat_planned,
                        cp_run_remaining(snap.combat_planned, snap.combat_purge_kills, snap.combat_purge_gone,
                                         snap.combat_spawn_failed),
                        snap.combat_purge_alive);
            if (snap.combat_waves)
                ImGui::Text("Pack: %u / %u  |  vanished %d  |  refused %d", snap.combat_wave, snap.combat_waves,
                            snap.combat_purge_gone, snap.combat_spawn_failed);
            ImGui::Text("Boss: %s  |  Reward: %s", combat_boss_label(snap.combat_boss_state),
                        combat_reward_label(snap.combat_reward_state));
            ImGui::TextDisabled("Hostility overrides: %d  lastError: 0x%08X", snap.combat_overrides, snap.combat_last_error);
            if (in_run_field && !run_active && !bench_active) {
                float half = (ImGui::GetContentRegionAvail().x - ImGui::GetStyle().ItemSpacing.x) * 0.5f;
                if (ImGui::Button("Start Standard Run", ImVec2(half, 30.0f * sc)))
                    queue_combat_action(CP_UI_ACTION_COMBAT_START, CP_RUN_PROFILE_STANDARD, "Atlas: standard run", true);
                ImGui::SameLine();
                if (ImGui::Button("Start Twisted Run", ImVec2(half, 30.0f * sc)))
                    queue_combat_action(CP_UI_ACTION_COMBAT_START, CP_RUN_PROFILE_TWISTED, "Atlas: twisted run", true);
                char density_label[48], stress_label[48];
                snprintf(density_label, sizeof(density_label), "Density Test (%u)", snap.density_total);
                snprintf(stress_label, sizeof(stress_label), "Stress Test (%u)", snap.stress_total);
                if (ImGui::Button(density_label, ImVec2(half, 30.0f * sc)))
                    queue_combat_action(CP_UI_ACTION_COMBAT_START, CP_RUN_PROFILE_DENSITY, "Atlas: density test", true);
                ImGui::SameLine();
                if (ImGui::Button(stress_label, ImVec2(half, 30.0f * sc)))
                    queue_combat_action(CP_UI_ACTION_COMBAT_START, CP_RUN_PROFILE_STRESS, "Atlas: stress test", true);
            } else if (!in_run_field) {
                ImGui::TextDisabled("Runs start inside Field 200 / 300.");
            }
            if (run_active || bench_active || snap.combat_alive > 0) {
                if (ImGui::Button("Abort Run (spawned actors leave)", ImVec2(-1.0f, 30.0f * sc)))
                    queue_combat_action(CP_UI_ACTION_COMBAT_ABORT, 0u, "Atlas: abort", false);
            }

            /* Spawn verification harness ([TestSpawn] candidates) */
            if (snap.test_count > 0u && ImGui::CollapsingHeader("Test Spawn (harness)")) {
                ImGui::TextDisabled("Spawns in front of you. Next hotkey pick: #%u  |  alive %d", snap.test_next,
                                    snap.test_alive);
                if (!in_run_field) ImGui::TextDisabled("Test spawns work inside Field 200 / 300.");
                uint32_t count = snap.test_count < CP_TEST_SPAWN_MAX ? snap.test_count : CP_TEST_SPAWN_MAX;
                for (uint32_t i = 0; i < count; ++i) {
                    ImGui::PushID((int)i);
                    char label[CP_TEST_NAME_LEN + 16];
                    snprintf(label, sizeof(label), "#%u  %s", i, snap.test_names[i]);
                    if (!in_run_field) ImGui::BeginDisabled();
                    if (ImGui::Button(label, ImVec2(-1.0f, 24.0f * sc))) queue_test_spawn(i, snap.test_names[i]);
                    if (!in_run_field) ImGui::EndDisabled();
                    ImGui::PopID();
                }
            }
        }

        ImGui::Spacing();
        if (ImGui::Button("Reset Atlas View", ImVec2(-1.0f, 28.0f * sc))) {
            g_atlas_zoom = 1.0f;
            g_atlas_pan = ImVec2(0.0f, 0.0f);
        }

        ImGui::Spacing();
        ImGui::PushStyleColor(ImGuiCol_Text, ImVec4(0.62f, 0.60f, 0.55f, 1.0f));
        ImGui::TextWrapped("Tip: Inventory closes automatically when opening the Atlas via Celestial Astrolabe or launching a rift.");
        ImGui::PopStyleColor();
        ImGui::Spacing();
        ImGui::Separator();
        ImGui::TextColored(ImVec4(0.95f, 0.80f, 0.45f, 1.0f), "Live Engine Telemetry");
        ImGui::Text("Current Field: %u %s", snap.field_key, snap.in_instance ? "(INSTANCE)" : "(MainField)");
        ImGui::Text("Position: %.1f, %.1f, %.1f", (double)snap.player_pos[0], (double)snap.player_pos[1], (double)snap.player_pos[2]);
        ImGui::Text("World Pause: %s", snap.pause_while_open ? "ACTIVE (MenuTimeScale=0)" : "Off");
        ImGui::Text("Save Block: %s", (snap.save_block_enabled && snap.in_instance) ? "ACTIVE" : (snap.save_block_enabled ? "Armed" : "Off"));
        ImGui::Text("Saved Return: %s", snap.has_saved_return ? "Captured" : "None yet");
        ImGui::Text("Guards: OOM=%d  NullOwner=%d", snap.appear_blocked, snap.null_owner_guarded);
        ImGui::Text("Item Trigger: key=%u  hits=%d (acks=%d)",
                    snap.astrolabe_use_info_key, snap.astrolabe_triggers, snap.openui_acks);
        ImGui::TextDisabled("DX12: %ux%u fmt=%u bufs=%u", g_width, g_height, (unsigned)g_rtv_format, g_buffer_count);
    }
    ImGui::EndChild();

    ImGui::End();
}

void STDMETHODCALLTYPE hk_execute_command_lists(ID3D12CommandQueue *queue, UINT num_lists, ID3D12CommandList *const *lists) {
    if (!g_cmd_queue && g_device && queue) {
        D3D12_COMMAND_QUEUE_DESC qd = queue->GetDesc();
        if (qd.Type == D3D12_COMMAND_LIST_TYPE_DIRECT) {
            ID3D12Device *qdev = nullptr;
            if (SUCCEEDED(queue->GetDevice(IID_PPV_ARGS(&qdev))) && qdev) {
                if (qdev == g_device) {
                    EnterCriticalSection(&g_render_lock);
                    if (!g_cmd_queue) {
                        g_cmd_queue = queue;
                        cp_core_log("Overlay DX12: captured DIRECT ID3D12CommandQueue %p (matching device %p).",
                                    (void *)queue, (void *)g_device);
                    }
                    LeaveCriticalSection(&g_render_lock);
                }
                qdev->Release();
            }
        }
    }
    g_orig_execute_cmd_lists(queue, num_lists, lists);
}

HRESULT STDMETHODCALLTYPE hk_resize_buffers(IDXGISwapChain *sc, UINT buffer_count, UINT width, UINT height,
                                            DXGI_FORMAT new_format, UINT swap_chain_flags) {
    if (t_in_resize) {
        return g_orig_resize_buffers(sc, buffer_count, width, height, new_format, swap_chain_flags);
    }
    t_in_resize = true;
    EnterCriticalSection(&g_render_lock);
    if (sc == g_swap_chain && g_imgui_ready) {
        InterlockedIncrement(&g_resize_count);
        wait_for_gpu_idle();
        release_backbuffers();
    }
    LeaveCriticalSection(&g_render_lock);

    HRESULT hr = g_orig_resize_buffers(sc, buffer_count, width, height, new_format, swap_chain_flags);

    EnterCriticalSection(&g_render_lock);
    if (SUCCEEDED(hr) && sc == g_swap_chain && g_imgui_ready) {
        if (create_backbuffer_rtvs(sc)) {
            cp_core_log("Overlay DX12: ResizeBuffers -> %ux%u bufs=%u fmt=%u.",
                        g_width, g_height, g_buffer_count, (unsigned)g_rtv_format);
        }
    }
    LeaveCriticalSection(&g_render_lock);
    t_in_resize = false;
    return hr;
}

HRESULT STDMETHODCALLTYPE hk_resize_buffers1(IDXGISwapChain3 *sc, UINT buffer_count, UINT width, UINT height,
                                             DXGI_FORMAT format, UINT swap_chain_flags,
                                             const UINT *creation_node_mask, IUnknown *const *present_queue) {
    if (t_in_resize) {
        return g_orig_resize_buffers1(sc, buffer_count, width, height, format, swap_chain_flags,
                                      creation_node_mask, present_queue);
    }
    t_in_resize = true;
    EnterCriticalSection(&g_render_lock);
    if ((IDXGISwapChain *)sc == g_swap_chain && g_imgui_ready) {
        InterlockedIncrement(&g_resize_count);
        wait_for_gpu_idle();
        release_backbuffers();
    }
    LeaveCriticalSection(&g_render_lock);

    HRESULT hr = g_orig_resize_buffers1(sc, buffer_count, width, height, format, swap_chain_flags,
                                        creation_node_mask, present_queue);

    EnterCriticalSection(&g_render_lock);
    if (SUCCEEDED(hr) && (IDXGISwapChain *)sc == g_swap_chain && g_imgui_ready) {
        if (create_backbuffer_rtvs((IDXGISwapChain *)sc)) {
            cp_core_log("Overlay DX12: ResizeBuffers1 -> %ux%u bufs=%u fmt=%u.",
                        g_width, g_height, g_buffer_count, (unsigned)g_rtv_format);
        }
    }
    LeaveCriticalSection(&g_render_lock);
    t_in_resize = false;
    return hr;
}

void render_overlay_for_present(IDXGISwapChain *sc, UINT flags) {
    if ((flags & DXGI_PRESENT_TEST) != 0 || InterlockedCompareExchange(&g_init_failed, 0, 0) != 0) {
        return;
    }

    EnterCriticalSection(&g_render_lock);

    /* Lock onto the game's primary visible SwapChain once. */
    if (!g_swap_chain) {
        DXGI_SWAP_CHAIN_DESC desc = {};
        if (SUCCEEDED(sc->GetDesc(&desc)) && desc.OutputWindow &&
            desc.BufferDesc.Width >= 640 && desc.BufferDesc.Height >= 360) {
            DWORD pid = 0;
            GetWindowThreadProcessId(desc.OutputWindow, &pid);
            if (pid == GetCurrentProcessId()) {
                ID3D12Device *dev = nullptr;
                if (SUCCEEDED(sc->GetDevice(IID_PPV_ARGS(&dev))) && dev) {
                    g_swap_chain = sc;
                    g_hwnd = desc.OutputWindow;
                    g_device = dev;
                    cp_core_log("Overlay DX12: attached to SwapChain %p (hwnd=%p %ux%u bufs=%u fmt=%u swapEffect=%u dev=%p).",
                                (void *)sc, (void *)g_hwnd, desc.BufferDesc.Width, desc.BufferDesc.Height,
                                desc.BufferCount, (unsigned)desc.BufferDesc.Format, (unsigned)desc.SwapEffect, (void *)dev);
                }
            }
        }
    }

    if (sc != g_swap_chain || !g_device || !g_cmd_queue) {
        LeaveCriticalSection(&g_render_lock);
        return;
    }

    InterlockedIncrement(&g_present_frames);

    if (!g_imgui_ready) {
        if (!init_dx12_imgui(sc)) {
            InterlockedExchange(&g_init_failed, 1);
            cp_core_log("Overlay DX12: init_dx12_imgui failed; overlay disabled for this session.");
            LeaveCriticalSection(&g_render_lock);
            return;
        }
    }

    if (!g_rtvs_valid) {
        if (!create_backbuffer_rtvs(sc)) {
            LeaveCriticalSection(&g_render_lock);
            return;
        }
    }

    /* Apply atomic toggle / open requests cleanly on the Present thread. */
    if (InterlockedExchange(&g_pending_toggle, 0) != 0) {
        LONG cur = InterlockedCompareExchange(&g_atlas_open, 0, 0);
        InterlockedExchange(&g_atlas_open, cur ? 0 : 1);
    }
    LONG req_state = InterlockedExchange(&g_pending_set_state, -1);
    if (req_state == 0 || req_state == 1) {
        InterlockedExchange(&g_atlas_open, req_state);
    }

    bool open = InterlockedCompareExchange(&g_atlas_open, 0, 0) != 0;
    if (open && !g_was_open_last_frame) {
        if (g_orig_clip_cursor) g_orig_clip_cursor(nullptr);
        else ClipCursor(nullptr);
        if (g_hwnd) {
            /* Post key-up events thread-safely to the window queue so Ctrl+Alt+A never leaves lantern/modifier stuck. */
            PostMessageW(g_hwnd, WM_KEYUP, VK_CONTROL, (LPARAM)0xC01D0001u);
            PostMessageW(g_hwnd, WM_SYSKEYUP, VK_MENU, (LPARAM)0xC0380001u);
            PostMessageW(g_hwnd, WM_KEYUP, VK_SHIFT, (LPARAM)0xC02A0001u);
        }
    }
    if (!open && g_was_open_last_frame) {
        /* Key-ups after closing never reach ImGui; forget held keys so the next open starts clean. */
        ImGui::GetIO().AddFocusEvent(false);
    }
    g_was_open_last_frame = open;

    /* Closed: draw only the run HUD, and only while a run is live (or just ended) in Field 200 / 300. */
    CpOverlaySnapshot hud_snap = {};
    bool hud = false;
    if (!open) {
        EnterCriticalSection(&g_state_lock);
        hud_snap = g_snapshot;
        LeaveCriticalSection(&g_state_lock);
        hud = cp_run_hud_visible(&hud_snap);
    }
    if (!open && !hud) {
        LeaveCriticalSection(&g_render_lock);
        return;
    }

    IDXGISwapChain3 *sc3 = nullptr;
    UINT buf_idx = 0;
    if (SUCCEEDED(sc->QueryInterface(IID_PPV_ARGS(&sc3))) && sc3) {
        buf_idx = sc3->GetCurrentBackBufferIndex();
        sc3->Release();
    }
    if (buf_idx >= g_buffer_count || !g_frames[buf_idx].back_buffer) {
        LeaveCriticalSection(&g_render_lock);
        return;
    }

    FrameContext &fc = g_frames[buf_idx];
    if (fc.fence_value != 0 && g_fence->GetCompletedValue() < fc.fence_value) {
        if (SUCCEEDED(g_fence->SetEventOnCompletion(fc.fence_value, g_fence_event))) {
            WaitForSingleObject(g_fence_event, 2000);
        }
    }

    ImGuiIO &io = ImGui::GetIO();
    /* The HUD must not touch the game's cursor: no ImGui cursor, no SetCursor from the Win32 backend. */
    io.MouseDrawCursor = open;
    if (open) io.ConfigFlags &= ~ImGuiConfigFlags_NoMouseCursorChange;
    else io.ConfigFlags |= ImGuiConfigFlags_NoMouseCursorChange;

    ImGui_ImplDX12_NewFrame();
    ImGui_ImplWin32_NewFrame();
    ImGui::NewFrame();

    if (open) draw_celestial_atlas_ui();
    else draw_run_hud(hud_snap);

    ImGui::Render();

    if (SUCCEEDED(fc.allocator->Reset()) && SUCCEEDED(g_cmd_list->Reset(fc.allocator, nullptr))) {
        D3D12_RESOURCE_BARRIER barrier = {};
        barrier.Type = D3D12_RESOURCE_BARRIER_TYPE_TRANSITION;
        barrier.Transition.pResource = fc.back_buffer;
        barrier.Transition.Subresource = D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES;
        barrier.Transition.StateBefore = D3D12_RESOURCE_STATE_PRESENT;
        barrier.Transition.StateAfter = D3D12_RESOURCE_STATE_RENDER_TARGET;
        g_cmd_list->ResourceBarrier(1, &barrier);

        g_cmd_list->OMSetRenderTargets(1, &fc.rtv_handle, FALSE, nullptr);
        ID3D12DescriptorHeap *heaps[1] = {g_srv_heap};
        g_cmd_list->SetDescriptorHeaps(1, heaps);

        ImGui_ImplDX12_RenderDrawData(ImGui::GetDrawData(), g_cmd_list);

        barrier.Transition.StateBefore = D3D12_RESOURCE_STATE_RENDER_TARGET;
        barrier.Transition.StateAfter = D3D12_RESOURCE_STATE_PRESENT;
        g_cmd_list->ResourceBarrier(1, &barrier);

        if (SUCCEEDED(g_cmd_list->Close())) {
            ID3D12CommandList *lists[1] = {g_cmd_list};
            g_orig_execute_cmd_lists(g_cmd_queue, 1, lists);
            UINT64 fv = ++g_fence_next_value;
            if (SUCCEEDED(g_cmd_queue->Signal(g_fence, fv))) {
                fc.fence_value = fv;
            }
            InterlockedIncrement(&g_rendered_frames);
        }
    }

    LeaveCriticalSection(&g_render_lock);
}

HRESULT STDMETHODCALLTYPE hk_present(IDXGISwapChain *sc, UINT sync_interval, UINT flags) {
    if (!t_in_present) {
        t_in_present = true;
        render_overlay_for_present(sc, flags);
        HRESULT hr = g_orig_present(sc, sync_interval, flags);
        t_in_present = false;
        return hr;
    }
    return g_orig_present(sc, sync_interval, flags);
}

HRESULT STDMETHODCALLTYPE hk_present1(IDXGISwapChain1 *sc, UINT sync_interval, UINT flags,
                                      const DXGI_PRESENT_PARAMETERS *present_params) {
    if (!t_in_present) {
        t_in_present = true;
        render_overlay_for_present((IDXGISwapChain *)sc, flags);
        HRESULT hr = g_orig_present1(sc, sync_interval, flags, present_params);
        t_in_present = false;
        return hr;
    }
    return g_orig_present1(sc, sync_interval, flags, present_params);
}

bool install_dx12_hooks_via_dummy_device() {
    HMODULE h_d3d12 = GetModuleHandleW(L"d3d12.dll");
    HMODULE h_dxgi = GetModuleHandleW(L"dxgi.dll");
    if (!h_d3d12 || !h_dxgi) return false;

    typedef HRESULT(WINAPI *CreateDeviceFn)(IUnknown *, D3D_FEATURE_LEVEL, REFIID, void **);
    typedef HRESULT(WINAPI *CreateFactory1Fn)(REFIID, void **);
    auto fn_create_device = (CreateDeviceFn)GetProcAddress(h_d3d12, "D3D12CreateDevice");
    auto fn_create_factory = (CreateFactory1Fn)GetProcAddress(h_dxgi, "CreateDXGIFactory1");
    if (!fn_create_device || !fn_create_factory) return false;

    WNDCLASSEXW wc = {};
    wc.cbSize = sizeof(wc);
    wc.style = CS_HREDRAW | CS_VREDRAW;
    wc.lpfnWndProc = DefWindowProcW;
    wc.hInstance = GetModuleHandleW(nullptr);
    wc.lpszClassName = L"CelestialPathDummyDX12Wnd";
    RegisterClassExW(&wc);

    HWND dummy_hwnd = CreateWindowExW(0, wc.lpszClassName, L"CPDummy", WS_OVERLAPPEDWINDOW,
                                      0, 0, 128, 128, nullptr, nullptr, wc.hInstance, nullptr);
    if (!dummy_hwnd) return false;

    IDXGIFactory4 *factory = nullptr;
    ID3D12Device *device = nullptr;
    ID3D12CommandQueue *queue = nullptr;
    IDXGISwapChain *swap_chain = nullptr;
    IDXGISwapChain3 *swap_chain3 = nullptr;
    void *p_present = nullptr;
    void *p_present1 = nullptr;
    void *p_resize = nullptr;
    void *p_resize1 = nullptr;
    void *p_exec = nullptr;
    bool ok = false;

    if (FAILED(fn_create_factory(IID_PPV_ARGS(&factory))) || !factory) goto cleanup;
    if (FAILED(fn_create_device(nullptr, D3D_FEATURE_LEVEL_11_0, IID_PPV_ARGS(&device))) || !device) goto cleanup;

    {
        D3D12_COMMAND_QUEUE_DESC qd = {};
        qd.Type = D3D12_COMMAND_LIST_TYPE_DIRECT;
        qd.Flags = D3D12_COMMAND_QUEUE_FLAG_NONE;
        if (FAILED(device->CreateCommandQueue(&qd, IID_PPV_ARGS(&queue))) || !queue) goto cleanup;
    }

    {
        DXGI_SWAP_CHAIN_DESC sd = {};
        sd.BufferCount = 2;
        sd.BufferDesc.Width = 128;
        sd.BufferDesc.Height = 128;
        sd.BufferDesc.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
        sd.BufferDesc.RefreshRate.Numerator = 60;
        sd.BufferDesc.RefreshRate.Denominator = 1;
        sd.BufferUsage = DXGI_USAGE_RENDER_TARGET_OUTPUT;
        sd.OutputWindow = dummy_hwnd;
        sd.SampleDesc.Count = 1;
        sd.Windowed = TRUE;
        sd.SwapEffect = DXGI_SWAP_EFFECT_FLIP_DISCARD;
        if (FAILED(factory->CreateSwapChain(queue, &sd, &swap_chain)) || !swap_chain) goto cleanup;
    }

    p_present = (*(void ***)swap_chain)[8];
    p_resize  = (*(void ***)swap_chain)[13];
    p_exec    = (*(void ***)queue)[10];
    if (SUCCEEDED(swap_chain->QueryInterface(IID_PPV_ARGS(&swap_chain3))) && swap_chain3) {
        p_present1 = (*(void ***)swap_chain3)[22];
        p_resize1  = (*(void ***)swap_chain3)[39];
    }

cleanup:
    if (swap_chain3) swap_chain3->Release();
    if (swap_chain) swap_chain->Release();
    if (queue) queue->Release();
    if (device) device->Release();
    if (factory) factory->Release();
    DestroyWindow(dummy_hwnd);
    UnregisterClassW(wc.lpszClassName, wc.hInstance);

    if (!p_present || !p_resize || !p_exec) {
        cp_core_log("Overlay DX12: dummy device vtable probe failed (present=%p resize=%p exec=%p).",
                    p_present, p_resize, p_exec);
        return false;
    }

    log_module_for_addr("IDXGISwapChain::Present", p_present);
    if (p_present1 && p_present1 != p_present) log_module_for_addr("IDXGISwapChain1::Present1", p_present1);
    log_module_for_addr("IDXGISwapChain::ResizeBuffers", p_resize);
    if (p_resize1 && p_resize1 != p_resize) log_module_for_addr("IDXGISwapChain3::ResizeBuffers1", p_resize1);
    log_module_for_addr("ID3D12CommandQueue::ExecuteCommandLists", p_exec);

    MH_STATUS s1 = MH_CreateHook(p_present, (void *)&hk_present, (void **)&g_orig_present);
    MH_STATUS s2 = MH_CreateHook(p_resize, (void *)&hk_resize_buffers, (void **)&g_orig_resize_buffers);
    MH_STATUS s3 = MH_CreateHook(p_exec, (void *)&hk_execute_command_lists, (void **)&g_orig_execute_cmd_lists);
    if (s1 != MH_OK || s2 != MH_OK || s3 != MH_OK) {
        cp_core_log("Overlay DX12: MH_CreateHook failed (present=%d resize=%d exec=%d).", (int)s1, (int)s2, (int)s3);
        if (s1 == MH_OK) MH_RemoveHook(p_present);
        if (s2 == MH_OK) MH_RemoveHook(p_resize);
        if (s3 == MH_OK) MH_RemoveHook(p_exec);
        return false;
    }

    bool hooked_p1 = false, hooked_r1 = false;
    if (p_present1 && p_present1 != p_present) {
        hooked_p1 = (MH_CreateHook(p_present1, (void *)&hk_present1, (void **)&g_orig_present1) == MH_OK);
    }
    if (p_resize1 && p_resize1 != p_resize) {
        hooked_r1 = (MH_CreateHook(p_resize1, (void *)&hk_resize_buffers1, (void **)&g_orig_resize_buffers1) == MH_OK);
    }

    MH_QueueEnableHook(p_present);
    if (hooked_p1) MH_QueueEnableHook(p_present1);
    MH_QueueEnableHook(p_resize);
    if (hooked_r1) MH_QueueEnableHook(p_resize1);
    MH_QueueEnableHook(p_exec);

    /* Hook cursor-lock APIs (SetCursorPos + ClipCursor ONLY; never hook ShowCursor because games
     * commonly loop `while (ShowCursor(FALSE) >= 0);` and ImGui draws its own software cursor). */
    bool hooked_cursor = false;
    HMODULE h_user32 = GetModuleHandleW(L"user32.dll");
    if (h_user32) {
        void *p_scp = (void *)GetProcAddress(h_user32, "SetCursorPos");
        void *p_cc  = (void *)GetProcAddress(h_user32, "ClipCursor");
        if (p_scp && MH_CreateHook(p_scp, (void *)&hk_set_cursor_pos, (void **)&g_orig_set_cursor_pos) == MH_OK) {
            MH_QueueEnableHook(p_scp);
            hooked_cursor = true;
        }
        if (p_cc && MH_CreateHook(p_cc, (void *)&hk_clip_cursor, (void **)&g_orig_clip_cursor) == MH_OK) {
            MH_QueueEnableHook(p_cc);
        }
    }

    MH_STATUS sa = MH_ApplyQueued();
    if (sa != MH_OK) {
        cp_core_log("Overlay DX12: MH_ApplyQueued failed (%d).", (int)sa);
        MH_RemoveHook(p_present);
        if (hooked_p1) MH_RemoveHook(p_present1);
        MH_RemoveHook(p_resize);
        if (hooked_r1) MH_RemoveHook(p_resize1);
        MH_RemoveHook(p_exec);
        return false;
    }

    ok = true;
    InterlockedExchange(&g_hooks_installed, 1);
    cp_core_log("Overlay DX12: hooks installed cleanly (Present=%d Present1=%d Resize=%d Resize1=%d ExecCmdLists=1 CursorUnlock=%d).",
                1, hooked_p1 ? 1 : 0, 1, hooked_r1 ? 1 : 0, hooked_cursor ? 1 : 0);
    return ok;
}

DWORD WINAPI overlay_init_thread(LPVOID) {
    /* Wait for CrimsonDesert.exe's FrameLoop to tick + d3d12/dxgi to settle (ReShade / Streamline ready). */
    for (int i = 0; i < 600; ++i) {
        if (InterlockedCompareExchange(&g_game_tick_seen, 0, 0) != 0 &&
            GetModuleHandleW(L"d3d12.dll") != nullptr &&
            GetModuleHandleW(L"dxgi.dll") != nullptr) {
            break;
        }
        Sleep(100);
    }
    Sleep(500);
    if (InterlockedCompareExchange(&g_overlay_enabled, 0, 0) == 0) return 0;

    for (int attempt = 1; attempt <= 5; ++attempt) {
        if (install_dx12_hooks_via_dummy_device()) return 0;
        cp_core_log("Overlay DX12: hook attempt %d/5 failed; retrying in 1s.", attempt);
        Sleep(1000);
    }
    cp_core_log("Overlay DX12: gave up installing DX12 hooks after 5 attempts; hotkeys still work.");
    return 0;
}

} /* namespace */

extern "C" {

uint32_t cp_dxgi_format_non_typeless(uint32_t dxgi_format) {
    switch ((DXGI_FORMAT)dxgi_format) {
    case DXGI_FORMAT_R8G8B8A8_TYPELESS:     return (uint32_t)DXGI_FORMAT_R8G8B8A8_UNORM;
    case DXGI_FORMAT_B8G8R8A8_TYPELESS:     return (uint32_t)DXGI_FORMAT_B8G8R8A8_UNORM;
    case DXGI_FORMAT_R10G10B10A2_TYPELESS:  return (uint32_t)DXGI_FORMAT_R10G10B10A2_UNORM;
    case DXGI_FORMAT_R16G16B16A16_TYPELESS: return (uint32_t)DXGI_FORMAT_R16G16B16A16_FLOAT;
    default:                                return dxgi_format;
    }
}

void cp_overlay_start(const wchar_t *asi_dir, bool enabled) {
    ensure_locks();
    if (asi_dir && asi_dir[0]) {
        wcsncpy(g_asi_dir, asi_dir, MAX_PATH - 1);
        g_asi_dir[MAX_PATH - 1] = 0;
    }
    InterlockedExchange(&g_overlay_enabled, enabled ? 1 : 0);
    if (!enabled) {
        cp_core_log("Overlay DX12: disabled in CelestialPath.ini.");
        return;
    }
    if (InterlockedCompareExchange(&g_started, 1, 0) == 0) {
        HANDLE th = CreateThread(nullptr, 0, overlay_init_thread, nullptr, 0, nullptr);
        if (th) CloseHandle(th);
    }
}

void cp_overlay_notify_game_frame_tick(void) {
    if (InterlockedCompareExchange(&g_game_tick_seen, 1, 0) == 0) {
        /* First FrameLoop tick observed. */
    }
}

void cp_overlay_request_toggle(const char *reason) {
    if (InterlockedCompareExchange(&g_overlay_enabled, 0, 0) == 0) return;
    InterlockedExchange(&g_pending_toggle, 1);
    cp_core_log("Overlay UI: toggle requested (%s).", reason ? reason : "unknown");
}

void cp_overlay_set_open(bool open, const char *reason) {
    if (InterlockedCompareExchange(&g_overlay_enabled, 0, 0) == 0) return;
    InterlockedExchange(&g_pending_set_state, open ? 1 : 0);
    cp_core_log("Overlay UI: set_open(%d) requested (%s).", open ? 1 : 0, reason ? reason : "unknown");
}

bool cp_overlay_is_open(void) {
    return InterlockedCompareExchange(&g_atlas_open, 0, 0) != 0;
}

void cp_overlay_update_snapshot(const CpOverlaySnapshot *snap) {
    if (!snap || !g_locks_ready) return;
    EnterCriticalSection(&g_state_lock);
    g_snapshot = *snap;
    LeaveCriticalSection(&g_state_lock);
}

bool cp_overlay_consume_launch(CpOverlayLaunchRequest *out_req) {
    if (!out_req || !g_locks_ready) return false;
    bool got = false;
    EnterCriticalSection(&g_state_lock);
    if (g_has_pending_launch) {
        *out_req = g_pending_launch;
        g_has_pending_launch = false;
        got = true;
    }
    LeaveCriticalSection(&g_state_lock);
    return got;
}

void cp_overlay_get_diag(CpOverlayDiag *out_diag) {
    if (!out_diag) return;
    memset(out_diag, 0, sizeof(*out_diag));
    out_diag->started         = InterlockedCompareExchange(&g_started, 0, 0);
    out_diag->hooks_installed = InterlockedCompareExchange(&g_hooks_installed, 0, 0);
    out_diag->imgui_ready     = g_imgui_ready ? 1 : 0;
    out_diag->atlas_open      = InterlockedCompareExchange(&g_atlas_open, 0, 0);
    out_diag->tex_loaded      = g_atlas_tex ? 1 : 0;
    out_diag->tex_width       = g_atlas_tex_w;
    out_diag->tex_height      = g_atlas_tex_h;
    out_diag->rtv_format      = (uint32_t)g_rtv_format;
    out_diag->buffer_count    = g_buffer_count;
    out_diag->width           = g_width;
    out_diag->height          = g_height;
    out_diag->present_frames  = (int64_t)InterlockedCompareExchange(&g_present_frames, 0, 0);
    out_diag->rendered_frames = (int64_t)InterlockedCompareExchange(&g_rendered_frames, 0, 0);
    out_diag->resize_count    = (int64_t)InterlockedCompareExchange(&g_resize_count, 0, 0);
}

} /* extern "C" */
