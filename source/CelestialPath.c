/* Celestial Path -- PoC #1 / #2 runtime for Crimson Desert 2.06.1 (1.0.0.3850).
 *
 * PoC #2 (PLAN.md Phase 3, combat_loop.c): one full mapping cycle inside RoguelikeField (200) / BossRushField (300):
 *   multi-pack spawn, scoped twisted-ally hostility, kill tracking + reclamation, boss + stat scaling, reward, return.
 *
 * Goal (PLAN.md Phase 2, PoC #1):
 *   Verify arbitrary rootlevel instance field entry and clean return to MainField (1):
 *     - Enter BossRushField (300) or RoguelikeField (200) at the player's current world position
 *       (any outdoor Pywel spot or Abyss) OR at an Abyss preset coordinate via
 *       LoadingManager::QueueRequest (0x8BCE30) + ClientRequest::BuildReloadStageStart (0xDC5560).
 *     - Return cleanly to MainField (1) at the saved pre-entry transform via BuildReloadStageStart(1),
 *       and probe/test native ReturnFromInstanceField (0x7562A0) when InstanceReturnSnapshot is set.
 *     - Enforce double save-block protection (SaveCatalogue::CheckSaveRules 0x1AB60C0) while outside
 *       MainField (1) so test instances cannot write into the player's save.
 *
 * Read-only on game binaries/archives. No hook is installed unless the host is CrimsonDesert.exe,
 * executable SHA-256 matches, every 32-byte function signature, every hard code gate and every vtable pointer
 * gate match (gates_2_06_1.h, generated from data/2.06.1/poc2_addresses.json).
 * MinHook is distributed under its own license in third_party/minhook.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <bcrypt.h>
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <math.h>
#include <wchar.h>
#include <intrin.h>
#include "MinHook.h"
#include "gates_2_06_1.h"
#include "overlay_bridge.h"

#define CP_VERSION "0.4.0-dev.3"

/* Return addresses verified by verify_gates.py against CrimsonDesert.exe 1.0.0.3850. */
#define CP_RET_LOADSLOT_QUEUE          0x98EC6D5u  /* LoadSlot's QueueRequest call (soft .sxdata gate) */
#define CP_RET_MANUAL_CHECK            0xEA45DEBu  /* WriteSlotGuarded's CheckSaveRules call (soft .sxdata gate) */
#define CP_RET_AUTO_CHECK              0xBD11F97u  /* WriteAutoSlot's CheckSaveRules call (soft .sxdata gate) */
#define CP_RET_RELOAD_WORKER_MOVEFIELD 0x2C89B5Au  /* TrocTrReloadStageStartReq worker's MoveField call (hard gate) */

/* Verified object offsets (checked against data/2.06.1/poc1_addresses.json by verify_gates.py). */
#define OFF_ACTOR_KEY                0x60u
#define OFF_ACTOR_COMPONENTS         0x68u
#define OFF_COMP_STATUS_OR_INST      0x20u
#define OFF_COMP_FIELD_INFO          0x1A0u
#define OFF_FIELD_COMP_INDEX         0x28u
#define OFF_FIELD_INFO_KEY           0x00u
#define OFF_FIELD_INFO_LEVEL_IDX     0x0Au
#define OFF_FIELD_INFO_IS_INSTANCE   0x79u
#define OFF_FIELD_INFO_ROLLBACK      0x7Au
#define OFF_MOVEDESC_FIELD_KEY       0x00u
#define OFF_MOVEDESC_IS_CROSS_FIELD  0x0Cu
#define OFF_MOVEDESC_IS_SAME_RELOAD  0x0Du
#define OFF_MOVEDESC_RELOAD_FLAG2    0x0Eu
#define OFF_CLIENTAPP_LOADING_MGR    0x10u
#define OFF_CLIENTAPP_UIPHASE_MGR    0x20u
#define OFF_CLIENTAPP_ACTOR_MGR      0x30u
#define OFF_UIPHASE_CURRENT_PHASE    0x30u
#define OFF_UIPHASE_CURRENT_SCREEN   0x32u
#define OFF_UIPHASE_SCREEN_FLAGS     0x41u
#define OFF_WORLDSYS_LOADING_MGR     0x60u
#define OFF_WORLDSYS_SNAPSHOT_MGR    0x88u
#define OFF_SNAPSHOT_MGR_PTR         0xA8u
#define OFF_SESSION_WRAPPER_SESSION  0x18u
#define OFF_FRAMEWORK_CONNECTED      0x112u
#define OFF_LOAD_STAGE               0x18u
#define OFF_LOAD_FLAG_BF             0xBFu
#define OFF_LOAD_FLAG_C8             0xC8u
#define OFF_LOAD_FLAG_CC             0xCCu
#define OFF_COMPLETION_VALUE         0x38u
#define OFF_TLS_REALM_SERVER         0x1FBu
#define OFF_SCOPE_ACTOR              0x08u
#define OFF_SCOPE_VALID              0x10u
#define OFF_USER_SCOPE_LOCK_OWNER    0x28u
#define OFF_ACTOR_REGISTRY_MGR       0x08u
#define OFF_SERVER_ACTOR_COMP_ARRAY  0x78u
#define OFF_SERVER_ACTOR_COMP_COUNT  0x80u
#define OFF_SERVER_ACTOR_CHILD_COUNT 0xB8u
#define OFF_OWNER_COMP_HIDDEN        0x130u
#define OFF_OWNER_HIDDEN_FLAG        0x18u
#define OFF_STREAM_BUFFER_PTR        0x10u
#define OFF_STREAMBUF_SIZE           0x08u
#define OFF_SKILL_LIST1_PTR          0x28u
#define OFF_SKILL_LIST1_COUNT        0x10u
#define OFF_SKILL_MAP2_PTR           0x30u
#define OFF_SKILL_MAP2_COUNT         0x0Cu
#define OFF_SKILL_MAP2_ENTRIES       0x20u
#define OFF_SKILL_MAP2_SUBCOUNT      0x18u
#define OFF_SKILL_LIST3_COUNT        0x60u
#define OFF_SKILL_LIST4_COUNT        0x88u
#define OFF_SKILL_LIST5_COUNT        0x228u
#define OFF_PACKET_TOTAL_LEN         0x10u
#define OFF_PACKET_RAW_PTR           0x18u
#define OFF_PACKET_RAW_PAYLOAD_LEN   0x03u

#define CP_OPENUI_ACK_HEADER_LEN     5u
#define CP_OPENUI_ACK_PAYLOAD_LEN    8u
#define CP_DEFAULT_ASTROLABE_USE_KEY 997011u
#define CP_UIPHASE_INGAME            4u
#define CP_UISCREEN_MAINMENU         0x0Du
#define CP_UISCREEN_INGAMEMENU       0x0Eu
#define CP_UISCREEN_COUNT            18u

#define CP_FIELD_MAIN                1u
#define CP_FIELD_ROGUELIKE           200u
#define CP_FIELD_BOSSRUSH            300u

#define CP_LOADING_REQUEST_SIZE      0x160u
#define CP_SELF_SCOPE_SIZE           0x20u
#define CP_USER_SCOPE_SIZE           0x30u
#define CP_STREAM_SIZE               0x18u
#define CP_APPEAR_OVERSIZED_MIN      0x7FBFu  /* 0xEC2D304: (size + 2) >= 0x7FC1 triggers infinite loop */
#define CP_VTABLE_USER_GET_SESSION   (0x48u / sizeof(void *))
#define CP_VTABLE_LOCK_RELEASE       (0x148u / sizeof(void *))
#define CP_VTABLE_ACTORMGR_FIND      (0x20u / sizeof(void *))
#define CP_VTABLE_STREAM_DTOR        (0x00u / sizeof(void *))
#define CP_VTABLE_ACTOR_SERIALIZE    (0x148u / sizeof(void *))
#define CP_VTABLE_ACTOR_GET_OWNER    (0x160u / sizeof(void *))
#define CP_VTABLE_COMP_SERIALIZE     (0xC8u / sizeof(void *))

/* Native function signatures verified from 1.0.0.3850 disassembly. */
typedef void (*FrameUpdateFn)(void *);
typedef void (*QueueFn)(void *, const uint8_t *);
typedef uint32_t *(*CheckSaveFn)(void *, uint32_t *, void *, void *);
typedef void (*MoveFieldFn)(void *self, void *user_actor, uint8_t *desc,
                            const void *target_xform, uint8_t *reason,
                            uint8_t flag6, uint8_t flag7);
typedef uint32_t *(*CrossFieldTransferFn)(void *self, uint32_t *out_err, const uint8_t *desc);
typedef struct CpSessionList CpSessionList;
typedef struct CpActorKeyList CpActorKeyList;
typedef void (*SendActorAppearFn)(uint8_t flag, const CpSessionList *sessions, const CpActorKeyList *actor_keys);
typedef void *(*LookupSceneCompFn)(void *owner);
typedef uint32_t *(*TrocOpenUIAckFn)(void *self, uint32_t *err_out, void *packet);
typedef float (*GetMenuTimeScaleFn)(void *ui_control_mgr);
typedef void (*UiPhaseRequestMenuFn)(void *ui_phase_mgr, uint8_t screen_id, uint8_t open_bool);
typedef void *(*StreamCtorFn)(void *stream_18b, uint32_t initial_cap);
typedef void (*StreamDtorFn)(void *stream_18b, uint32_t delete_flag);
typedef void *(*ActorMgrFindFn)(void *actor_mgr, uint8_t *out_scope_20b, uint32_t actor_key);
typedef uint8_t *(*ActorGetOwnerFn)(void *actor);
typedef void (*ActorSerializeFn)(void *actor, void *stream);
typedef void (*CompSerializeFn)(void *comp, void *stream);
typedef void *(*LoadingReqCtorFn)(uint8_t *);
typedef void (*LoadingReqDtorFn)(uint8_t *);
typedef void (*BuildReloadStageStartFn)(void *session, uint32_t unused_edx,
                                        const uint32_t *stage_key,
                                        const uint32_t *target_field_key,
                                        const uint32_t *anchor_actor_key,
                                        const void *transform_40b,
                                        const uint8_t *dismount_bool);
typedef void (*ReturnFromInstanceFn)(void *comp_0x20);
typedef void *(*GetSelfPlayerFn)(void *client_actor_mgr, uint8_t *out_scope_20b);
typedef void *(*GetUserActorFn)(void *client_player_actor, uint8_t *out_scope_30b);
typedef uint8_t *(*FieldInfoFindFn)(void *field_info_mgr, uint32_t field_idx);
typedef uint32_t *(*XformFromPacketFn)(uint32_t *out_err, const void *ref_req, void *out_snap);
typedef void *(*TransformGetFn)(const void *snap, void *out_world_40b);
typedef void (*ScopeReleaseFn)(uint8_t *scope);

/* ------------------------------------------------------------------ pure structs & helpers (selftest) ---- */

/* Engine 40-byte Transform (verified at 0x787964, 0x3EF900, and 0xDC5676):
 * +0x00 scale[3], +0x0C quat[4], +0x1C pos[3]. */
typedef struct CpTransform {
    float scale[3];
    float quat[4];
    float pos[3];
} CpTransform;
_Static_assert(offsetof(CpTransform, scale) == 0x00, "CpTransform.scale");
_Static_assert(offsetof(CpTransform, quat)  == 0x0C, "CpTransform.quat");
_Static_assert(offsetof(CpTransform, pos)   == 0x1C, "CpTransform.pos");
_Static_assert(sizeof(CpTransform)          == 0x28, "CpTransform.size");

typedef struct CpRefRequest {
    uint32_t ref_key;
    float scale[3];
    float rotation[4];
    float position[3];
    uint8_t c;
    uint8_t pad[3];
} CpRefRequest;
_Static_assert(offsetof(CpRefRequest, scale)    == 0x04, "CpRefRequest.scale");
_Static_assert(offsetof(CpRefRequest, rotation) == 0x10, "CpRefRequest.rotation");
_Static_assert(offsetof(CpRefRequest, position) == 0x20, "CpRefRequest.position");
_Static_assert(offsetof(CpRefRequest, c)        == 0x2C, "CpRefRequest.c");

struct CpSessionList {
    void *const *data;
    uint32_t count;
    uint32_t cap;
};
_Static_assert(offsetof(CpSessionList, data)  == 0x00, "CpSessionList.data");
_Static_assert(offsetof(CpSessionList, count) == 0x08, "CpSessionList.count");

struct CpActorKeyList {
    const uint32_t *data;
    uint32_t count;
    uint32_t cap;
};
_Static_assert(offsetof(CpActorKeyList, data)  == 0x00, "CpActorKeyList.data");
_Static_assert(offsetof(CpActorKeyList, count) == 0x08, "CpActorKeyList.count");

static void put_ptr(uint8_t *p, const void *v) { memcpy(p, &v, sizeof(v)); }

static void cp_init_transform(CpTransform *t, const float pos[3], const float quat[4]) {
    t->scale[0] = 1.0f; t->scale[1] = 1.0f; t->scale[2] = 1.0f;
    float qx = 0.0f, qy = 0.0f, qz = 0.0f, qw = 1.0f;
    if (quat && isfinite(quat[0]) && isfinite(quat[1]) && isfinite(quat[2]) && isfinite(quat[3])) {
        float n2 = quat[0] * quat[0] + quat[1] * quat[1] + quat[2] * quat[2] + quat[3] * quat[3];
        if (n2 > 1e-6f && isfinite(n2)) {
            float inv = 1.0f / sqrtf(n2);
            qx = quat[0] * inv; qy = quat[1] * inv; qz = quat[2] * inv; qw = quat[3] * inv;
        }
    }
    t->quat[0] = qx; t->quat[1] = qy; t->quat[2] = qz; t->quat[3] = qw;
    t->pos[0] = pos ? pos[0] : 0.0f;
    t->pos[1] = pos ? pos[1] : 0.0f;
    t->pos[2] = pos ? pos[2] : 0.0f;
}

