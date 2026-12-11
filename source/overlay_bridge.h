/* Celestial Path -- C/C++ bridge between core hooks (CelestialPath.c) and standalone DX12 ImGui overlay (overlay_dx12.cpp). */
#ifndef CELESTIAL_PATH_OVERLAY_BRIDGE_H
#define CELESTIAL_PATH_OVERLAY_BRIDGE_H

#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef enum CpUiAction {
    CP_UI_ACTION_NONE = 0,
    CP_UI_ACTION_ENTER_FIELD_HERE = 1,
    CP_UI_ACTION_ENTER_FIELD_POS = 2,
    CP_UI_ACTION_RETURN_MAIN = 3
} CpUiAction;

typedef struct CpOverlaySnapshot {
    uint32_t field_key;
    uint32_t in_instance;
    uint32_t save_block_enabled;
    uint32_t pause_while_open;
    uint32_t has_saved_return;
    float player_pos[3];
    float saved_return_pos[3];
    float abyss_preset_pos[3];
    int32_t appear_blocked;
    int32_t null_owner_guarded;
    int32_t openui_acks;
    int32_t astrolabe_triggers;
    uint32_t astrolabe_use_info_key;
} CpOverlaySnapshot;

typedef struct CpOverlayLaunchRequest {
    uint32_t action;           /* CpUiAction */
    uint32_t target_field_key; /* 1, 200, or 300 */
    float pos[3];
    char label[64];
} CpOverlayLaunchRequest;

typedef struct CpOverlayDiag {
    int32_t started;
    int32_t hooks_installed;
    int32_t imgui_ready;
    int32_t atlas_open;
    int32_t tex_loaded;
    uint32_t tex_width;
    uint32_t tex_height;
    uint32_t rtv_format;
    uint32_t buffer_count;
    uint32_t width;
    uint32_t height;
    int64_t present_frames;
    int64_t rendered_frames;
    int64_t resize_count;
} CpOverlayDiag;

/* Implemented by CelestialPath.c */
void cp_core_log(const char *fmt, ...);

/* Implemented by overlay_dx12.cpp */
void cp_overlay_start(const wchar_t *asi_dir, bool enabled);
void cp_overlay_notify_game_frame_tick(void);
void cp_overlay_request_toggle(const char *reason);
void cp_overlay_set_open(bool open, const char *reason);
bool cp_overlay_is_open(void);
void cp_overlay_update_snapshot(const CpOverlaySnapshot *snap);
bool cp_overlay_consume_launch(CpOverlayLaunchRequest *out_req);
void cp_overlay_get_diag(CpOverlayDiag *out_diag);

/* Pure testable helper: maps TYPELESS DXGI backbuffer formats to non-typeless RTV formats. */
uint32_t cp_dxgi_format_non_typeless(uint32_t dxgi_format);

#ifdef __cplusplus
}
#endif

#endif /* CELESTIAL_PATH_OVERLAY_BRIDGE_H */
