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
    CP_UI_ACTION_RETURN_MAIN = 3,
    CP_UI_ACTION_COMBAT_START = 4,   /* start a Chronicle run in the current instance field (run_profile) */
    CP_UI_ACTION_COMBAT_ABORT = 5,   /* abort the run; spawned actors leave */
    CP_UI_ACTION_TEST_SPAWN = 6      /* spawn [TestSpawn] candidate test_index in front of the player */
} CpUiAction;

/* [TestSpawn] candidate list shared with the overlay (names are ASCII internal character names). */
#define CP_TEST_SPAWN_MAX 16u
#define CP_TEST_NAME_LEN 64u   /* longest 2.06.1 boss candidate name is 49 characters */

typedef enum CpRunProfile {
    CP_RUN_PROFILE_STANDARD = 0,     /* bandit packs */
    CP_RUN_PROFILE_TWISTED = 1,      /* packs mixed with twisted (allied-faction) soldiers made hostile */
    CP_RUN_PROFILE_DENSITY = 2,      /* [Density] Total actors in packs (map-scale load test) */
    CP_RUN_PROFILE_STRESS = 3        /* [Density] StressTotal actors, same pack rules */
} CpRunProfile;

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
    /* PoC #2 combat loop (published by the server pump) */
    uint32_t combat_enabled;
    uint32_t combat_phase;
    uint32_t combat_profile;
    int32_t combat_planned;
    int32_t combat_spawned;
    int32_t combat_kills;
    int32_t combat_alive;
    uint32_t combat_boss_state;    /* 0 none, 1 alive, 2 dead, 3 gone, 4 refused, 5 off ([Density] Boss=0) */
    uint32_t combat_reward_state;  /* 0 none, 1 paid, 2 refused */
    int32_t combat_overrides;
    uint32_t combat_last_error;
    char combat_phase_name[16];
    /* Spawn verification harness ([TestSpawn]) */
    uint32_t test_count;           /* candidates with a resolved key */
    uint32_t test_next;            /* candidate the hotkey spawns next */
    int32_t test_alive;            /* living test actors */
    char test_names[CP_TEST_SPAWN_MAX][CP_TEST_NAME_LEN];
    /* Run HUD and density test */
    int32_t combat_purge_kills;    /* pack + twisted slain this run */
    int32_t combat_purge_alive;    /* pack + twisted on the field */
    int32_t combat_purge_gone;     /* pack + twisted that vanished without a death */
    int32_t combat_spawn_failed;   /* planned spawns the game refused */
    uint32_t combat_wave;          /* density waves started */
    uint32_t combat_waves;         /* density waves planned (0 for other profiles) */
    uint32_t combat_run_ms;        /* elapsed run time, frozen at the end */
    uint32_t combat_phase_age_ms;  /* time since the last phase change */
    uint32_t client_fps;           /* game frames in the last second (0 = no sample yet) */
    uint32_t client_worst_us;      /* longest frame interval in the last second */
    uint32_t density_total;        /* [Density] Total (Atlas button label) */
    uint32_t stress_total;         /* [Density] StressTotal */
    uint32_t density_next_wave_at; /* [Density] NextWaveAt: the next pack comes at this many left on the field */
    uint32_t hud_enabled;          /* [Overlay] RunHud */
    float hud_pos[2];              /* [Overlay] HudX / HudY (fractions of the screen) */
} CpOverlaySnapshot;

/* Run HUD rules shared by the overlay and the self-test. */
#define CP_RUN_HUD_LINGER_MS 10000u

/* Still to kill: planned, minus slain, minus those that vanished, minus spawns the game refused. */
static inline int32_t cp_run_remaining(int32_t planned, int32_t slain, int32_t gone, int32_t failed) {
    int32_t r = planned - slain - gone - failed;
    return r > 0 ? r : 0;
}

/* Running (SPAWNING..REWARD) or benchmarking. */
static inline bool cp_run_phase_is_live(uint32_t phase) { return (phase >= 1u && phase <= 5u) || phase == 8u; }

/* The HUD shows while a run is live inside Field 200 / 300, and for CP_RUN_HUD_LINGER_MS after it ends. */
static inline bool cp_run_hud_visible(const CpOverlaySnapshot *s) {
    if (!s || !s->combat_enabled || !s->hud_enabled) return false;
    if (s->field_key != 200u && s->field_key != 300u) return false;
    if (cp_run_phase_is_live(s->combat_phase)) return true;
    return (s->combat_phase == 6u || s->combat_phase == 7u) && s->combat_phase_age_ms < CP_RUN_HUD_LINGER_MS;
}

typedef struct CpOverlayLaunchRequest {
    uint32_t action;           /* CpUiAction */
    uint32_t target_field_key; /* 1, 200, or 300 */
    float pos[3];
    char label[64];
    uint32_t run_profile;      /* CpRunProfile (COMBAT_START, or the auto-started run of an ENTER action) */
    uint32_t auto_start;       /* ENTER_*: start a Chronicle run after arrival */
    uint32_t test_index;       /* TEST_SPAWN: [TestSpawn] candidate index */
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