static bool cp_transform_valid(const CpTransform *t) {
    return t &&
           isfinite(t->pos[0]) && isfinite(t->pos[1]) && isfinite(t->pos[2]) &&
           isfinite(t->quat[0]) && isfinite(t->quat[1]) && isfinite(t->quat[2]) && isfinite(t->quat[3]) &&
           isfinite(t->scale[0]) && isfinite(t->scale[1]) && isfinite(t->scale[2]);
}

static void cp_apply_reload_request_flags(uint8_t req[CP_LOADING_REQUEST_SIZE]) {
    /* Exact flags set by client fast-travel/reload callers 0x78792E..0x787942 and 0xC29742..0xC29752. */
    uint16_t stage_word = 0x0905u; /* stage=5, substate=9 */
    memcpy(req + OFF_LOAD_STAGE, &stage_word, 2);
    req[OFF_LOAD_FLAG_BF] = 1;
    req[OFF_LOAD_FLAG_C8] = 1;
    req[OFF_LOAD_FLAG_CC] = 4;
}

static uint32_t cp_save_block_code(uint32_t current, bool enabled, bool in_instance, uint32_t return_rva,
                                   uint32_t manual_code, uint32_t auto_code) {
    if (current != 0 || !enabled || !in_instance) return current;
    uint32_t code = (return_rva == CP_RET_AUTO_CHECK) ? auto_code : manual_code;
    return code ? code : current;
}

static bool cp_should_promote_cross_field(uint32_t return_rva, uint32_t desc_field_key,
                                          uint32_t armed_target, ULONGLONG now_tick,
                                          ULONGLONG expire_tick) {
    if (armed_target == 0 || desc_field_key != armed_target) return false;
    if (return_rva != CP_RET_RELOAD_WORKER_MOVEFIELD) return false;
    if (now_tick > expire_tick) return false;
    return true;
}

static void cp_promote_move_desc_cross_field(uint8_t desc[0x10]) {
    /* Exact cross-field transfer flags verified at 0x2C6B205 and 0x2D5DC88:
     * +0x0C = 1 (isCrossField), +0x0D = 0 (isSameFieldReload), +0x0E = 0 (reloadFlag2). */
    desc[OFF_MOVEDESC_IS_CROSS_FIELD] = 1;
    desc[OFF_MOVEDESC_IS_SAME_RELOAD] = 0;
    desc[OFF_MOVEDESC_RELOAD_FLAG2]   = 0;
}

static bool cp_appear_packet_oversized(uint32_t packet_bytes) {
    /* SendAppearBatch (0xEC2D304) compares (packet_bytes + current_payload + 2) >= 0x7FC1.
     * When packet_bytes >= 0x7FBF (32,703), even an empty 0x07D5 batch fails forever and leaks 32 KB/iter. */
    return packet_bytes >= CP_APPEAR_OVERSIZED_MIN;
}

static bool cp_actor_key_is_player(uint32_t key) {
    return (key & 0xF0000000u) == 0xA0000000u;
}

static bool cp_should_inspect_appear_actor(uint32_t key, bool transition_window, uint32_t batch_count) {
    return cp_actor_key_is_player(key) || (transition_window && batch_count <= 128u);
}

static uint32_t cp_skill_estimate_bytes(uint32_t c1, uint32_t map2_buckets, uint32_t map2_sub,
                                        uint32_t c3, uint32_t c4, uint32_t c5) {
    /* Matches ServerSkillActorComponent::SerializeAppear (0xD2F6E10):
     * S0(~27B fixed) + S1(4 + n*63) + S2(4 + b*8 + sub*29) + S3(4 + n*54) + S4(4 + n*54) + S5(4 + n*4). */
    return 27u + (4u + c1 * 63u) + (4u + map2_buckets * 8u + map2_sub * 29u) +
           (4u + c3 * 54u) + (4u + c4 * 54u) + (4u + c5 * 4u);
}

static bool cp_parse_openui_ack_bytes(uint16_t total_len, const uint8_t *raw, size_t raw_cap,
                                      uint32_t *out_actor_key, uint32_t *out_use_info_key) {
    if (!raw || raw_cap < (CP_OPENUI_ACK_HEADER_LEN + CP_OPENUI_ACK_PAYLOAD_LEN)) return false;
    if (total_len < CP_OPENUI_ACK_HEADER_LEN) return false;
    uint16_t payload_len = 0;
    memcpy(&payload_len, raw + OFF_PACKET_RAW_PAYLOAD_LEN, 2);
    if ((uint16_t)(total_len - CP_OPENUI_ACK_HEADER_LEN) != payload_len) return false;
    if (payload_len != CP_OPENUI_ACK_PAYLOAD_LEN) return false;
    if (out_actor_key)    memcpy(out_actor_key,    raw + CP_OPENUI_ACK_HEADER_LEN, 4);
    if (out_use_info_key) memcpy(out_use_info_key, raw + CP_OPENUI_ACK_HEADER_LEN + 4u, 4);
    return true;
}

static bool cp_should_pause_game(bool pause_enabled, bool atlas_open, bool loading_complete, uint32_t last_field_key) {
    return pause_enabled && atlas_open && loading_complete && (last_field_key != 0u);
}

static bool cp_is_closable_ingame_screen(uint8_t screen_id) {
    return screen_id == CP_UISCREEN_MAINMENU || screen_id == CP_UISCREEN_INGAMEMENU;
}

static bool cp_parse_floats(const wchar_t *text, float *out, unsigned count) {
    const wchar_t *p = text;
    for (unsigned i = 0; i < count; ++i) {
        wchar_t *end;
        float v = wcstof(p, &end);
        if (end == p || !isfinite(v)) return false;
        out[i] = v;
        p = end;
        while (*p == L' ' || *p == L',' || *p == L'\t') ++p;
    }
    return true;
}

/* ------------------------------------------------------------------ runtime state ---------------- */

static uint8_t *image;
static uintptr_t image_size;

typedef struct Config {
    bool enabled;
    bool save_block;
    bool overlay_enabled;
    bool pause_while_open;
    uint32_t astrolabe_use_info_key;
    float y_offset;
    bool use_outdoor_override;
    float outdoor_override_pos[3];
    float abyss_preset_pos[3];
    UINT key_enter_300_here;
    UINT key_enter_200_here;
    UINT key_enter_300_abyss;
    UINT key_return_reload;
    UINT key_return_native;
    UINT key_status;
    UINT key_toggle_atlas;
} Config;

static Config config = {
    .enabled = true,
    .save_block = true,
    .overlay_enabled = true,
    .pause_while_open = true,
    .astrolabe_use_info_key = CP_DEFAULT_ASTROLABE_USE_KEY,
    .y_offset = 0.30f,
    .use_outdoor_override = false,
    .outdoor_override_pos = {0.0f, 0.0f, 0.0f},
    /* BossRushEntranceRevivePoint (1001135, Garden of Trials Entrance in Abyss sky). */
    .abyss_preset_pos = {-10661.75f, 1801.56f, -3881.83f},
    .key_enter_300_here  = '1',
    .key_enter_200_here  = '2',
    .key_enter_300_abyss = '3',
    .key_return_reload   = '4',
    .key_return_native   = '5',
    .key_status          = '6',
    .key_toggle_atlas    = 'A',
};

enum {
    CMD_NONE = 0,
    CMD_ENTER_300_HERE,
    CMD_ENTER_200_HERE,
    CMD_ENTER_300_ABYSS,
    CMD_RETURN_RELOAD,
    CMD_RETURN_NATIVE,
    CMD_STATUS,
};

static volatile LONG pending_command;
static volatile LONG frame_busy;
static volatile LONG in_instance_field;      /* 1 whenever outside MainField (1) or entering an instance */
static volatile LONG save_block_enabled = 1;
static volatile LONG pause_while_open_enabled = 1;
static volatile LONG pending_close_menus;
static volatile LONG64 pending_close_menus_tick;
static volatile LONG soft_auto_ok, soft_manual_ok, soft_loadslot_ok, soft_serialize_comps_ok, soft_skill_layout_ok;
static volatile LONG initialization_status = -1;
static volatile LONG save_pass_logs;
static volatile LONG move_field_logs;
static volatile LONG player_profile_logs;
static volatile LONG baseline_profile_done;
static volatile LONG last_player_key;
static volatile LONG appear_inspect_tid;

/* Single-shot cross-field promotion arm (written on client thread, consumed on embedded server thread). */
static volatile LONG armed_cross_field_target;
static volatile LONG64 armed_cross_field_expire;
static volatile LONG64 last_transition_tick_atomic;

/* Saved MainField (1) transform before entering an instance (client-thread owned). */
static bool saved_return_valid;
static CpTransform saved_return_xform;
static ULONGLONG last_transition_tick;

/* Deferred Atlas launch if an in-game menu (Inventory/MainMenu) must close before reloading. */
static bool deferred_launch_valid;
static CpOverlayLaunchRequest deferred_launch;
static unsigned deferred_launch_wait_frames;

typedef struct Diagnostics {
    volatile LONG frame_calls;
    volatile LONG pump_runs;
    volatile LONG queue_calls;
    volatile LONG save_checks;
    volatile LONG save_blocked;
    volatile LONG last_field_key;
    volatile LONG move_field_calls;
    volatile LONG cross_field_promoted;
    volatile LONG cross_field_calls;
    volatile LONG appear_calls;
    volatile LONG appear_blocked;
    volatile LONG null_owner_guarded;
    volatile LONG openui_acks;
    volatile LONG astrolabe_triggers;
    volatile LONG menus_closed;
    volatile LONG pause_frames;
} Diagnostics;
static Diagnostics diagnostics;

/* PoC #2 combat loop client API (combat_loop.c, included after the PoC #1 hooks). */
enum { CP_RETURN_NONE = 0, CP_RETURN_RELOAD = 1, CP_RETURN_NATIVE = 2 };
static void combat_note_field(uint32_t field_key, uint64_t now);
static void combat_note_loading_request(bool full_reset, const char *why);
static int combat_client_tick(uint64_t now);
static bool combat_defer_return(int kind, const char *label);
static bool combat_blocks_save(void);
static void combat_fill_snapshot(CpOverlaySnapshot *snap);
static void combat_ui_start(uint32_t profile, const char *why);
static void combat_ui_abort(const char *why);
static void combat_ui_status(void);
static void combat_ui_test_spawn_index(uint32_t index, const char *why);
static void combat_arm_autostart(uint32_t field_key, uint32_t profile);
static void combat_log_client_status(void);

static FrameUpdateFn orig_frame_update;
static QueueFn orig_queue;
static CheckSaveFn orig_check_save;
static MoveFieldFn orig_move_field;
static CrossFieldTransferFn orig_cross_field_transfer;
static SendActorAppearFn orig_send_actor_appear;
static LookupSceneCompFn orig_lookup_scene_comp;
static TrocOpenUIAckFn orig_openui_ack;
static GetMenuTimeScaleFn orig_get_menu_time_scale;

static UiPhaseRequestMenuFn game_uiphase_request_menu;
static StreamCtorFn game_stream_ctor;

static LoadingReqCtorFn game_loadreq_ctor;
static LoadingReqDtorFn game_loadreq_dtor;
static BuildReloadStageStartFn game_build_reload;
static ReturnFromInstanceFn game_return_from_instance;
static GetSelfPlayerFn game_get_self_player;
static GetUserActorFn game_get_user_actor;
static FieldInfoFindFn game_field_info_find;
static XformFromPacketFn game_xform_from_packet;
static TransformGetFn game_transform_get;
static ScopeReleaseFn game_scope_release;

#ifndef CP_SELF_TEST
static HMODULE own_module;
static HANDLE log_file = INVALID_HANDLE_VALUE;
static CRITICAL_SECTION log_lock;
static bool log_lock_ready;
extern ULONG _tls_index;

static void log_vmessage(const char *format, va_list args) {
    if (log_file == INVALID_HANDLE_VALUE) return;
    char line[1400];
    SYSTEMTIME t;
    GetLocalTime(&t);
    int head = snprintf(line, sizeof(line), "[%02u:%02u:%02u.%03u] ",
                        t.wHour, t.wMinute, t.wSecond, t.wMilliseconds);
    int n = vsnprintf(line + head, sizeof(line) - head - 3, format, args);
    if (n < 0) return;
    n += head;
    if (n > (int)sizeof(line) - 3) n = (int)sizeof(line) - 3;
    line[n++] = '\r';
    line[n++] = '\n';
    DWORD written;
    EnterCriticalSection(&log_lock);
    WriteFile(log_file, line, (DWORD)n, &written, NULL);
    FlushFileBuffers(log_file);
    LeaveCriticalSection(&log_lock);
}

static void log_message(const char *format, ...) {
    va_list args;
    va_start(args, format);
    log_vmessage(format, args);
    va_end(args);
}

void cp_core_log(const char *format, ...) {
    va_list args;
    va_start(args, format);
    log_vmessage(format, args);
    va_end(args);
}
#else
static void log_message(const char *format, ...) { (void)format; }
void cp_core_log(const char *format, ...) { (void)format; }
void cp_overlay_notify_game_frame_tick(void) {}
void cp_overlay_set_open(bool open, const char *reason) { (void)open; (void)reason; }
void cp_overlay_request_toggle(const char *reason) { (void)reason; }
bool cp_overlay_is_open(void) { return false; }
void cp_overlay_update_snapshot(const CpOverlaySnapshot *snap) { (void)snap; }
bool cp_overlay_consume_launch(CpOverlayLaunchRequest *out_req) { (void)out_req; return false; }
void cp_overlay_get_diag(CpOverlayDiag *out_diag) { if (out_diag) memset(out_diag, 0, sizeof(*out_diag)); }
#endif

static uint32_t rva_of(const void *p) {
    uintptr_t a = (uintptr_t)p, b = (uintptr_t)image;
    return (image && a >= b && a < b + image_size) ? (uint32_t)(a - b) : 0xFFFFFFFFu;
}

