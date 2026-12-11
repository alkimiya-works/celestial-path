/* Offline headless DX12 + Dear ImGui + WIC SRV smoke test for Celestial Path PoC #1.5.
 *
 * Exercises the real Windows DX12 runtime (d3d12.dll + wincodec.dll) against our compiled
 * Dear ImGui v1.91.9 DX12 backend with -DWIDL_EXPLICIT_AGGREGATE_RETURNS:
 *   1. Creates a live ID3D12Device, DIRECT ID3D12CommandQueue, RTV & SRV descriptor heaps.
 *   2. Verifies MSVC-compatible aggregate returns (GetDesc, GetCPUDescriptorHandleForHeapStart,
 *      GetGPUDescriptorHandleForHeapStart) on real COM objects.
 *   3. Verifies cp_dxgi_format_non_typeless() mapping for HDR/SDR typeless formats.
 *   4. Decodes source/assets/celestial_atlas_bg.png via WIC (32bpp RGBA) and uploads it into a
 *      DX12 DEFAULT-heap TEXTURE2D + SRV on the GPU queue with fence sync.
 *   5. Initializes Dear ImGui DX12 backend, renders a full Atlas frame referencing the SRV
 *      texture into an offscreen DX12 render target, executes on the GPU queue, and waits on fence.
 *
 * Never touches CrimsonDesert.exe or DMM folders.
 */
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <d3d12.h>
#include <dxgi1_4.h>
#include <wincodec.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>

#include "imgui.h"
#include "imgui_impl_dx12.h"
#include "overlay_bridge.h"

extern "C" void cp_core_log(const char *fmt, ...) {
    (void)fmt;
}

static D3D12_CPU_DESCRIPTOR_HANDLE g_srv_cpu_start = {};
static D3D12_GPU_DESCRIPTOR_HANDLE g_srv_gpu_start = {};
static UINT g_srv_inc = 0;
static UINT g_srv_next = 0;

static void test_srv_alloc(ImGui_ImplDX12_InitInfo *, D3D12_CPU_DESCRIPTOR_HANDLE *out_cpu, D3D12_GPU_DESCRIPTOR_HANDLE *out_gpu) {
    UINT idx = g_srv_next++;
    out_cpu->ptr = g_srv_cpu_start.ptr + (SIZE_T)idx * g_srv_inc;
    out_gpu->ptr = g_srv_gpu_start.ptr + (UINT64)idx * g_srv_inc;
}

static void test_srv_free(ImGui_ImplDX12_InitInfo *, D3D12_CPU_DESCRIPTOR_HANDLE, D3D12_GPU_DESCRIPTOR_HANDLE) {}

static bool decode_png_wic(const wchar_t *path, uint8_t **out_rgba, uint32_t *out_w, uint32_t *out_h) {
    *out_rgba = nullptr;
    *out_w = 0;
    *out_h = 0;
    HRESULT hr = CoInitializeEx(nullptr, COINIT_MULTITHREADED);
    bool uninit = (hr == S_OK || hr == S_FALSE);
    IWICImagingFactory *fac = nullptr;
    IWICBitmapDecoder *dec = nullptr;
    IWICBitmapFrameDecode *frm = nullptr;
    IWICFormatConverter *conv = nullptr;
    UINT w = 0, h = 0;
    bool ok = false;

    if (FAILED(CoCreateInstance(CLSID_WICImagingFactory, nullptr, CLSCTX_INPROC_SERVER, IID_PPV_ARGS(&fac)))) goto done;
    if (FAILED(fac->CreateDecoderFromFilename(path, nullptr, GENERIC_READ, WICDecodeMetadataCacheOnLoad, &dec))) goto done;
    if (FAILED(dec->GetFrame(0, &frm))) goto done;
    if (FAILED(frm->GetSize(&w, &h)) || w == 0 || h == 0) goto done;
    if (FAILED(fac->CreateFormatConverter(&conv))) goto done;
    if (FAILED(conv->Initialize(frm, GUID_WICPixelFormat32bppRGBA, WICBitmapDitherTypeNone, nullptr, 0.0, WICBitmapPaletteTypeCustom))) goto done;
    {
        SIZE_T stride = (SIZE_T)w * 4u;
        SIZE_T total = stride * (SIZE_T)h;
        uint8_t *buf = (uint8_t *)HeapAlloc(GetProcessHeap(), 0, total);
        if (!buf) goto done;
        if (FAILED(conv->CopyPixels(nullptr, (UINT)stride, (UINT)total, buf))) {
            HeapFree(GetProcessHeap(), 0, buf);
            goto done;
        }
        *out_rgba = buf;
        *out_w = w;
        *out_h = h;
        ok = true;
    }
done:
    if (conv) conv->Release();
    if (frm) frm->Release();
    if (dec) dec->Release();
    if (fac) fac->Release();
    if (uninit) CoUninitialize();
    return ok;
}