static bool cp_readable(const void *p, size_t n) {
    if (!p) return false;
    const uint8_t *a = (const uint8_t *)p, *end = a + n;
    while (a < end) {
        MEMORY_BASIC_INFORMATION mbi;
        if (!VirtualQuery(a, &mbi, sizeof(mbi)) || mbi.State != MEM_COMMIT) return false;
        if (mbi.Protect & (PAGE_GUARD | PAGE_NOACCESS)) return false;
        if (!(mbi.Protect & (PAGE_READONLY | PAGE_READWRITE | PAGE_WRITECOPY | PAGE_EXECUTE_READ |
                             PAGE_EXECUTE_READWRITE | PAGE_EXECUTE_WRITECOPY))) return false;
        a = (const uint8_t *)mbi.BaseAddress + mbi.RegionSize;
    }
    return true;
}

static const void *read_ptr(const void *p) {
    const void *v = NULL;
    if (cp_readable(p, sizeof(v))) memcpy(&v, p, sizeof(v));
    return v;
}

static uint32_t read_u32_global(uint32_t rva) {
    uint32_t v = 0;
    if (cp_readable(image + rva, 4)) memcpy(&v, image + rva, 4);
    return v;
}

static bool tls_realm_is_client(void) {
    void **tls = (void **)__readgsqword(0x58);
    if (!tls || !tls[0]) return false;
    return ((const uint8_t *)tls[0])[OFF_TLS_REALM_SERVER] == 0;
}

/* ------------------------------------------------------------------ client-thread game helpers ---- */

typedef struct CpSelfScope {
    _Alignas(16) uint8_t raw[CP_SELF_SCOPE_SIZE];
    bool called;
} CpSelfScope;

typedef struct CpUserScope {
    _Alignas(16) uint8_t raw[CP_USER_SCOPE_SIZE];
    bool called;
} CpUserScope;

static uint8_t *get_client_app(void) {
    uint8_t *app = (uint8_t *)read_ptr(image + CP_RVA_ClientApp_sInstance);
    return (app && cp_readable(app, 0x40)) ? app : NULL;
}

static uint8_t *get_loading_manager(void) {
    uint8_t *app = get_client_app();
    if (!app) return NULL;
    uint8_t *mgr = (uint8_t *)read_ptr(app + OFF_CLIENTAPP_LOADING_MGR);
    return (mgr && cp_readable(mgr, 0x40)) ? mgr : NULL;
}

static uint8_t *get_ui_phase_manager(void) {
    uint8_t *app = get_client_app();
    if (!app) return NULL;
    uint8_t *mgr = (uint8_t *)read_ptr(app + OFF_CLIENTAPP_UIPHASE_MGR);
    return (mgr && cp_readable(mgr, OFF_UIPHASE_SCREEN_FLAGS + CP_UISCREEN_COUNT)) ? mgr : NULL;
}

static bool has_open_ingame_menu(void) {
    const uint8_t *mgr = get_ui_phase_manager();
    if (!mgr || mgr[OFF_UIPHASE_CURRENT_PHASE] != CP_UIPHASE_INGAME) return false;
    const uint8_t *flags = mgr + OFF_UIPHASE_SCREEN_FLAGS;
    return flags[CP_UISCREEN_MAINMENU] != 0 || flags[CP_UISCREEN_INGAMEMENU] != 0;
}

static bool close_ingame_menus_if_open(const char *reason) {
    uint8_t *mgr = get_ui_phase_manager();
    if (!mgr || !game_uiphase_request_menu) return false;
    uint8_t phase = mgr[OFF_UIPHASE_CURRENT_PHASE];
    uint8_t cur_screen = mgr[OFF_UIPHASE_CURRENT_SCREEN];
    if (phase != CP_UIPHASE_INGAME) return false;

    uint32_t mask = 0;
    bool closed_any = false;
    const uint8_t *flags = mgr + OFF_UIPHASE_SCREEN_FLAGS;
    for (uint8_t sid = 0; sid < CP_UISCREEN_COUNT; ++sid) {
        if (flags[sid] != 0) {
            mask |= (1u << sid);
            if (cp_is_closable_ingame_screen(sid)) {
                game_uiphase_request_menu(mgr, sid, 0);
                closed_any = true;
            }
        }
    }
    if (closed_any) {
        InterlockedIncrement(&diagnostics.menus_closed);
        log_message("UiPhaseManager: closed in-game menu (%s; phase=%u curScreen=0x%02X activeMask=0x%05X).",
                    reason ? reason : "unknown", (unsigned)phase, (unsigned)cur_screen, mask);
    } else {
        log_message("UiPhaseManager: no closable menu open (%s; phase=%u curScreen=0x%02X activeMask=0x%05X).",
                    reason ? reason : "unknown", (unsigned)phase, (unsigned)cur_screen, mask);
    }
    return closed_any;
}

static uint8_t *lease_self_player(CpSelfScope *scope) {
    memset(scope, 0, sizeof(*scope));
    uint8_t *app = get_client_app();
    if (!app) return NULL;
    uint8_t *actor_mgr = (uint8_t *)read_ptr(app + OFF_CLIENTAPP_ACTOR_MGR);
    if (!actor_mgr || !cp_readable(actor_mgr, 0x60)) return NULL;
    game_get_self_player(actor_mgr, scope->raw);
    scope->called = true;
    uint8_t *actor = NULL;
    memcpy(&actor, scope->raw + OFF_SCOPE_ACTOR, sizeof(actor));
    return (scope->raw[OFF_SCOPE_VALID] && actor && cp_readable(actor, 0x80)) ? actor : NULL;
}

static void release_self_player(CpSelfScope *scope) {
    if (!scope->called) return;
    put_ptr(scope->raw, image + CP_RVA_ScopeAttacherBase_vtable);
    game_scope_release(scope->raw);
    scope->called = false;
}

static uint8_t *lease_user_actor(uint8_t *player_actor, CpUserScope *scope) {
    memset(scope, 0, sizeof(*scope));
    if (!player_actor) return NULL;
    game_get_user_actor(player_actor, scope->raw);
    scope->called = true;
    uint8_t *user = NULL;
    memcpy(&user, scope->raw + OFF_SCOPE_ACTOR, sizeof(user));
    return (scope->raw[OFF_SCOPE_VALID] && user && cp_readable(user, 0x20)) ? user : NULL;
}

static void release_user_actor(CpUserScope *scope) {
    if (!scope->called) return;
    if (scope->raw[OFF_SCOPE_VALID]) {
        void *lock_owner = NULL;
        memcpy(&lock_owner, scope->raw + OFF_USER_SCOPE_LOCK_OWNER, sizeof(lock_owner));
        if (lock_owner && cp_readable(lock_owner, sizeof(void *))) {
            void **vt = (void **)read_ptr(lock_owner);
            if (vt && cp_readable(vt + CP_VTABLE_LOCK_RELEASE, sizeof(void *))) {
                typedef void (*UnlockFn)(void *);
                UnlockFn unlock = (UnlockFn)vt[CP_VTABLE_LOCK_RELEASE];
                if (unlock) unlock(lock_owner);
            }
        }
    }
    put_ptr(scope->raw, image + CP_RVA_ScopeAttacherBase_vtable);
    game_scope_release(scope->raw);
    scope->called = false;
}

typedef struct CpFieldState {
    bool valid;
    uint16_t field_idx;
    uint32_t field_key;
    uint16_t level_idx;
    uint8_t is_instance;
    uint8_t rollback_on_exit;
} CpFieldState;

static CpFieldState read_player_field_state(const uint8_t *player_actor) {
    CpFieldState st = {0};
    if (!player_actor) return st;
    const uint8_t *comps = (const uint8_t *)read_ptr(player_actor + OFF_ACTOR_COMPONENTS);
    if (!comps) return st;
    const uint8_t *field_comp = (const uint8_t *)read_ptr(comps + OFF_COMP_FIELD_INFO);
    if (!field_comp || !cp_readable(field_comp + OFF_FIELD_COMP_INDEX, 2)) return st;
    uint16_t idx = 0;
    memcpy(&idx, field_comp + OFF_FIELD_COMP_INDEX, 2);

    void *mgr = (void *)read_ptr(image + CP_RVA_FieldInfoManager_sInstance);
    uint8_t *info = (mgr && cp_readable(mgr, 0x40)) ? game_field_info_find(mgr, idx) : NULL;
    if (!info) info = (uint8_t *)read_ptr(image + CP_RVA_FieldInfo_Empty);
    if (!info || !cp_readable(info, 0x80)) return st;

    st.valid = true;
    st.field_idx = idx;
    memcpy(&st.field_key, info + OFF_FIELD_INFO_KEY, 4);
    memcpy(&st.level_idx, info + OFF_FIELD_INFO_LEVEL_IDX, 2);
    st.is_instance = info[OFF_FIELD_INFO_IS_INSTANCE];
    st.rollback_on_exit = info[OFF_FIELD_INFO_ROLLBACK];
    return st;
}

static bool read_client_player_transform_by_key(uint32_t key, CpTransform *out) {
    if (!key || !tls_realm_is_client()) return false;

    /* 0x1A2C5B0 uses RealmContext.Client (0x73F1018) when TLS[0]+0x1FB == 0. Guard its pointer first. */
    const uint8_t *client_ctx = (const uint8_t *)read_ptr(image + CP_RVA_RealmContext_Client);
    if (!client_ctx || !read_ptr(client_ctx + 0x10)) return false;

    CpRefRequest req = {key, {1.0f, 1.0f, 1.0f}, {0.0f, 0.0f, 0.0f, 1.0f}, {0.0f, 0.0f, 0.0f}, 1, {0}};
    _Alignas(16) uint8_t snap[0x80];
    _Alignas(16) uint8_t world[0x40];
    memset(snap, 0, sizeof(snap));
    memset(world, 0, sizeof(world));
    uint32_t err = 0xFFFFFFFFu;
    game_xform_from_packet(&err, &req, snap);
    if (err != 0) return false;
    game_transform_get(snap, world);
    CpTransform tmp;
    memcpy(&tmp, world, sizeof(CpTransform));
    if (!cp_transform_valid(&tmp)) return false;
    *out = tmp;
    return true;
}

static bool read_instance_snapshot_present(const void **out_ptr) {
    if (out_ptr) *out_ptr = NULL;
    const uint8_t *ws = (const uint8_t *)read_ptr(image + CP_RVA_WorldSystem_sInstance);
    if (!ws) return false;
    const uint8_t *snap_mgr = (const uint8_t *)read_ptr(ws + OFF_WORLDSYS_SNAPSHOT_MGR);
    if (!snap_mgr) return false;
    const void *ptr = read_ptr(snap_mgr + OFF_SNAPSHOT_MGR_PTR);
    if (out_ptr) *out_ptr = ptr;
    return ptr != NULL;
}

static bool loading_is_complete(void) {
    const uint8_t *prop = image + CP_RVA_LoadingManager_CompletionProperty + OFF_COMPLETION_VALUE;
    return cp_readable(prop, 1) && (*prop != 0);
}

static void *get_client_session(uint8_t *user_actor) {
    if (!user_actor) return NULL;
    void **vt = (void **)read_ptr(user_actor);
    if (!vt || !cp_readable(vt + CP_VTABLE_USER_GET_SESSION, sizeof(void *))) return NULL;
    typedef void *(*GetSessionWrapperFn)(void *);
    GetSessionWrapperFn fn = (GetSessionWrapperFn)vt[CP_VTABLE_USER_GET_SESSION];
    if (!fn) return NULL;
    uint8_t *wrapper = (uint8_t *)fn(user_actor);
    if (!wrapper) return NULL;
    return (void *)read_ptr(wrapper + OFF_SESSION_WRAPPER_SESSION);
}

static void execute_field_switch(uint32_t target_field_key, const CpTransform *target_xform, const char *label) {
    ULONGLONG now = GetTickCount64();
    if (now - last_transition_tick < 2000) {
        log_message("%s: ignored (cooldown active; wait 2s between transitions).", label);
        return;
    }
    if (!loading_is_complete()) {
        log_message("%s: refused (loading is not complete).", label);
        return;
    }
    if (!cp_transform_valid(target_xform)) {
        log_message("%s: refused (invalid target transform).", label);
        return;
    }
    const uint8_t *framework = (const uint8_t *)read_ptr(image + CP_RVA_ClientRequest_Framework);
    if (!framework || !cp_readable(framework + OFF_FRAMEWORK_CONNECTED, 1) || !framework[OFF_FRAMEWORK_CONNECTED]) {
        log_message("%s: refused (ClientRequest::Framework not connected).", label);
        return;
    }
    uint8_t *loading_mgr = get_loading_manager();
    if (!loading_mgr) {
        log_message("%s: refused (LoadingManager unavailable).", label);
        return;
    }

    /* Step 1: read current field state & player key, release self_scope BEFORE calling 0x1A2C5B0
     * so we never hold nested leases on the same ClientPlayerActor. */
    CpSelfScope self_scope;
    uint8_t *player = lease_self_player(&self_scope);
    if (!player) {
        release_self_player(&self_scope);
        log_message("%s: refused (no live ClientPlayerActor).", label);
        return;
    }
    CpFieldState cur_field = read_player_field_state(player);
    uint32_t pkey = 0;
    if (cp_readable(player + OFF_ACTOR_KEY, 4)) memcpy(&pkey, player + OFF_ACTOR_KEY, 4);
    if (pkey) InterlockedExchange(&last_player_key, (LONG)pkey);
    release_self_player(&self_scope);

    CpTransform cur_xform;
    bool have_cur_xform = read_client_player_transform_by_key(pkey, &cur_xform);

    /* Snapshot MainField (1) position before leaving so Ctrl+Alt+4 can always return safely. */
    if (cur_field.valid && cur_field.field_key == CP_FIELD_MAIN && target_field_key != CP_FIELD_MAIN && have_cur_xform) {
        saved_return_xform = cur_xform;
        saved_return_valid = true;
        log_message("%s: saved MainField return point (%.2f, %.2f, %.2f).",
                    label, (double)cur_xform.pos[0], (double)cur_xform.pos[1], (double)cur_xform.pos[2]);
    }

    /* Step 2: re-acquire player + user session to issue QueueRequest + BuildReloadStageStart. */
    player = lease_self_player(&self_scope);
    if (!player) {
        release_self_player(&self_scope);
        log_message("%s: refused (ClientPlayerActor lost before send).", label);
        return;
    }
    CpUserScope user_scope;
    uint8_t *user = lease_user_actor(player, &user_scope);
    void *session = get_client_session(user);
    if (!session) {
        release_user_actor(&user_scope);
        release_self_player(&self_scope);
        log_message("%s: refused (ClientSession unavailable).", label);
        return;
    }

    /* Hold save block BEFORE transitioning into any non-MainField instance. */
    if (target_field_key != CP_FIELD_MAIN) {
        InterlockedExchange(&in_instance_field, 1);
    }

    /* Arm cross-field promotion ONLY when switching to a different fieldKey so our MoveField hook
     * rewrites TrocTrReloadStageStartReq's hardcoded same-field reload (+0x0C=0, +0x0D=1, reason=2)
     * into the native cross-field transfer (+0x0C=1, +0x0D=0, reason=0). */
    bool cross_field = (!cur_field.valid || cur_field.field_key != target_field_key);
    if (cross_field) {
        InterlockedExchange64(&armed_cross_field_expire, (LONG64)(now + 15000));
        InterlockedExchange(&armed_cross_field_target, (LONG)target_field_key);
    } else {
        InterlockedExchange(&armed_cross_field_target, 0);
    }

    _Alignas(16) uint8_t req[CP_LOADING_REQUEST_SIZE];
    memset(req, 0, sizeof(req));
    game_loadreq_ctor(req);
    cp_apply_reload_request_flags(req);

    uint32_t stage_key = 0;
    uint32_t anchor_key = 0;
    uint8_t dismount = 1;

    log_message("%s: curField=%u -> targetField=%u crossField=%u targetPos=(%.2f, %.2f, %.2f) quat=(%.3f,%.3f,%.3f,%.3f)",
                label, cur_field.valid ? cur_field.field_key : 0u, target_field_key, cross_field ? 1u : 0u,
                (double)target_xform->pos[0], (double)target_xform->pos[1], (double)target_xform->pos[2],
                (double)target_xform->quat[0], (double)target_xform->quat[1],
                (double)target_xform->quat[2], (double)target_xform->quat[3]);

    last_transition_tick = now;
    InterlockedExchange64(&last_transition_tick_atomic, (LONG64)now);
    orig_queue(loading_mgr, req);
    game_build_reload(session, 0, &stage_key, &target_field_key, &anchor_key, target_xform, &dismount);
    game_loadreq_dtor(req);

    release_user_actor(&user_scope);
    release_self_player(&self_scope);
}

static void execute_enter_at_here(uint32_t target_field_key, const char *label) {
    if (!loading_is_complete()) {
        log_message("%s: refused (loading is not complete).", label);
        return;
    }
    CpTransform target;
    if (config.use_outdoor_override) {
        cp_init_transform(&target, config.outdoor_override_pos, NULL);
    } else {
        CpSelfScope self_scope;
        uint8_t *player = lease_self_player(&self_scope);
        uint32_t pkey = 0;
        if (player && cp_readable(player + OFF_ACTOR_KEY, 4)) memcpy(&pkey, player + OFF_ACTOR_KEY, 4);
        release_self_player(&self_scope);
        CpTransform cur;
        bool ok = read_client_player_transform_by_key(pkey, &cur);
        if (!ok) {
            log_message("%s: refused (could not read current player transform).", label);
            return;
        }
        float pos[3] = {cur.pos[0], cur.pos[1] + config.y_offset, cur.pos[2]};
        cp_init_transform(&target, pos, cur.quat);
    }
    execute_field_switch(target_field_key, &target, label);
}

static void execute_return_reload(void) {
    if (!saved_return_valid) {
        log_message("Return (ReloadStageStart): no saved MainField return point; using current position into Field 1.");
        execute_enter_at_here(CP_FIELD_MAIN, "Return (ReloadStageStart -> MainField @ here)");
        return;
    }
    CpTransform target = saved_return_xform;
    target.pos[1] += config.y_offset;
    execute_field_switch(CP_FIELD_MAIN, &target, "Return (ReloadStageStart -> saved MainField)");
}

static void execute_return_native(void) {
    ULONGLONG now = GetTickCount64();
    if (now - last_transition_tick < 2000) {
        log_message("Return (Native 0x7562A0): ignored (cooldown active).");
        return;
    }
    if (!loading_is_complete()) {
        log_message("Return (Native 0x7562A0): refused (loading not complete).");
        return;
    }
    const void *snap_ptr = NULL;
    bool has_snap = read_instance_snapshot_present(&snap_ptr);
    log_message("Return (Native 0x7562A0): InstanceReturnSnapshot ptr=%p (%s).",
                snap_ptr, has_snap ? "PRESENT" : "NULL");
    if (!has_snap) {
        log_message("Return (Native 0x7562A0): skipped because engine snapshot is NULL. Use Ctrl+Alt+%c instead.",
                    (char)config.key_return_reload);
        return;
    }

    CpSelfScope self_scope;
    uint8_t *player = lease_self_player(&self_scope);
    if (!player) {
        release_self_player(&self_scope);
        log_message("Return (Native 0x7562A0): refused (no live ClientPlayerActor).");
        return;
    }
    const uint8_t *comps = (const uint8_t *)read_ptr(player + OFF_ACTOR_COMPONENTS);
    void *comp20 = comps ? (void *)read_ptr(comps + OFF_COMP_STATUS_OR_INST) : NULL;
    if (!comp20) {
        release_self_player(&self_scope);
        log_message("Return (Native 0x7562A0): refused (player->components[0x20] is NULL).");
        return;
    }

    CpFieldState st = read_player_field_state(player);
    log_message("Return (Native 0x7562A0): invoking ReturnFromInstanceField(comp=%p) from field=%u rollback=%u.",
                comp20, st.valid ? st.field_key : 0u, st.valid ? st.rollback_on_exit : 0u);
    last_transition_tick = now;
    game_return_from_instance(comp20);
    release_self_player(&self_scope);
}

static void execute_status(void) {
    CpSelfScope self_scope;
    uint8_t *player = lease_self_player(&self_scope);
    CpFieldState st = read_player_field_state(player);
    uint32_t pkey = 0;
    if (player && cp_readable(player + OFF_ACTOR_KEY, 4)) memcpy(&pkey, player + OFF_ACTOR_KEY, 4);
    release_self_player(&self_scope);

    CpTransform xform;
    bool have_pos = read_client_player_transform_by_key(pkey, &xform);

    const void *snap_ptr = NULL;
    bool has_snap = read_instance_snapshot_present(&snap_ptr);

    CpOverlayDiag od;
    cp_overlay_get_diag(&od);
    log_message("Status: field=%u (idx=%u levelIdx=%u isInst=%u rollback=%u) playerKey=0x%08X pos=%s(%.2f, %.2f, %.2f) "
                "savedReturn=%s(%.2f, %.2f, %.2f) engineSnapshot=%s(%p) loadingComplete=%u inInstance=%ld "
                "saveChecks=%ld saveBlocked=%ld moveField=%ld promoted=%ld xfer=%ld appear=%ld appearBlocked=%ld nullGuard=%ld "
                "openuiAcks=%ld astrolabe=%ld menusClosed=%ld pauseFrames=%ld dx12(hooks=%d imgui=%d tex=%d %ux%u open=%d present=%lld rendered=%lld)",
                st.valid ? st.field_key : 0u, st.valid ? st.field_idx : 0u,
                st.valid ? st.level_idx : 0u, st.valid ? st.is_instance : 0u, st.valid ? st.rollback_on_exit : 0u,
                pkey,
                have_pos ? "" : "n/a ", have_pos ? (double)xform.pos[0] : 0.0,
                have_pos ? (double)xform.pos[1] : 0.0, have_pos ? (double)xform.pos[2] : 0.0,
                saved_return_valid ? "" : "none ",
                saved_return_valid ? (double)saved_return_xform.pos[0] : 0.0,
                saved_return_valid ? (double)saved_return_xform.pos[1] : 0.0,
                saved_return_valid ? (double)saved_return_xform.pos[2] : 0.0,
                has_snap ? "PRESENT" : "NULL", snap_ptr,
                loading_is_complete() ? 1u : 0u,
                InterlockedCompareExchange(&in_instance_field, 0, 0),
                diagnostics.save_checks, diagnostics.save_blocked,
                diagnostics.move_field_calls, diagnostics.cross_field_promoted, diagnostics.cross_field_calls,
                diagnostics.appear_calls, diagnostics.appear_blocked, diagnostics.null_owner_guarded,
                diagnostics.openui_acks, diagnostics.astrolabe_triggers,
                diagnostics.menus_closed, diagnostics.pause_frames,
                od.hooks_installed, od.imgui_ready, od.tex_loaded, od.tex_width, od.tex_height, od.atlas_open,
                (long long)od.present_frames, (long long)od.rendered_frames);
}

static CpOverlaySnapshot overlay_last_snapshot;      /* client frame thread only */
static bool overlay_last_snapshot_valid;

/* Run HUD: refresh the combat counters ten times a second between the once-per-second field polls. */
static void refresh_overlay_combat_snapshot(void) {
    if (!overlay_last_snapshot_valid || !overlay_last_snapshot.combat_enabled) return;
    if (overlay_last_snapshot.field_key != CP_FIELD_ROGUELIKE && overlay_last_snapshot.field_key != CP_FIELD_BOSSRUSH)
        return;
    combat_fill_snapshot(&overlay_last_snapshot);
    cp_overlay_update_snapshot(&overlay_last_snapshot);
}

static void push_overlay_snapshot(uint32_t field_key, uint32_t player_key) {
    CpOverlaySnapshot snap;
    memset(&snap, 0, sizeof(snap));
    snap.field_key = field_key;
    snap.in_instance = (uint32_t)(InterlockedCompareExchange(&in_instance_field, 0, 0) != 0 ? 1u : 0u);
    snap.save_block_enabled = (uint32_t)(InterlockedCompareExchange(&save_block_enabled, 0, 0) != 0 ? 1u : 0u);
    snap.pause_while_open = (uint32_t)(InterlockedCompareExchange(&pause_while_open_enabled, 0, 0) != 0 ? 1u : 0u);
    snap.has_saved_return = saved_return_valid ? 1u : 0u;
    if (player_key) {
        CpTransform xform;
        if (read_client_player_transform_by_key(player_key, &xform)) {
            memcpy(snap.player_pos, xform.pos, sizeof(snap.player_pos));
        }
    }
    if (saved_return_valid) {
        memcpy(snap.saved_return_pos, saved_return_xform.pos, sizeof(snap.saved_return_pos));
    }
    memcpy(snap.abyss_preset_pos, config.abyss_preset_pos, sizeof(snap.abyss_preset_pos));
    snap.appear_blocked = (int32_t)InterlockedCompareExchange(&diagnostics.appear_blocked, 0, 0);
    snap.null_owner_guarded = (int32_t)InterlockedCompareExchange(&diagnostics.null_owner_guarded, 0, 0);
    snap.openui_acks = (int32_t)InterlockedCompareExchange(&diagnostics.openui_acks, 0, 0);
    snap.astrolabe_triggers = (int32_t)InterlockedCompareExchange(&diagnostics.astrolabe_triggers, 0, 0);
    snap.astrolabe_use_info_key = config.astrolabe_use_info_key;
    combat_fill_snapshot(&snap);
    overlay_last_snapshot = snap;
    overlay_last_snapshot_valid = true;
    cp_overlay_update_snapshot(&snap);
}

static void execute_overlay_launch(const CpOverlayLaunchRequest *lreq) {
    if (!lreq) return;
    if (lreq->action == CP_UI_ACTION_RETURN_MAIN) {
        if (!combat_defer_return(CP_RETURN_RELOAD, "Atlas return")) execute_return_reload();
    } else if (lreq->action == CP_UI_ACTION_ENTER_FIELD_HERE) {
        execute_enter_at_here(lreq->target_field_key, lreq->label[0] ? lreq->label : "Atlas Launch @ here");
        if (lreq->auto_start) combat_arm_autostart(lreq->target_field_key, lreq->run_profile);
    } else if (lreq->action == CP_UI_ACTION_ENTER_FIELD_POS) {
        CpTransform target;
        cp_init_transform(&target, lreq->pos, NULL);
        execute_field_switch(lreq->target_field_key, &target, lreq->label[0] ? lreq->label : "Atlas Launch @ preset");
        if (lreq->auto_start) combat_arm_autostart(lreq->target_field_key, lreq->run_profile);
    } else if (lreq->action == CP_UI_ACTION_COMBAT_START) {
        combat_ui_start(lreq->run_profile, lreq->label[0] ? lreq->label : "Atlas Chronicle run");
    } else if (lreq->action == CP_UI_ACTION_COMBAT_ABORT) {
        combat_ui_abort("Atlas abort");
    } else if (lreq->action == CP_UI_ACTION_TEST_SPAWN) {
        combat_ui_test_spawn_index(lreq->test_index, "Atlas test spawn");
    }
}