int wmain(int argc, wchar_t **argv) {
    if (argc < 2) {
        fprintf(stderr, "Usage: Dx12SmokeTest.exe <path-to-celestial_atlas_bg.png>\n");
        return 2;
    }

    /* 1. Verify typeless format mapping helper */
    if (cp_dxgi_format_non_typeless(DXGI_FORMAT_R8G8B8A8_TYPELESS) != DXGI_FORMAT_R8G8B8A8_UNORM ||
        cp_dxgi_format_non_typeless(DXGI_FORMAT_B8G8R8A8_TYPELESS) != DXGI_FORMAT_B8G8R8A8_UNORM ||
        cp_dxgi_format_non_typeless(DXGI_FORMAT_R10G10B10A2_TYPELESS) != DXGI_FORMAT_R10G10B10A2_UNORM ||
        cp_dxgi_format_non_typeless(DXGI_FORMAT_R16G16B16A16_TYPELESS) != DXGI_FORMAT_R16G16B16A16_FLOAT ||
        cp_dxgi_format_non_typeless(DXGI_FORMAT_R16G16B16A16_FLOAT) != DXGI_FORMAT_R16G16B16A16_FLOAT) {
        fprintf(stderr, "FAIL: cp_dxgi_format_non_typeless mismatch\n");
        return 1;
    }

    /* 2. Decode real star-chart PNG via WIC */
    uint8_t *rgba = nullptr;
    uint32_t tex_w = 0, tex_h = 0;
    if (!decode_png_wic(argv[1], &rgba, &tex_w, &tex_h)) {
        fprintf(stderr, "FAIL: WIC failed to decode star-chart PNG\n");
        return 1;
    }
    printf("WIC decoded star-chart PNG: %ux%u (%llu bytes RGBA)\n",
           tex_w, tex_h, (unsigned long long)tex_w * tex_h * 4ull);

    /* 3. Create live DX12 device + queue + descriptor heaps (tests WIDL_EXPLICIT_AGGREGATE_RETURNS ABI!) */
    ID3D12Device *dev = nullptr;
    if (FAILED(D3D12CreateDevice(nullptr, D3D_FEATURE_LEVEL_11_0, IID_PPV_ARGS(&dev))) || !dev) {
        fprintf(stderr, "FAIL: D3D12CreateDevice failed\n");
        HeapFree(GetProcessHeap(), 0, rgba);
        return 1;
    }

    D3D12_COMMAND_QUEUE_DESC qd = {};
    qd.Type = D3D12_COMMAND_LIST_TYPE_DIRECT;
    ID3D12CommandQueue *queue = nullptr;
    if (FAILED(dev->CreateCommandQueue(&qd, IID_PPV_ARGS(&queue))) || !queue) {
        fprintf(stderr, "FAIL: CreateCommandQueue failed\n");
        return 1;
    }
    D3D12_COMMAND_QUEUE_DESC qd_read = queue->GetDesc();
    if (qd_read.Type != D3D12_COMMAND_LIST_TYPE_DIRECT) {
        fprintf(stderr, "FAIL: ID3D12CommandQueue::GetDesc ABI mismatch (type=%d)\n", (int)qd_read.Type);
        return 1;
    }

    D3D12_DESCRIPTOR_HEAP_DESC rtv_hd = {};
    rtv_hd.Type = D3D12_DESCRIPTOR_HEAP_TYPE_RTV;
    rtv_hd.NumDescriptors = 2;
    ID3D12DescriptorHeap *rtv_heap = nullptr;
    if (FAILED(dev->CreateDescriptorHeap(&rtv_hd, IID_PPV_ARGS(&rtv_heap)))) return 1;

    D3D12_DESCRIPTOR_HEAP_DESC srv_hd = {};
    srv_hd.Type = D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV;
    srv_hd.NumDescriptors = 16;
    srv_hd.Flags = D3D12_DESCRIPTOR_HEAP_FLAG_SHADER_VISIBLE;
    ID3D12DescriptorHeap *srv_heap = nullptr;
    if (FAILED(dev->CreateDescriptorHeap(&srv_hd, IID_PPV_ARGS(&srv_heap)))) return 1;

    g_srv_cpu_start = srv_heap->GetCPUDescriptorHandleForHeapStart();
    g_srv_gpu_start = srv_heap->GetGPUDescriptorHandleForHeapStart();
    g_srv_inc = dev->GetDescriptorHandleIncrementSize(D3D12_DESCRIPTOR_HEAP_TYPE_CBV_SRV_UAV);
    if (g_srv_cpu_start.ptr == 0 || g_srv_gpu_start.ptr == 0 || g_srv_inc == 0) {
        fprintf(stderr, "FAIL: SRV descriptor handle ABI check failed\n");
        return 1;
    }

    /* 4. Create offscreen render target (1280x720 RGBA8) + star-chart DEFAULT texture + upload buffer */
    D3D12_HEAP_PROPERTIES hp_def = {};
    hp_def.Type = D3D12_HEAP_TYPE_DEFAULT;
    D3D12_HEAP_PROPERTIES hp_up = {};
    hp_up.Type = D3D12_HEAP_TYPE_UPLOAD;

    D3D12_RESOURCE_DESC rt_desc = {};
    rt_desc.Dimension = D3D12_RESOURCE_DIMENSION_TEXTURE2D;
    rt_desc.Width = 1280;
    rt_desc.Height = 720;
    rt_desc.DepthOrArraySize = 1;
    rt_desc.MipLevels = 1;
    rt_desc.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
    rt_desc.SampleDesc.Count = 1;
    rt_desc.Flags = D3D12_RESOURCE_FLAG_ALLOW_RENDER_TARGET;
    ID3D12Resource *rt_tex = nullptr;
    if (FAILED(dev->CreateCommittedResource(&hp_def, D3D12_HEAP_FLAG_NONE, &rt_desc,
                                            D3D12_RESOURCE_STATE_RENDER_TARGET, nullptr, IID_PPV_ARGS(&rt_tex)))) return 1;
    D3D12_CPU_DESCRIPTOR_HANDLE rtv_h = rtv_heap->GetCPUDescriptorHandleForHeapStart();
    dev->CreateRenderTargetView(rt_tex, nullptr, rtv_h);

    D3D12_RESOURCE_DESC tex_desc = {};
    tex_desc.Dimension = D3D12_RESOURCE_DIMENSION_TEXTURE2D;
    tex_desc.Width = tex_w;
    tex_desc.Height = tex_h;
    tex_desc.DepthOrArraySize = 1;
    tex_desc.MipLevels = 1;
    tex_desc.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
    tex_desc.SampleDesc.Count = 1;
    ID3D12Resource *atlas_tex = nullptr;
    if (FAILED(dev->CreateCommittedResource(&hp_def, D3D12_HEAP_FLAG_NONE, &tex_desc,
                                            D3D12_RESOURCE_STATE_COPY_DEST, nullptr, IID_PPV_ARGS(&atlas_tex)))) return 1;

    UINT pitch = ((tex_w * 4u) + 255u) & ~255u;
    D3D12_RESOURCE_DESC up_desc = {};
    up_desc.Dimension = D3D12_RESOURCE_DIMENSION_BUFFER;
    up_desc.Width = (UINT64)pitch * tex_h;
    up_desc.Height = 1;
    up_desc.DepthOrArraySize = 1;
    up_desc.MipLevels = 1;
    up_desc.SampleDesc.Count = 1;
    up_desc.Layout = D3D12_TEXTURE_LAYOUT_ROW_MAJOR;
    ID3D12Resource *up_buf = nullptr;
    if (FAILED(dev->CreateCommittedResource(&hp_up, D3D12_HEAP_FLAG_NONE, &up_desc,
                                            D3D12_RESOURCE_STATE_GENERIC_READ, nullptr, IID_PPV_ARGS(&up_buf)))) return 1;

    void *mapped = nullptr;
    D3D12_RANGE rr = {0, 0};
    if (FAILED(up_buf->Map(0, &rr, &mapped))) return 1;
    for (uint32_t y = 0; y < tex_h; ++y) {
        memcpy((uint8_t *)mapped + (SIZE_T)y * pitch, rgba + (SIZE_T)y * tex_w * 4u, (SIZE_T)tex_w * 4u);
    }
    up_buf->Unmap(0, nullptr);
    HeapFree(GetProcessHeap(), 0, rgba);

    ID3D12CommandAllocator *alloc = nullptr;
    ID3D12GraphicsCommandList *cl = nullptr;
    ID3D12Fence *fence = nullptr;
    HANDLE ev = CreateEventW(nullptr, FALSE, FALSE, nullptr);
    if (FAILED(dev->CreateCommandAllocator(D3D12_COMMAND_LIST_TYPE_DIRECT, IID_PPV_ARGS(&alloc)))) return 1;
    if (FAILED(dev->CreateCommandList(0, D3D12_COMMAND_LIST_TYPE_DIRECT, alloc, nullptr, IID_PPV_ARGS(&cl)))) return 1;
    if (FAILED(dev->CreateFence(0, D3D12_FENCE_FLAG_NONE, IID_PPV_ARGS(&fence)))) return 1;

    /* Upload texture + transition to PIXEL_SHADER_RESOURCE */
    D3D12_TEXTURE_COPY_LOCATION src_loc = {};
    src_loc.pResource = up_buf;
    src_loc.Type = D3D12_TEXTURE_COPY_TYPE_PLACED_FOOTPRINT;
    src_loc.PlacedFootprint.Footprint.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
    src_loc.PlacedFootprint.Footprint.Width = tex_w;
    src_loc.PlacedFootprint.Footprint.Height = tex_h;
    src_loc.PlacedFootprint.Footprint.Depth = 1;
    src_loc.PlacedFootprint.Footprint.RowPitch = pitch;
    D3D12_TEXTURE_COPY_LOCATION dst_loc = {};
    dst_loc.pResource = atlas_tex;
    dst_loc.Type = D3D12_TEXTURE_COPY_TYPE_SUBRESOURCE_INDEX;
    cl->CopyTextureRegion(&dst_loc, 0, 0, 0, &src_loc, nullptr);

    D3D12_RESOURCE_BARRIER b = {};
    b.Type = D3D12_RESOURCE_BARRIER_TYPE_TRANSITION;
    b.Transition.pResource = atlas_tex;
    b.Transition.Subresource = D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES;
    b.Transition.StateBefore = D3D12_RESOURCE_STATE_COPY_DEST;
    b.Transition.StateAfter = D3D12_RESOURCE_STATE_PIXEL_SHADER_RESOURCE;
    cl->ResourceBarrier(1, &b);
    if (FAILED(cl->Close())) return 1;

    ID3D12CommandList *lists[1] = {cl};
    queue->ExecuteCommandLists(1, lists);
    queue->Signal(fence, 1);
    if (fence->GetCompletedValue() < 1) {
        fence->SetEventOnCompletion(1, ev);
        WaitForSingleObject(ev, 5000);
    }

    D3D12_CPU_DESCRIPTOR_HANDLE tex_cpu = {};
    D3D12_GPU_DESCRIPTOR_HANDLE tex_gpu = {};
    test_srv_alloc(nullptr, &tex_cpu, &tex_gpu);
    D3D12_SHADER_RESOURCE_VIEW_DESC sd = {};
    sd.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
    sd.ViewDimension = D3D12_SRV_DIMENSION_TEXTURE2D;
    sd.Shader4ComponentMapping = D3D12_DEFAULT_SHADER_4_COMPONENT_MAPPING;
    sd.Texture2D.MipLevels = 1;
    dev->CreateShaderResourceView(atlas_tex, &sd, tex_cpu);

    /* 5. Initialize Dear ImGui DX12 backend and render one real offscreen frame using the SRV texture */
    IMGUI_CHECKVERSION();
    ImGui::CreateContext();
    ImGuiIO &io = ImGui::GetIO();
    io.DisplaySize = ImVec2(1280.0f, 720.0f);
    io.DeltaTime = 1.0f / 60.0f;

    ImGui_ImplDX12_InitInfo ii = {};
    ii.Device = dev;
    ii.CommandQueue = queue;
    ii.NumFramesInFlight = 2;
    ii.RTVFormat = DXGI_FORMAT_R8G8B8A8_UNORM;
    ii.DSVFormat = DXGI_FORMAT_UNKNOWN;
    ii.SrvDescriptorHeap = srv_heap;
    ii.SrvDescriptorAllocFn = test_srv_alloc;
    ii.SrvDescriptorFreeFn = test_srv_free;
    if (!ImGui_ImplDX12_Init(&ii)) {
        fprintf(stderr, "FAIL: ImGui_ImplDX12_Init failed\n");
        return 1;
    }

    ImGui_ImplDX12_NewFrame();
    ImGui::NewFrame();
    ImGui::Begin("AtlasSmoke");
    ImGui::GetWindowDrawList()->AddImage((ImTextureID)tex_gpu.ptr, ImVec2(0, 0), ImVec2(640, 360));
    ImGui::Text("Celestial Path DX12 SRV Smoke OK");
    ImGui::End();
    ImGui::Render();

    if (FAILED(alloc->Reset()) || FAILED(cl->Reset(alloc, nullptr))) return 1;
    cl->OMSetRenderTargets(1, &rtv_h, FALSE, nullptr);
    ID3D12DescriptorHeap *heaps[1] = {srv_heap};
    cl->SetDescriptorHeaps(1, heaps);
    ImGui_ImplDX12_RenderDrawData(ImGui::GetDrawData(), cl);
    if (FAILED(cl->Close())) return 1;
    queue->ExecuteCommandLists(1, lists);
    queue->Signal(fence, 2);
    if (fence->GetCompletedValue() < 2) {
        fence->SetEventOnCompletion(2, ev);
        WaitForSingleObject(ev, 5000);
    }

    ImGui_ImplDX12_Shutdown();
    ImGui::DestroyContext();
    CloseHandle(ev);
    fence->Release();
    cl->Release();
    alloc->Release();
    up_buf->Release();
    atlas_tex->Release();
    rt_tex->Release();
    srv_heap->Release();
    rtv_heap->Release();
    queue->Release();
    dev->Release();

    printf("DX12_IMGUI_SRV_SMOKETEST_PASSED (tex=%ux%u, srvSlots=%u, gpuFence=2)\n", tex_w, tex_h, g_srv_next);
    return 0;
}