static void run_client_pump(void) {
    static ULONGLONG next_field_poll;
    static ULONGLONG next_hud_refresh;
    ULONGLONG now = GetTickCount64();

    cp_overlay_notify_game_frame_tick();

    /* PoC #2: Atlas auto-start and returns deferred until the spawned actors have left. */
    int ready_return = combat_client_tick(now);
    if (ready_return == CP_RETURN_RELOAD) execute_return_reload();
    else if (ready_return == CP_RETURN_NATIVE) execute_return_native();

    /* Close Inventory/MainMenu behind the Atlas once OpenUIAck opens our overlay (keeps world paused seamlessly). */
    if (InterlockedCompareExchange(&pending_close_menus, 0, 0) != 0) {
        bool atlas_open = cp_overlay_is_open();
        ULONGLONG req_tick = (ULONGLONG)InterlockedCompareExchange64(&pending_close_menus_tick, 0, 0);
        if (atlas_open || !config.overlay_enabled || (now >= req_tick && (now - req_tick) >= 500u)) {
            if (InterlockedExchange(&pending_close_menus, 0) != 0) {
                close_ingame_menus_if_open(atlas_open ? "Astrolabe open" : "Astrolabe open (fallback)");
            }
        }
    }

    /* Refresh in_instance_field once per second when world loading is complete (and not right after queueing a switch). */
    if (now >= next_field_poll && (now - last_transition_tick >= 1000) && loading_is_complete()) {
        next_field_poll = now + 1000;
        CpSelfScope self_scope;
        uint8_t *player = lease_self_player(&self_scope);
        CpFieldState st = read_player_field_state(player);
        uint32_t pkey = 0;
        if (player && cp_readable(player + OFF_ACTOR_KEY, 4)) memcpy(&pkey, player + OFF_ACTOR_KEY, 4);
        if (pkey) InterlockedExchange(&last_player_key, (LONG)pkey);
        release_self_player(&self_scope);
        if (st.valid) {
            LONG prev = InterlockedExchange(&diagnostics.last_field_key, (LONG)st.field_key);
            LONG want_block = (st.field_key != CP_FIELD_MAIN) ? 1 : 0;
            LONG old_block = InterlockedExchange(&in_instance_field, want_block);
            if (prev != (LONG)st.field_key || old_block != want_block) {
                log_message("Field observed: fieldKey=%u (idx=%u levelIdx=%u isInst=%u rollback=%u) -> instanceSaveBlock=%ld.",
                            st.field_key, st.field_idx, st.level_idx, st.is_instance, st.rollback_on_exit, want_block);
            }
            combat_note_field(st.field_key, now);
            push_overlay_snapshot(st.field_key, pkey);
            next_hud_refresh = now + 100;
        }
    }
    if (now >= next_hud_refresh) {
        next_hud_refresh = now + 100;
        refresh_overlay_combat_snapshot();
    }

    /* Finish any deferred Atlas launch once UiPhaseManager has closed the open menu. */
    if (deferred_launch_valid) {
        if (deferred_launch_wait_frames > 0) --deferred_launch_wait_frames;
        if (!has_open_ingame_menu() || deferred_launch_wait_frames == 0) {
            CpOverlayLaunchRequest ready = deferred_launch;
            deferred_launch_valid = false;
            deferred_launch_wait_frames = 0;
            execute_overlay_launch(&ready);
        }
        return;
    }

    /* Consume any Atlas UI launch request queued from the DX12 Present thread. */
    CpOverlayLaunchRequest lreq;
    if (cp_overlay_consume_launch(&lreq)) {
        InterlockedIncrement(&diagnostics.pump_runs);
        if (close_ingame_menus_if_open("before rift launch")) {
            deferred_launch = lreq;
            deferred_launch_valid = true;
            deferred_launch_wait_frames = 6;
            log_message("Overlay UI: deferring '%s' briefly while in-game menu closes.", lreq.label);
        } else {
            execute_overlay_launch(&lreq);
        }
        return;
    }

    LONG cmd = InterlockedExchange(&pending_command, CMD_NONE);
    if (cmd == CMD_NONE) return;
    InterlockedIncrement(&diagnostics.pump_runs);
    switch (cmd) {
    case CMD_ENTER_300_HERE:
        execute_enter_at_here(CP_FIELD_BOSSRUSH, "Enter BossRushField(300) @ here");
        break;
    case CMD_ENTER_200_HERE:
        execute_enter_at_here(CP_FIELD_ROGUELIKE, "Enter RoguelikeField(200) @ here");
        break;
    case CMD_ENTER_300_ABYSS: {
        CpTransform target;
        cp_init_transform(&target, config.abyss_preset_pos, NULL);
        execute_field_switch(CP_FIELD_BOSSRUSH, &target, "Enter BossRushField(300) @ Abyss preset");
        break;
    }
    case CMD_RETURN_RELOAD:
        if (!combat_defer_return(CP_RETURN_RELOAD, "hotkey return (reload)")) execute_return_reload();
        break;
    case CMD_RETURN_NATIVE:
        if (!combat_defer_return(CP_RETURN_NATIVE, "hotkey return (native)")) execute_return_native();
        break;
    case CMD_STATUS:
        execute_status();
        combat_log_client_status();
        combat_ui_status();
        break;
    }
}

/* ------------------------------------------------------------------ hooks ------------------------ */

static void hook_frame_update(void *this_ptr) {
    orig_frame_update(this_ptr);
    InterlockedIncrement(&diagnostics.frame_calls);
    if (!tls_realm_is_client()) return;
    if (InterlockedCompareExchange(&frame_busy, 1, 0) != 0) return;
    run_client_pump();
    InterlockedExchange(&frame_busy, 0);
}

static void hook_queue(void *manager, const uint8_t *request) {
    uint32_t ret = rva_of(__builtin_return_address(0));
    InterlockedIncrement(&diagnostics.queue_calls);
    uint8_t stage = (request && cp_readable(request + OFF_LOAD_STAGE, 2)) ? request[OFF_LOAD_STAGE] : 0xFF;
    uint8_t sub   = (request && cp_readable(request + OFF_LOAD_STAGE, 2)) ? request[OFF_LOAD_STAGE + 1] : 0xFF;
    bool save_load = (ret == CP_RET_LOADSLOT_QUEUE) && InterlockedCompareExchange(&soft_loadslot_ok, 0, 0);
    combat_note_loading_request(save_load || stage == 6, save_load ? "save load" : "title");
    if (save_load || stage == 6) {
        saved_return_valid = false;
        deferred_launch_valid = false;
        deferred_launch_wait_frames = 0;
        InterlockedExchange(&pending_close_menus, 0);
        InterlockedExchange(&in_instance_field, 0);
        InterlockedExchange(&armed_cross_field_target, 0);
        cp_overlay_set_open(false, save_load ? "save load" : "title");
    }
    log_message("LoadingManager::QueueRequest: stage=%u sub=%u caller=0x%X%s.",
                stage, sub, ret, save_load ? " (save load -> state reset)" : (stage == 6 ? " (title -> state reset)" : ""));
    orig_queue(manager, request);
}

static uint32_t *hook_check_save(void *unused, uint32_t *result, void *actor, void *options) {
    uint32_t ret = rva_of(__builtin_return_address(0));
    uint32_t *r = orig_check_save(unused, result, actor, options);
    InterlockedIncrement(&diagnostics.save_checks);
    if (!result) return r;

    uint32_t before = *result;
    bool enabled = InterlockedCompareExchange(&save_block_enabled, 0, 0) != 0;
    bool combat = combat_blocks_save();
    bool active  = InterlockedCompareExchange(&in_instance_field, 0, 0) != 0 || combat;
    uint32_t manual = read_u32_global(CP_RVA_ErrNo_UnsaveableFieldInfo);
    uint32_t automatic = read_u32_global(CP_RVA_ErrNo_PlayerMoveLoadingStateNoAlert);
    uint32_t ret_choice = InterlockedCompareExchange(&soft_auto_ok, 0, 0) ? ret : 0;
    uint32_t after = cp_save_block_code(before, enabled, active, ret_choice, manual, automatic);
    const char *path = (ret == CP_RET_AUTO_CHECK) ? "auto" : (ret == CP_RET_MANUAL_CHECK) ? "manual" : "other";

    if (after != before) {
        *result = after;
        InterlockedIncrement(&diagnostics.save_blocked);
        log_message("Save refused (%s, caller=0x%X): %s; code=0x%08X.", path, ret,
                    combat ? "combat actors alive or run active" : "active instance field", after);
    } else if (InterlockedIncrement(&save_pass_logs) <= 40) {
        log_message("Save check (%s, caller=0x%X): gameResult=0x%08X inInstance=%d enabled=%d.",
                    path, ret, before, active ? 1 : 0, enabled ? 1 : 0);
    }
    return r;
}

static void hook_move_field(void *self, void *user_actor, uint8_t *desc,
                            const void *target_xform, uint8_t *reason,
                            uint8_t flag6, uint8_t flag7) {
    uint32_t ret = rva_of(__builtin_return_address(0));
    InterlockedIncrement(&diagnostics.move_field_calls);

    uint32_t desc_field = 0;
    uint8_t f0c = 0, f0d = 0, f0e = 0, f0f = 0;
    uint8_t r_val = (reason && cp_readable(reason, 1)) ? *reason : 0xFFu;
    bool desc_ok = desc && cp_readable(desc, 0x10);
    if (desc_ok) {
        memcpy(&desc_field, desc + OFF_MOVEDESC_FIELD_KEY, 4);
        f0c = desc[OFF_MOVEDESC_IS_CROSS_FIELD];
        f0d = desc[OFF_MOVEDESC_IS_SAME_RELOAD];
        f0e = desc[OFF_MOVEDESC_RELOAD_FLAG2];
        f0f = desc[0x0F];
    }

    uint8_t reason_override = 0;
    bool promoted = false;
    if (desc_ok) {
        LONG armed = InterlockedCompareExchange(&armed_cross_field_target, 0, 0);
        ULONGLONG expire = (ULONGLONG)InterlockedCompareExchange64(&armed_cross_field_expire, 0, 0);
        if (cp_should_promote_cross_field(ret, desc_field, (uint32_t)armed, GetTickCount64(), expire)) {
            if (InterlockedCompareExchange(&armed_cross_field_target, 0, armed) == armed) {
                cp_promote_move_desc_cross_field(desc);
                reason = &reason_override;
                promoted = true;
                InterlockedIncrement(&diagnostics.cross_field_promoted);
            }
        }
    }

    if (promoted || InterlockedIncrement(&move_field_logs) <= 40) {
        log_message("MoveField (0x3019440): caller=0x%X targetField=%u flags=(%u,%u,%u,%u) reason=%u -> %s.",
                    ret, desc_field, f0c, f0d, f0e, f0f, r_val,
                    promoted ? "PROMOTED crossField=(1,0,0) reason=0" : "passthrough");
    }
    orig_move_field(self, user_actor, desc, target_xform, reason, flag6, flag7);
}

static uint32_t *hook_cross_field_transfer(void *self, uint32_t *out_err, const uint8_t *desc) {
    InterlockedIncrement(&diagnostics.cross_field_calls);
    InterlockedExchange64(&last_transition_tick_atomic, (LONG64)GetTickCount64());
    uint32_t target_field = 0;
    if (desc && cp_readable(desc + OFF_MOVEDESC_FIELD_KEY, 4)) {
        memcpy(&target_field, desc + OFF_MOVEDESC_FIELD_KEY, 4);
    }
    uint32_t *res = orig_cross_field_transfer(self, out_err, desc);
    uint32_t err = (out_err && cp_readable(out_err, 4)) ? *out_err : 0xFFFFFFFFu;
    log_message("CrossFieldTransfer (0x301FB70 -> 0x3012FF0): targetField=%u errNo=0x%08X (%s).",
                target_field, err, (err == 0) ? "OK" : "ERROR");
    return res;
}

/* ------------------------------------------------------------------ server appear guard & profiler ---- */

static uint32_t cp_stream_size(const uint8_t stream[CP_STREAM_SIZE]) {
    const uint8_t *buf = (const uint8_t *)read_ptr(stream + OFF_STREAM_BUFFER_PTR);
    if (!buf || !cp_readable(buf + OFF_STREAMBUF_SIZE, 4)) return 0;
    uint32_t sz = 0;
    memcpy(&sz, buf + OFF_STREAMBUF_SIZE, 4);
    return sz;
}

static void cp_stream_destroy(uint8_t stream[CP_STREAM_SIZE]) {
    void **vt = (void **)read_ptr(stream);
    if (vt && cp_readable(vt + CP_VTABLE_STREAM_DTOR, sizeof(void *))) {
        StreamDtorFn dtor = (StreamDtorFn)vt[CP_VTABLE_STREAM_DTOR];
        if (dtor) dtor(stream, 0); /* delete_flag=0: frees inner buffer only, never stack stream */
    }
}

static uint8_t *lease_realm_actor(uint32_t actor_key, CpSelfScope *scope) {
    memset(scope, 0, sizeof(*scope));
    uint32_t reg_rva = tls_realm_is_client() ? CP_RVA_ActorRegistry_Client : CP_RVA_ActorRegistry_Server;
    const uint8_t *reg = (const uint8_t *)read_ptr(image + reg_rva);
    if (!reg) return NULL;
    uint8_t *actor_mgr = (uint8_t *)read_ptr(reg + OFF_ACTOR_REGISTRY_MGR);
    if (!actor_mgr) return NULL;
    void **vt = (void **)read_ptr(actor_mgr);
    if (!vt || !cp_readable(vt + CP_VTABLE_ACTORMGR_FIND, sizeof(void *))) return NULL;
    ActorMgrFindFn find_fn = (ActorMgrFindFn)vt[CP_VTABLE_ACTORMGR_FIND];
    if (!find_fn) return NULL;
    find_fn(actor_mgr, scope->raw, actor_key);
    scope->called = true;
    uint8_t *actor = NULL;
    memcpy(&actor, scope->raw + OFF_SCOPE_ACTOR, sizeof(actor));
    return (scope->raw[OFF_SCOPE_VALID] && actor && cp_readable(actor, 0xC0)) ? actor : NULL;
}

static uint8_t *get_actor_owner(uint8_t *actor) {
    if (!actor || !cp_readable(actor, sizeof(void *))) return NULL;
    void **vt = (void **)read_ptr(actor);
    if (!vt || !cp_readable(vt + CP_VTABLE_ACTOR_GET_OWNER, sizeof(void *))) return NULL;
    ActorGetOwnerFn fn = (ActorGetOwnerFn)vt[CP_VTABLE_ACTOR_GET_OWNER];
    if (!fn) return NULL;
    uint8_t *owner = fn(actor);
    return (owner && cp_readable(owner, 0xC0)) ? owner : NULL;
}

static bool owner_is_hidden(const uint8_t *owner) {
    if (!owner) return false;
    const uint8_t *comps = (const uint8_t *)read_ptr(owner + OFF_ACTOR_COMPONENTS);
    if (!comps) return false;
    const uint8_t *hidden_comp = (const uint8_t *)read_ptr(comps + OFF_OWNER_COMP_HIDDEN);
    if (!hidden_comp || !cp_readable(hidden_comp + OFF_OWNER_HIDDEN_FLAG, 1)) return false;
    return hidden_comp[OFF_OWNER_HIDDEN_FLAG] != 0;
}

static bool measure_actor_serialize_bytes(uint8_t *obj, uint32_t *out_bytes,
                                          uint32_t *out_vt_rva, uint32_t *out_fn_rva) {
    if (out_bytes) *out_bytes = 0;
    if (out_vt_rva) *out_vt_rva = 0;
    if (out_fn_rva) *out_fn_rva = 0;
    if (!obj || !cp_readable(obj, sizeof(void *))) return false;
    void **vt = (void **)read_ptr(obj);
    if (!vt || !cp_readable(vt + CP_VTABLE_ACTOR_SERIALIZE, sizeof(void *))) return false;
    ActorSerializeFn ser_fn = (ActorSerializeFn)vt[CP_VTABLE_ACTOR_SERIALIZE];
    if (!ser_fn) return false;
    if (out_vt_rva) *out_vt_rva = rva_of(vt);
    if (out_fn_rva) *out_fn_rva = rva_of((const void *)ser_fn);

    _Alignas(16) uint8_t stream[CP_STREAM_SIZE];
    memset(stream, 0, sizeof(stream));
    game_stream_ctor(stream, 0x400u);
    ser_fn(obj, stream);
    uint32_t sz = cp_stream_size(stream);
    cp_stream_destroy(stream);
    if (out_bytes) *out_bytes = sz;
    return true;
}

static void log_skill_comp_breakdown(const uint8_t *comp, uint32_t actual_bytes) {
    if (!comp || !cp_readable(comp, OFF_SKILL_LIST5_COUNT + 4u)) return;

    uint32_t c1 = 0, map2_b = 0, map2_sub = 0, map2_max_sub = 0, map2_max_key = 0;
    uint32_t c3 = 0, c4 = 0, c5 = 0;

    const uint8_t *p1 = (const uint8_t *)read_ptr(comp + OFF_SKILL_LIST1_PTR);
    if (p1 && cp_readable(p1 + OFF_SKILL_LIST1_COUNT, 4)) {
        memcpy(&c1, p1 + OFF_SKILL_LIST1_COUNT, 4);
    }

    const uint8_t *p2 = (const uint8_t *)read_ptr(comp + OFF_SKILL_MAP2_PTR);
    if (p2 && cp_readable(p2, OFF_SKILL_MAP2_ENTRIES + sizeof(void *))) {
        memcpy(&map2_b, p2 + OFF_SKILL_MAP2_COUNT, 4);
        const uint8_t *const *entries = (const uint8_t *const *)read_ptr(p2 + OFF_SKILL_MAP2_ENTRIES);
        uint32_t scan = map2_b < 4096u ? map2_b : 4096u;
        if (entries && scan > 0 && cp_readable(entries, (size_t)scan * sizeof(void *))) {
            for (uint32_t j = 0; j < scan; ++j) {
                const uint8_t *e = entries[j];
                if (!e || !cp_readable(e, OFF_SKILL_MAP2_SUBCOUNT + 4u)) continue;
                uint32_t sub = 0, ekey = 0;
                memcpy(&ekey, e + 4, 4);
                memcpy(&sub, e + OFF_SKILL_MAP2_SUBCOUNT, 4);
                map2_sub += sub;
                if (sub > map2_max_sub) {
                    map2_max_sub = sub;
                    map2_max_key = ekey;
                }
            }
        }
    }

    memcpy(&c3, comp + OFF_SKILL_LIST3_COUNT, 4);
    memcpy(&c4, comp + OFF_SKILL_LIST4_COUNT, 4);
    memcpy(&c5, comp + OFF_SKILL_LIST5_COUNT, 4);

    uint32_t b1 = 4u + c1 * 63u;
    uint32_t b2 = 4u + map2_b * 8u + map2_sub * 29u;
    uint32_t b3 = 4u + c3 * 54u;
    uint32_t b4 = 4u + c4 * 54u;
    uint32_t b5 = 4u + c5 * 4u;
    uint32_t est = cp_skill_estimate_bytes(c1, map2_b, map2_sub, c3, c4, c5);

    log_message("    SkillCompDetail (gate=%ld): actual=%u est=%u | S1(+0x28):n=%u(%uB) "
                "S2(+0x30):b=%u,sub=%u,topKey=%u/sub=%u(%uB) S3(+0x60):n=%u(%uB) S4(+0x88):n=%u(%uB) S5(+0x220):n=%u(%uB)",
                InterlockedCompareExchange(&soft_skill_layout_ok, 0, 0),
                actual_bytes, est, c1, b1,
                map2_b, map2_sub, map2_max_key, map2_max_sub, b2,
                c3, b3, c4, b4, c5, b5);
}

static void profile_actor_components(const char *tag, uint32_t actor_key, uint8_t *obj,
                                     uint32_t total_bytes, uint32_t vt_rva, uint32_t ser_fn_rva) {
    if (!obj || !cp_readable(obj, 0xC0)) return;
    const uint8_t *comps_ptr = (const uint8_t *)read_ptr(obj + OFF_SERVER_ACTOR_COMP_ARRAY);
    uint32_t comp_count = 0, child_count = 0;
    memcpy(&comp_count, obj + OFF_SERVER_ACTOR_COMP_COUNT, 4);
    memcpy(&child_count, obj + OFF_SERVER_ACTOR_CHILD_COUNT, 4);
    uint32_t child_bytes = (child_count <= 0x100000u) ? (child_count * 4u) : 0xFFFFFFFFu;

    log_message("AppearProfile[%s]: key=0x%08X totalBytes=%u (limit=%u%s) vt=0x%X serFn=0x%X comps=%u childKeys=%u (childBytes=%u) compGate=%ld",
                tag, actor_key, total_bytes, CP_APPEAR_OVERSIZED_MIN - 1u,
                cp_appear_packet_oversized(total_bytes) ? " OVERSIZED!" : "",
                vt_rva, ser_fn_rva, comp_count, child_count, child_bytes,
                InterlockedCompareExchange(&soft_serialize_comps_ok, 0, 0));

    if (!comps_ptr || comp_count == 0 || comp_count > 256u || !cp_readable(comps_ptr, (size_t)comp_count * 0x10u)) {
        log_message("AppearProfile[%s]: skipped component scan (comps_ptr=%p count=%u).", tag, comps_ptr, comp_count);
        return;
    }

    _Alignas(16) uint8_t stream[CP_STREAM_SIZE];
    memset(stream, 0, sizeof(stream));
    game_stream_ctor(stream, 0x400u);

    uint32_t sum_comp_bytes = 0, nonzero_comps = 0, max_delta = 0, max_vt = 0, max_fn = 0;
    uint16_t max_id = 0;
    for (uint32_t i = 0; i < comp_count; ++i) {
        const uint8_t *entry = comps_ptr + (size_t)i * 0x10u;
        void *comp = (void *)read_ptr(entry);
        uint16_t comp_id = 0;
        memcpy(&comp_id, entry + 8, 2);
        if (!comp || !cp_readable(comp, sizeof(void *))) continue;
        void **cvt = (void **)read_ptr(comp);
        if (!cvt || !cp_readable(cvt + CP_VTABLE_COMP_SERIALIZE, sizeof(void *))) continue;
        CompSerializeFn cfn = (CompSerializeFn)cvt[CP_VTABLE_COMP_SERIALIZE];
        if (!cfn) continue;

        uint32_t before = cp_stream_size(stream);
        cfn(comp, stream);
        uint32_t after = cp_stream_size(stream);
        uint32_t delta = (after >= before) ? (after - before) : 0u;
        sum_comp_bytes += delta;
        if (delta > 0) {
            ++nonzero_comps;
            uint32_t cvt_rva = rva_of(cvt);
            uint32_t cfn_rva = rva_of((const void *)cfn);
            if (delta > max_delta) {
                max_delta = delta;
                max_id = comp_id;
                max_vt = cvt_rva;
                max_fn = cfn_rva;
            }
            log_message("  comp[%u] id=%u vt=0x%X fn=0x%X bytes=%u%s",
                        i, (unsigned)comp_id, cvt_rva, cfn_rva, delta,
                        delta >= 1024u ? " <-- LARGE" : "");
            if (comp_id == 30u) {
                log_skill_comp_breakdown((const uint8_t *)comp, delta);
            }
        }
    }
    cp_stream_destroy(stream);

    uint32_t accounted = sum_comp_bytes + ((child_bytes != 0xFFFFFFFFu) ? child_bytes : 0u);
    uint32_t overhead = (total_bytes >= accounted) ? (total_bytes - accounted) : 0u;
    log_message("AppearProfile[%s] summary: key=0x%08X sumCompBytes=%u (nonZero=%u/%u) overhead=%u largest=(id=%u vt=0x%X fn=0x%X bytes=%u)",
                tag, actor_key, sum_comp_bytes, nonzero_comps, comp_count, overhead,
                (unsigned)max_id, max_vt, max_fn, max_delta);
}

static void hook_send_actor_appear(uint8_t flag, const CpSessionList *sessions, const CpActorKeyList *actor_keys) {
    InterlockedIncrement(&diagnostics.appear_calls);

    if (!sessions || !actor_keys ||
        !cp_readable(sessions, sizeof(*sessions)) ||
        !cp_readable(actor_keys, sizeof(*actor_keys)) ||
        sessions->count == 0 || actor_keys->count == 0 ||
        !actor_keys->data || !cp_readable(actor_keys->data, (size_t)actor_keys->count * sizeof(uint32_t))) {
        orig_send_actor_appear(flag, sessions, actor_keys);
        return;
    }

    LONG tid = (LONG)GetCurrentThreadId();
    if (InterlockedCompareExchange(&appear_inspect_tid, tid, 0) != 0) {
        orig_send_actor_appear(flag, sessions, actor_keys);
        return;
    }

    ULONGLONG now = GetTickCount64();
    ULONGLONG last_tx = (ULONGLONG)InterlockedCompareExchange64(&last_transition_tick_atomic, 0, 0);
    bool transition_window = (InterlockedCompareExchange(&in_instance_field, 0, 0) != 0) ||
                             (last_tx > 0 && now >= last_tx && (now - last_tx) < 60000u);

    /* One-shot MainField baseline profile of the player actor so we always have a before/after diff,
     * even if initial MainField(1) login does not route self through SendActorAppear (0x2F43AC0). */
    uint32_t known_player = (uint32_t)InterlockedCompareExchange(&last_player_key, 0, 0);
    if (!transition_window && known_player != 0 &&
        InterlockedCompareExchange(&diagnostics.last_field_key, 0, 0) == (LONG)CP_FIELD_MAIN &&
        InterlockedCompareExchange(&baseline_profile_done, 1, 0) == 0) {
        CpSelfScope base_scope;
        uint8_t *base_actor = lease_realm_actor(known_player, &base_scope);
        if (base_actor) {
            uint8_t *base_owner = get_actor_owner(base_actor);
            uint32_t ob = 0, ovt = 0, ofn = 0, ab = 0, avt = 0, afn = 0;
            if (base_owner) measure_actor_serialize_bytes(base_owner, &ob, &ovt, &ofn);
            measure_actor_serialize_bytes(base_actor, &ab, &avt, &afn);
            log_message("SendActorAppear MainField baseline: key=0x%08X ownerBytes=%u actorBytes=%u (limit=%u).",
                        known_player, ob, ab, CP_APPEAR_OVERSIZED_MIN - 1u);
            profile_actor_components("MAINFIELD_BASELINE", known_player, base_actor, ab, avt, afn);
        } else {
            InterlockedExchange(&baseline_profile_done, 0);
        }
        release_self_player(&base_scope);
    }

    uint32_t n = actor_keys->count;
    uint32_t safe_keys[128];
    uint32_t safe_count = 0;
    bool can_filter = (n <= CP_COUNT(safe_keys));
    bool any_blocked = false;

    for (uint32_t i = 0; i < n; ++i) {
        uint32_t key = actor_keys->data[i];
        bool blocked = false;
        if (cp_should_inspect_appear_actor(key, transition_window, n)) {
            CpSelfScope scope;
            uint8_t *actor = lease_realm_actor(key, &scope);
            if (actor) {
                uint8_t *owner = get_actor_owner(actor);
                if (!owner_is_hidden(owner)) {
                    uint32_t owner_bytes = 0, owner_vt = 0, owner_fn = 0;
                    uint32_t actor_bytes = 0, actor_vt = 0, actor_fn = 0;
                    if (owner) measure_actor_serialize_bytes(owner, &owner_bytes, &owner_vt, &owner_fn);
                    measure_actor_serialize_bytes(actor, &actor_bytes, &actor_vt, &actor_fn);

                    bool owner_over = cp_appear_packet_oversized(owner_bytes);
                    bool actor_over = cp_appear_packet_oversized(actor_bytes);
                    bool is_player = cp_actor_key_is_player(key);

                    if (owner_over || actor_over) {
                        blocked = true;
                        any_blocked = true;
                        InterlockedIncrement(&diagnostics.appear_blocked);
                        log_message("SendActorAppear BLOCKED (OOM guard): key=0x%08X flag=%u sessions=%u batch=%u "
                                    "ownerBytes=%u actorBytes=%u >= %u; skipping 0x2F4DDD0!",
                                    key, (unsigned)flag, sessions->count, n,
                                    owner_bytes, actor_bytes, CP_APPEAR_OVERSIZED_MIN);
                        if (owner_over && owner) {
                            profile_actor_components("OWNER_OVERSIZED", key, owner, owner_bytes, owner_vt, owner_fn);
                        }
                        if (actor_over) {
                            profile_actor_components("ACTOR_OVERSIZED", key, actor, actor_bytes, actor_vt, actor_fn);
                        }
                    } else if (is_player) {
                        log_message("SendActorAppear player OK: key=0x%08X flag=%u sessions=%u batch=%u "
                                    "ownerBytes=%u actorBytes=%u (limit=%u).",
                                    key, (unsigned)flag, sessions->count, n,
                                    owner_bytes, actor_bytes, CP_APPEAR_OVERSIZED_MIN - 1u);
                        if (InterlockedIncrement(&player_profile_logs) <= 12) {
                            profile_actor_components("PLAYER_OK", key, actor, actor_bytes, actor_vt, actor_fn);
                        }
                    }
                }
            }
            release_self_player(&scope);
        }
        if (!blocked && can_filter) {
            safe_keys[safe_count++] = key;
        }
    }

    InterlockedExchange(&appear_inspect_tid, 0);

    if (!any_blocked) {
        orig_send_actor_appear(flag, sessions, actor_keys);
    } else if (can_filter && safe_count > 0) {
        CpActorKeyList filtered = { safe_keys, safe_count, safe_count };
        log_message("SendActorAppear: forwarding %u/%u safe actors after OOM guard block.", safe_count, n);
        orig_send_actor_appear(flag, sessions, &filtered);
    }
}

static void *hook_lookup_scene_comp(void *owner) {
    /* 0x867720 passes NULL to 0x5764A0 when a scene controller is detached mid-field-unload
     * (e.g. CharacterCreator.asi head rebuild racing with CrossFieldTransfer); 0x86777A safely
     * handles a NULL return, whereas 0x5764BD crashes dereferencing [rcx+0x200]. */
    if (!owner) {
        LONG n = InterlockedIncrement(&diagnostics.null_owner_guarded);
        if (n <= 16) {
            log_message("NullOwnerGuard (0x5764A0): blocked NULL deref #%ld from caller=0x%X.",
                        n, rva_of(__builtin_return_address(0)));
        }
        return NULL;
    }
    return orig_lookup_scene_comp(owner);
}

static uint32_t *hook_openui_ack(void *self, uint32_t *err_out, void *packet) {
    LONG ack_n = InterlockedIncrement(&diagnostics.openui_acks);
    if (packet && err_out && cp_readable((const uint8_t *)packet + OFF_PACKET_TOTAL_LEN, 16)) {
        uint16_t total_len = 0;
        const uint8_t *raw = NULL;
        memcpy(&total_len, (const uint8_t *)packet + OFF_PACKET_TOTAL_LEN, 2);
        memcpy(&raw, (const uint8_t *)packet + OFF_PACKET_RAW_PTR, sizeof(raw));
        if (raw && cp_readable(raw, CP_OPENUI_ACK_HEADER_LEN + CP_OPENUI_ACK_PAYLOAD_LEN)) {
            uint32_t actor_key = 0, use_info_key = 0;
            if (cp_parse_openui_ack_bytes(total_len, raw, CP_OPENUI_ACK_HEADER_LEN + CP_OPENUI_ACK_PAYLOAD_LEN,
                                          &actor_key, &use_info_key)) {
                if (config.astrolabe_use_info_key != 0 && use_info_key == config.astrolabe_use_info_key) {
                    LONG trig_n = InterlockedIncrement(&diagnostics.astrolabe_triggers);
                    log_message("OpenUIAck (0xD8B9F0): intercepted Celestial Astrolabe #%ld (actor=0x%08X useInfoKey=%u); suppressing SkillTreePanel.",
                                trig_n, actor_key, use_info_key);
                    InterlockedExchange64(&pending_close_menus_tick, (LONG64)GetTickCount64());
                    InterlockedExchange(&pending_close_menus, 1);
                    cp_overlay_set_open(true, "Celestial Astrolabe item use (OpenUIAck)");
                    *err_out = 0;
                    return err_out;
                }
                if (ack_n <= 24) {
                    log_message("OpenUIAck (0xD8B9F0): passthrough #%ld (actor=0x%08X useInfoKey=%u, want=%u).",
                                ack_n, actor_key, use_info_key, config.astrolabe_use_info_key);
                }
            }
        }
    }
    return orig_openui_ack(self, err_out, packet);
}

static float hook_get_menu_time_scale(void *self) {
    bool pause_en = InterlockedCompareExchange(&pause_while_open_enabled, 0, 0) != 0;
    uint32_t field = (uint32_t)InterlockedCompareExchange(&diagnostics.last_field_key, 0, 0);
    if (cp_should_pause_game(pause_en, cp_overlay_is_open(), loading_is_complete(), field)) {
        InterlockedIncrement(&diagnostics.pause_frames);
        return 0.0f;
    }
    return orig_get_menu_time_scale(self);
}

/* ------------------------------------------------------------------ PoC #2 combat loop ----------- */

#include "combat_loop.c"

/* ------------------------------------------------------------------ gates ------------------------ */

static bool signatures_match(void) {
    for (size_t i = 0; i < CP_COUNT(cp_signatures); ++i) {
        if (!cp_readable(image + cp_signatures[i].rva, 32) ||
            memcmp(image + cp_signatures[i].rva, cp_signatures[i].bytes, 32) != 0) {
            log_message("Signature mismatch or existing hook: %s @0x%X.",
                        cp_signatures[i].name, cp_signatures[i].rva);
            return false;
        }
    }
    return true;
}

static bool code_gates_match(void) {
    bool ok = true;
    for (size_t i = 0; i < CP_COUNT(cp_code_gates); ++i) {
        const CpCodeGate *g = &cp_code_gates[i];
        bool same = cp_readable(image + g->rva, g->length) &&
                    memcmp(image + g->rva, g->bytes, g->length) == 0;
        if (!strcmp(g->name, "AutoSave.CheckSaveRulesCall"))   InterlockedExchange(&soft_auto_ok, same);
        if (!strcmp(g->name, "ManualSave.CheckSaveRulesCall")) InterlockedExchange(&soft_manual_ok, same);
        if (!strcmp(g->name, "LoadSlot.QueueRequestCall"))     InterlockedExchange(&soft_loadslot_ok, same);
        if (!strcmp(g->name, "ServerActor.SerializeComps"))    InterlockedExchange(&soft_serialize_comps_ok, same);
        if (!strcmp(g->name, "SkillComp.SerializeLayout"))     InterlockedExchange(&soft_skill_layout_ok, same);
        if (!same && (!strcmp(g->name, "RequestLeave.Body") || !strcmp(g->name, "RequestLeave.StateGuard")))
            InterlockedExchange(&combat_reclaim_gate_ok, 0);    /* reclamation falls back to bodies the game removes */
        if (!same) {
            log_message("Code gate %s @0x%X differs%s.",
                        g->name, g->rva, g->soft ? " (soft: fallback active)" : "");
            if (!g->soft) ok = false;
        }
    }
    return ok;
}

/* vtable slot -> function pointer gates (handler dispatch, ActorManager lookup, apply, NotifyDead, admin check). */
static bool pointer_gates_match(void) {
    bool ok = true;
    for (size_t i = 0; i < CP_COUNT(cp_pointer_gates); ++i) {
        const CpPointerGate *g = &cp_pointer_gates[i];
        if (!g->slot) continue;
        const uint8_t *value = cp_readable(image + g->slot, 8) ? (const uint8_t *)read_ptr(image + g->slot) : NULL;
        if (value != image + g->target) {
            log_message("Pointer gate %s @0x%X differs (0x%X, want 0x%X).", g->name, g->slot,
                        value ? rva_of(value) : 0u, g->target);
            ok = false;
        }
    }
    return ok;
}

/* ------------------------------------------------------------------ startup ---------------------- */

#ifndef CP_SELF_TEST
static bool hash_file_sha256(const wchar_t *path, char hex[65]) {
    bool okay = false;
    BCRYPT_ALG_HANDLE alg = NULL;
    BCRYPT_HASH_HANDLE hash = NULL;
    unsigned char *obj = NULL, *buf = NULL;
    unsigned char digest[32];
    HANDLE file = INVALID_HANDLE_VALUE;
    DWORD len = 0, used = 0;
    if (BCryptOpenAlgorithmProvider(&alg, BCRYPT_SHA256_ALGORITHM, NULL, 0) < 0) goto done;
    if (BCryptGetProperty(alg, BCRYPT_OBJECT_LENGTH, (PUCHAR)&len, sizeof(len), &used, 0) < 0) goto done;
    obj = HeapAlloc(GetProcessHeap(), 0, len);
    buf = HeapAlloc(GetProcessHeap(), 0, 1 << 20);
    if (!obj || !buf || BCryptCreateHash(alg, &hash, obj, len, NULL, 0, 0) < 0) goto done;
    file = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                       NULL, OPEN_EXISTING, FILE_FLAG_SEQUENTIAL_SCAN, NULL);
    if (file == INVALID_HANDLE_VALUE) goto done;
    for (;;) {
        DWORD count = 0;
        if (!ReadFile(file, buf, 1 << 20, &count, NULL)) goto done;
        if (!count) break;
        if (BCryptHashData(hash, buf, count, 0) < 0) goto done;
    }
    if (BCryptFinishHash(hash, digest, sizeof(digest), 0) < 0) goto done;
    for (unsigned i = 0; i < 32; ++i) sprintf(hex + 2 * i, "%02x", digest[i]);
    hex[64] = 0;
    okay = true;
done:
    if (file != INVALID_HANDLE_VALUE) CloseHandle(file);
    if (hash) BCryptDestroyHash(hash);
    if (obj) HeapFree(GetProcessHeap(), 0, obj);
    if (buf) HeapFree(GetProcessHeap(), 0, buf);
    if (alg) BCryptCloseAlgorithmProvider(alg, 0);
    return okay;
}

static bool sibling_path(wchar_t out[MAX_PATH], const wchar_t *extension) {
    DWORD n = GetModuleFileNameW(own_module, out, MAX_PATH);
    if (!n || n >= MAX_PATH) return false;
    wchar_t *dot = wcsrchr(out, L'.');
    if (!dot || (size_t)(dot - out) + wcslen(extension) >= MAX_PATH) return false;
    wcscpy(dot, extension);
    return true;
}

static bool asi_directory(wchar_t out[MAX_PATH]) {
    DWORD n = GetModuleFileNameW(own_module, out, MAX_PATH);
    if (!n || n >= MAX_PATH) return false;
    wchar_t *slash = wcsrchr(out, L'\\');
    if (!slash) return false;
    *slash = 0;
    return true;
}

static UINT ini_key(const wchar_t *ini, const wchar_t *name, UINT fallback) {
    wchar_t text[32];
    GetPrivateProfileStringW(L"Keys", name, L"", text, 32, ini);
    if (!text[0]) return fallback;
    if (text[1] == 0 && ((text[0] >= L'0' && text[0] <= L'9') || (text[0] >= L'A' && text[0] <= L'Z')))
        return text[0];
    unsigned long v = wcstoul(text, NULL, 0);
    return (v > 0 && v < 256) ? (UINT)v : fallback;
}

static void read_config(const wchar_t *ini) {
    wchar_t text[128];
    float v[3];
    config.enabled = GetPrivateProfileIntW(L"General", L"Enabled", 1, ini) != 0;
    config.save_block = GetPrivateProfileIntW(L"SaveBlock", L"Enabled", 1, ini) != 0;
    config.overlay_enabled = GetPrivateProfileIntW(L"Overlay", L"Enabled", 1, ini) != 0;
    config.pause_while_open = GetPrivateProfileIntW(L"Overlay", L"PauseGameWhileOpen", 1, ini) != 0;
    config.astrolabe_use_info_key = (uint32_t)GetPrivateProfileIntW(
        L"ItemTrigger", L"UseInfoKey", (INT)CP_DEFAULT_ASTROLABE_USE_KEY, ini);

    GetPrivateProfileStringW(L"Instance", L"YOffset", L"0.30", text, 128, ini);
    if (cp_parse_floats(text, v, 1) && v[0] >= -5.0f && v[0] <= 20.0f) config.y_offset = v[0];

    config.use_outdoor_override = GetPrivateProfileIntW(L"Instance", L"UseOutdoorOverride", 0, ini) != 0;
    GetPrivateProfileStringW(L"Instance", L"OutdoorOverridePos", L"0,0,0", text, 128, ini);
    if (cp_parse_floats(text, v, 3)) memcpy(config.outdoor_override_pos, v, sizeof(v));

    GetPrivateProfileStringW(L"Instance", L"AbyssPresetPos", L"-10661.75,1801.56,-3881.83", text, 128, ini);
    if (cp_parse_floats(text, v, 3)) memcpy(config.abyss_preset_pos, v, sizeof(v));

    config.key_enter_300_here  = ini_key(ini, L"EnterField300Here",  '1');
    config.key_enter_200_here  = ini_key(ini, L"EnterField200Here",  '2');
    config.key_enter_300_abyss = ini_key(ini, L"EnterField300Abyss", '3');
    config.key_return_reload   = ini_key(ini, L"ReturnViaReload",    '4');
    config.key_return_native   = ini_key(ini, L"ReturnViaNative",    '5');
    config.key_status          = ini_key(ini, L"Status",             '6');
    config.key_toggle_atlas    = ini_key(ini, L"ToggleAtlas",        'A');
}

static bool game_window_focused(void) {
    HWND w = GetForegroundWindow();
    DWORD pid = 0;
    if (w) GetWindowThreadProcessId(w, &pid);
    return pid == GetCurrentProcessId();
}

static void post_command(LONG command, const char *name) {
    if (InterlockedCompareExchange(&pending_command, command, CMD_NONE) != CMD_NONE)
        log_message("Hotkey %s ignored: previous command still pending.", name);
    else
        log_message("Hotkey %s queued for client frame loop.", name);
}

static void hotkey_loop(void) {
    const UINT keys[12] = {
        config.key_enter_300_here,
        config.key_enter_200_here,
        config.key_enter_300_abyss,
        config.key_return_reload,
        config.key_return_native,
        config.key_status,
        config.key_toggle_atlas,
        combat_config.key_run_start,
        combat_config.key_run_abort,
        combat_config.key_pool_bench,
        combat_config.key_test_spawn,
        combat_config.key_density_run,
    };
    bool down[12] = {0};
    ULONGLONG next_report = GetTickCount64() + 60000;
    unsigned reports = 0;
    for (;;) {
        Sleep(40);
        bool chord = (GetAsyncKeyState(VK_CONTROL) & 0x8000) && (GetAsyncKeyState(VK_MENU) & 0x8000);
        bool focused = chord && game_window_focused();
        for (int i = 0; i < 12; ++i) {
            bool now = focused && (GetAsyncKeyState((int)keys[i]) & 0x8000);
            if (now && !down[i]) {
                switch (i) {
                case 0: post_command(CMD_ENTER_300_HERE,  "Enter Field 300 @ here"); break;
                case 1: post_command(CMD_ENTER_200_HERE,  "Enter Field 200 @ here"); break;
                case 2: post_command(CMD_ENTER_300_ABYSS, "Enter Field 300 @ Abyss preset"); break;
                case 3: post_command(CMD_RETURN_RELOAD,   "Return via ReloadStageStart"); break;
                case 4: post_command(CMD_RETURN_NATIVE,   "Return via ReturnFromInstanceField"); break;
                case 5: post_command(CMD_STATUS,          "Status"); break;
                case 6: cp_overlay_request_toggle("Ctrl+Alt+A hotkey"); break;
                case 7:
                    combat_ui_start((GetAsyncKeyState(VK_SHIFT) & 0x8000) ? CP_PROFILE_TWISTED : CP_PROFILE_STANDARD,
                                    "Run start hotkey");
                    break;
                case 8: combat_ui_abort("Run abort hotkey"); break;
                case 9: combat_post(CP_CCMD_BENCH, cp_start_arg(combat_current_field(), 0), "Pool bench hotkey"); break;
                case 10:
                    combat_ui_test_spawn((GetAsyncKeyState(VK_SHIFT) & 0x8000) != 0, "Test spawn hotkey");
                    break;
                case 11:
                    combat_ui_start((GetAsyncKeyState(VK_SHIFT) & 0x8000) ? CP_PROFILE_STRESS : CP_PROFILE_DENSITY,
                                    "Density run hotkey");
                    break;
                }
            }
            down[i] = now;
        }
        ULONGLONG t = GetTickCount64();
        if (t >= next_report && reports < 30) {
            next_report = t + (reports < 10 ? 60000 : 600000);
            ++reports;
            CpOverlayDiag od;
            cp_overlay_get_diag(&od);
            log_message("Heartbeat: frames=%ld pumpRuns=%ld loadReqs=%ld saveChecks=%ld saveBlocked=%ld "
                        "moveField=%ld promoted=%ld xfer=%ld appear=%ld appearBlocked=%ld nullGuard=%ld "
                        "openuiAcks=%ld astrolabe=%ld menusClosed=%ld pauseFrames=%ld "
                        "dx12(hooks=%d imgui=%d tex=%d open=%d present=%lld rendered=%lld) "
                        "lastField=%ld inInstance=%ld",
                        diagnostics.frame_calls, diagnostics.pump_runs, diagnostics.queue_calls,
                        diagnostics.save_checks, diagnostics.save_blocked,
                        diagnostics.move_field_calls, diagnostics.cross_field_promoted, diagnostics.cross_field_calls,
                        diagnostics.appear_calls, diagnostics.appear_blocked, diagnostics.null_owner_guarded,
                        diagnostics.openui_acks, diagnostics.astrolabe_triggers,
                        diagnostics.menus_closed, diagnostics.pause_frames,
                        od.hooks_installed, od.imgui_ready, od.tex_loaded, od.atlas_open,
                        (long long)od.present_frames, (long long)od.rendered_frames,
                        InterlockedCompareExchange(&diagnostics.last_field_key, 0, 0),
                        InterlockedCompareExchange(&in_instance_field, 0, 0));
        }
    }
}

static DWORD WINAPI start_plugin(void *parameter) {
    (void)parameter;
    wchar_t path[MAX_PATH], ini[MAX_PATH], host[MAX_PATH];
    DWORD n = GetModuleFileNameW(NULL, host, MAX_PATH);
    if (!n || n >= MAX_PATH) goto done;
    const wchar_t *name = wcsrchr(host, L'\\');
    name = name ? name + 1 : host;
    /* Non-game hosts (DMM, probes, scanners): no log, no hooks. */
    if (_wcsicmp(name, L"CrimsonDesert.exe") != 0) goto done;

    InitializeCriticalSection(&log_lock);
    log_lock_ready = true;
    if (sibling_path(path, L".log")) {
        log_file = CreateFileW(path, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE,
                               NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    }
    log_message("Celestial Path " CP_VERSION " (PoC #2 combat loop + spawn verification harness + density test + DX12 Atlas build); pid=%lu.", GetCurrentProcessId());
    if (sibling_path(ini, L".ini")) {
        read_config(ini);
        combat_read_config(ini);
    }
    if (!config.enabled) {
        log_message("Disabled in CelestialPath.ini.");
        goto done;
    }

    char hash[65];
    if (!hash_file_sha256(host, hash)) {
        log_message("Failed to hash CrimsonDesert.exe; no hooks installed.");
        goto done;
    }
    log_message("Game SHA256: %s", hash);
    if (strcmp(hash, cp_expected_sha256) != 0) {
        log_message("Unsupported game build; targets %s (%s). No hooks installed.",
                    CP_GAME_PATCH, CP_GAME_FILE_VERSION);
        goto done;
    }

    image = (uint8_t *)GetModuleHandleW(NULL);
    IMAGE_NT_HEADERS64 *nt = (IMAGE_NT_HEADERS64 *)(image + ((IMAGE_DOS_HEADER *)image)->e_lfanew);
    image_size = nt->OptionalHeader.SizeOfImage;

    if (!signatures_match() || !code_gates_match() || !pointer_gates_match()) {
        log_message("Gate failed; no hooks installed; original game behavior retained.");
        goto done;
    }
    if (_tls_index == 0) {
        log_message("Non-standard loader (_tls_index == 0); no hooks installed.");
        goto done;
    }

    InterlockedExchange(&save_block_enabled, config.save_block ? 1 : 0);
    InterlockedExchange(&pause_while_open_enabled, config.pause_while_open ? 1 : 0);

    game_uiphase_request_menu = (UiPhaseRequestMenuFn)(image + CP_RVA_UiPhaseManager_RequestMenu);
    game_stream_ctor          = (StreamCtorFn)(image + CP_RVA_SerializeStream_Ctor);
    game_loadreq_ctor         = (LoadingReqCtorFn)(image + CP_RVA_LoadingRequest_Ctor);
    game_loadreq_dtor         = (LoadingReqDtorFn)(image + CP_RVA_LoadingRequest_Dtor);
    game_build_reload         = (BuildReloadStageStartFn)(image + CP_RVA_ClientRequest_BuildReloadStageStart);
    game_return_from_instance = (ReturnFromInstanceFn)(image + CP_RVA_ReturnFromInstanceField);
    game_get_self_player      = (GetSelfPlayerFn)(image + CP_RVA_ClientActorManager_GetSelfPlayer);
    game_get_user_actor       = (GetUserActorFn)(image + CP_RVA_ClientPlayer_GetUserActor);
    game_field_info_find      = (FieldInfoFindFn)(image + CP_RVA_FieldInfoManager_Find);
    game_xform_from_packet    = (XformFromPacketFn)(image + CP_RVA_SpawnTransform_FromPacket);
    game_transform_get        = (TransformGetFn)(image + CP_RVA_Transform_Get);
    game_scope_release        = (ScopeReleaseFn)(image + CP_RVA_ClientActorScope_Release);

    MH_STATUS status = MH_Initialize();
    if (status != MH_OK && status != MH_ERROR_ALREADY_INITIALIZED) {
        log_message("MH_Initialize failed: %s", MH_StatusToString(status));
        goto done;
    }

    void *targets[15] = {
        image + CP_RVA_FrameLoop_Update,
        image + CP_RVA_LoadingManager_QueueRequest,
        image + CP_RVA_SaveCatalogue_CheckSaveRules,
        image + CP_RVA_ServerTransformSync_MoveField,
        image + CP_RVA_ServerTransformSync_ExecuteCrossField,
        image + CP_RVA_ServerField_SendActorAppear,
        image + CP_RVA_SceneActor_LookupCompByType,
        image + CP_RVA_TrocOpenUIAck_Slot2,
        image + CP_RVA_UiControlManager_GetMenuTimeScale,
        image + CP_RVA_ServerRequest_ExecuteQueuedEvent,
        image + CP_RVA_TrocTrMoveActorReq_Slot2,
        image + CP_RVA_ICreateServerActorDesc_ApplyToActor,
        image + CP_RVA_Error_Lookup,
        image + CP_RVA_ServerStatus_NotifyDead,
        image + CP_RVA_Relation_Query,
    };
    void *detours[15] = {
        (void *)&hook_frame_update,
        (void *)&hook_queue,
        (void *)&hook_check_save,
        (void *)&hook_move_field,
        (void *)&hook_cross_field_transfer,
        (void *)&hook_send_actor_appear,
        (void *)&hook_lookup_scene_comp,
        (void *)&hook_openui_ack,
        (void *)&hook_get_menu_time_scale,
        (void *)&hook_exec_queued_event,
        (void *)&hook_move_actor_req,
        (void *)&hook_desc_apply,
        (void *)&hook_error_lookup,
        (void *)&hook_notify_dead,
        (void *)&hook_rel_query,
    };
    void **originals[15] = {
        (void **)&orig_frame_update,
        (void **)&orig_queue,
        (void **)&orig_check_save,
        (void **)&orig_move_field,
        (void **)&orig_cross_field_transfer,
        (void **)&orig_send_actor_appear,
        (void **)&orig_lookup_scene_comp,
        (void **)&orig_openui_ack,
        (void **)&orig_get_menu_time_scale,
        (void **)&orig_exec_queued_event,
        (void **)&orig_move_actor_req,
        (void **)&orig_desc_apply,
        (void **)&orig_error_lookup,
        (void **)&orig_notify_dead,
        (void **)&orig_rel_query,
    };

    unsigned created = 0;
    for (; created < CP_COUNT(targets); ++created) {
        status = MH_CreateHook(targets[created], detours[created], originals[created]);
        if (status != MH_OK) break;
    }
    if (status == MH_OK) {
        for (unsigned i = 0; i < CP_COUNT(targets) && status == MH_OK; ++i) status = MH_QueueEnableHook(targets[i]);
        if (status == MH_OK) status = MH_ApplyQueued();
    }
    if (status != MH_OK) {
        log_message("Hook setup failed: %s", MH_StatusToString(status));
        for (unsigned i = 0; i < created; ++i) {
            MH_DisableHook(targets[i]);
            MH_RemoveHook(targets[i]);
        }
        goto done;
    }

    wchar_t dir[MAX_PATH] = {0};
    asi_directory(dir);
    cp_overlay_start(dir, config.overlay_enabled);

    InterlockedExchange(&initialization_status, 1);
    log_message("Hooks ready (%u). SaveBlock=%s Overlay=%s PauseOnOpen=%s AstrolabeUseKey=%u YOffset=%.2f AbyssPreset=(%.2f,%.2f,%.2f).",
                (unsigned)CP_COUNT(targets), config.save_block ? "ON" : "OFF",
                config.overlay_enabled ? "ON" : "OFF", config.pause_while_open ? "ON" : "OFF",
                config.astrolabe_use_info_key, (double)config.y_offset,
                (double)config.abyss_preset_pos[0], (double)config.abyss_preset_pos[1], (double)config.abyss_preset_pos[2]);
    log_message("Hotkeys (Ctrl+Alt, game focused): %c=ToggleAtlas, %c=Field300@here, %c=Field200@here, %c=Field300@Abyss, "
                "%c=Return(Reload->Field1), %c=Return(Native 0x7562A0), %c=Status.",
                (char)config.key_toggle_atlas,
                (char)config.key_enter_300_here, (char)config.key_enter_200_here, (char)config.key_enter_300_abyss,
                (char)config.key_return_reload, (char)config.key_return_native, (char)config.key_status);
    log_message("Combat hotkeys (Ctrl+Alt): %c=Run start (+Shift: twisted), %c=Run abort, %c=Pool bench, %c=Test spawn, "
                "%c=Density run (+Shift: stress). Reclaim gate=%ld.",
                (char)combat_config.key_run_start, (char)combat_config.key_run_abort,
                (char)combat_config.key_pool_bench, (char)combat_config.key_test_spawn,
                (char)combat_config.key_density_run, InterlockedCompareExchange(&combat_reclaim_gate_ok, 0, 0));
    combat_log_config();
    hotkey_loop();
    return 0;

done:
    if (log_file != INVALID_HANDLE_VALUE) { CloseHandle(log_file); log_file = INVALID_HANDLE_VALUE; }
    if (log_lock_ready) { DeleteCriticalSection(&log_lock); log_lock_ready = false; }
    InterlockedExchange(&initialization_status, 0);
    return 0;
}

__declspec(dllexport) const char *CelestialPathBuildInfo(void) {
    return "Celestial Path " CP_VERSION " (Phase 4 development); Crimson Desert " CP_GAME_PATCH " verified executable only";
}

__declspec(dllexport) LONG CelestialPathStatus(void) {
    return InterlockedCompareExchange(&initialization_status, 0, 0);
}

BOOL WINAPI DllMain(HINSTANCE instance, DWORD reason, LPVOID reserved) {
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        own_module = instance;
        HANDLE worker = CreateThread(NULL, 0, start_plugin, NULL, 0, NULL);
        if (worker) CloseHandle(worker);
    }
    return TRUE;
}
#endif
