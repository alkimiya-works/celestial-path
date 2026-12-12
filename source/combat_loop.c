/* Celestial Path -- PoC #2 combat loop (Phase 3, Issue #4). Included by CelestialPath.c (single translation unit).
 *
 * Proves one full mapping cycle inside RoguelikeField (200) / BossRushField (300):
 *   multi-pack spawn -> scoped twisted-ally hostility -> kill tracking + immediate reclamation ->
 *   boss spawn + stat scaling -> boss kill -> reward payout -> safe return to MainField (1).
 *
 * Threads:
 *   - Server realm thread: everything that touches server actors runs inside the ServerRequest::ExecuteQueuedEvent
 *     (CDAL 341) hook, only when 341 returns into DrainSimulationQueue (CDAL 349), the loop continues, and TLS
 *     selects the server realm (BountyHunt A2 design). Spawns, kills, stat changes and item rewards are made by
 *     calling the game's own Troc cheat request handlers with a freshly built packet whose sender is the player body.
 *   - Any thread: NotifyDead (CDAL 389) pushes victim keys into a lock-free ring; RelQuery (0x253A660) reads a
 *     lock-free key set. Neither ever calls into game code beyond the original function.
 *   - Client frame thread: posts commands through a single-word mailbox and reads published counters.
 *
 * Save neutrality: runs start only inside instance fields 200/300 (already save-blocked); the tracked set also holds
 * the save block on its own; no MainField state is written. Hostility applies only to keys this module spawned.
 */

/* Return address of DrainSimulationQueue's call to ExecuteQueuedEvent (verified by verify_gates.py). */
#define CP_RET_349_CALL              0x2B376B2u

/* Verified object offsets (checked against data/2.06.1/poc2_addresses.json by verify_gates.py). */
#define OFF_ACTOR_KIND_INFO          0x88u
#define OFF_ACTOR_USER_ACTOR         0xA0u
#define OFF_STATUS_OWNER             0x08u
#define OFF_STATUS_SPAWN_REASON      0x2F0u
#define OFF_STATUS_PAYLOAD_E         0x300u
#define OFF_STATUS_DESPAWN_DIST      0x49Cu
#define OFF_STATUS_DEAD_FLAG         0x293u
#define OFF_TROC_HANDLER_MSG_ID      0x0Cu
#define OFF_TROC_HANDLER_DISABLED    0x21u
#define OFF_PACKET_SENDER            0x00u
#define OFF_PACKET_TRUSTED           0x38u
#define OFF_REALM_ACTOR_MGR          0x10u
#define OFF_USER_COMP_CHILDREN       0x18u
#define OFF_CHILD_OWNER              0x08u
#define OFF_CHILD_SLOTS              0x18u
#define OFF_CHILD_CAPACITY           0x20u
#define OFF_ACTOR_STATE_WORD         0x5Eu    /* RequestLeave refuses 0x20 / 0x40 (RequestLeave.StateGuard) */
#define OFF_ACTOR_PARENT_KEY         0xACu
#define OFF_ACTOR_FLAG94             0x94u

#define CP_SPAWN_PAYLOAD_SIZE        58u
#define CP_TROC_HEADER_SIZE          5u
#define CP_TROC_PACKET_SIZE          0x40u
#define CP_TROC_MAX_PAYLOAD          0x200u
#define CP_SPAWN_KIND_CHEAT          0x2Au   /* worker maps 0x2A to 0x21 (cheat spawn, despawn case 9) */
#define CP_TRACK_MAX                 96u
#define CP_KEYSET_SIZE               256u    /* power of two, > 2 * CP_TRACK_MAX */
#define CP_DEATH_RING_SIZE           128u    /* power of two */
#define CP_KEY_LIST_MAX              8u
#define CP_KILL_PAYLOAD_SIZE         8u
#define CP_VARYSTAT_PAYLOAD_SIZE     15u
#define CP_ITEM_GROUND_PAYLOAD_SIZE  236u
#define CP_CREATE_ITEM_PAYLOAD_SIZE  369u
#define CP_LEAVE_REASON_CHEAT        0x19u   /* reason the cheat-cleanup despawn passes to RequestLeave (0x3090007) */
#define CP_SPAWN_REASON_CHEAT        0x21u   /* ServerStatus +0x2F0 after the worker maps D 0x2A */
#define CP_ACTOR_STATE_LEAVING       0x20u
#define CP_ACTOR_STATE_LEFT          0x40u

#define CP_REL_ENEMY                 0u
#define CP_REL_ALLY                  2u

typedef uint64_t (*ExecQueuedEventFn)(void *opaque, void *event, uint64_t arg, uint8_t *keep_going);
typedef uint32_t *(*TrocSlot2Fn)(void *handler, uint32_t *err, void *packet);
typedef uint32_t *(*DescApplyFn)(void *desc, uint32_t *err, void *field, uint8_t *actor);
typedef void *(*ErrorLookupFn)(void *table, const uint32_t *code);
typedef void (*NotifyDeadFn)(void *status, void *source_actor, uint64_t time, uint8_t reason, uint8_t flag_a);
typedef uint32_t (*RelQueryFn)(void *actor_a, void *actor_b, uint8_t static_flag, void *unused_r9);

/* ------------------------------------------------------------------ pure helpers (selftest) ---------- */

/* TEST keeps vanilla relations; TEST_HOSTILE is forced hostile like a run boss ([TestSpawn] ForceHostile=1).
 * COMPANION is an extra actor a spawn created next to the primary one (bandit rows apply twice): observed and
 * sent away after its parent, never counted as a kill, never forced hostile. */
enum {
    CP_ROLE_NONE = 0, CP_ROLE_PACK = 1, CP_ROLE_TWISTED = 2, CP_ROLE_BOSS = 3, CP_ROLE_BENCH = 4, CP_ROLE_TEST = 5,
    CP_ROLE_TEST_HOSTILE = 6, CP_ROLE_COMPANION = 7,
};
enum { CP_TRACK_FREE = 0, CP_TRACK_ALIVE = 1, CP_TRACK_DEAD = 2, CP_TRACK_GONE = 3 };
enum {
    CP_RUN_IDLE = 0,
    CP_RUN_SPAWNING,
    CP_RUN_PURGE,
    CP_RUN_BOSS_PENDING,
    CP_RUN_BOSS,
    CP_RUN_REWARD,
    CP_RUN_COMPLETE,
    CP_RUN_FAILED,
    CP_RUN_BENCH,
};
enum { CP_PROFILE_STANDARD = 0, CP_PROFILE_TWISTED = 1 };

#define CP_ROLE_BIT(r) (1u << (r))
#define CP_ROLES_PURGE (CP_ROLE_BIT(CP_ROLE_PACK) | CP_ROLE_BIT(CP_ROLE_TWISTED))
#define CP_ROLES_TEST  (CP_ROLE_BIT(CP_ROLE_TEST) | CP_ROLE_BIT(CP_ROLE_TEST_HOSTILE))
/* Every role a spawn request creates directly (companions follow their parent and are excluded). */
#define CP_ROLES_ALL   (CP_ROLE_BIT(CP_ROLE_PACK) | CP_ROLE_BIT(CP_ROLE_TWISTED) | CP_ROLE_BIT(CP_ROLE_BOSS) | \
                        CP_ROLE_BIT(CP_ROLE_BENCH) | CP_ROLES_TEST)

static const char *cp_run_phase_name(uint32_t phase) {
    switch (phase) {
    case CP_RUN_IDLE: return "IDLE";
    case CP_RUN_SPAWNING: return "SPAWNING";
    case CP_RUN_PURGE: return "PURGE";
    case CP_RUN_BOSS_PENDING: return "BOSS_PENDING";
    case CP_RUN_BOSS: return "BOSS";
    case CP_RUN_REWARD: return "REWARD";
    case CP_RUN_COMPLETE: return "COMPLETE";
    case CP_RUN_FAILED: return "FAILED";
    case CP_RUN_BENCH: return "BENCH";
    default: return "?";
    }
}

static const char *cp_role_name(uint8_t role) {
    switch (role) {
    case CP_ROLE_PACK: return "pack";
    case CP_ROLE_TWISTED: return "twisted";
    case CP_ROLE_BOSS: return "boss";
    case CP_ROLE_BENCH: return "bench";
    case CP_ROLE_TEST: return "test";
    case CP_ROLE_TEST_HOSTILE: return "test-hostile";
    case CP_ROLE_COMPANION: return "companion";
    default: return "none";
    }
}

static void cp_put_u16(uint8_t *p, uint16_t v) { memcpy(p, &v, 2); }
static void cp_put_u32(uint8_t *p, uint32_t v) { memcpy(p, &v, 4); }

/* TrocTrSpawnCharacterCheatReq content, 58 bytes (BountyHunt RESEARCH.md 14, handler 0x2DE45C0):
 * +0 character key, +4 A (0), +8 B (reference actor key; 0 = absolute world), +12 pos f3, +24 quat f4,
 * +40 scale f3, +52 C (must be 1), +53 D (spawn kind), +54 E (u32 spawn reason, 0). */
static void cp_build_spawn_payload(uint8_t out[CP_SPAWN_PAYLOAD_SIZE], uint32_t char_key, uint32_t ref_key,
                                   const float pos[3], const float rot[4], const float scale[3],
                                   uint8_t kind, uint32_t e) {
    memset(out, 0, CP_SPAWN_PAYLOAD_SIZE);
    cp_put_u32(out + 0, char_key);
    cp_put_u32(out + 4, 0);
    cp_put_u32(out + 8, ref_key);
    memcpy(out + 12, pos, 12);
    memcpy(out + 24, rot, 16);
    memcpy(out + 40, scale, 12);
    out[52] = 1;
    out[53] = kind;
    cp_put_u32(out + 54, e);
}

/* Troc message bytes: [u16 msg id][u8 0][u16 content length][content]. Returns the total length or 0. */
static uint16_t cp_build_troc_message(uint8_t *bytes, size_t cap, uint16_t msg_id,
                                      const uint8_t *payload, uint16_t length) {
    if (!bytes || (size_t)CP_TROC_HEADER_SIZE + length > cap || length > CP_TROC_MAX_PAYLOAD) return 0;
    cp_put_u16(bytes, msg_id);
    bytes[2] = 0;
    cp_put_u16(bytes + 3, length);
    if (length) memcpy(bytes + CP_TROC_HEADER_SIZE, payload, length);
    return (uint16_t)(CP_TROC_HEADER_SIZE + length);
}

/* Packet context the handler and worker read: +0 sender actor, +0x10 u16 total, +0x18 bytes, +0x38 trusted (0). */
static void cp_build_troc_packet(uint8_t packet[CP_TROC_PACKET_SIZE], const void *sender,
                                 const uint8_t *bytes, uint16_t total) {
    memset(packet, 0, CP_TROC_PACKET_SIZE);
    put_ptr(packet + OFF_PACKET_SENDER, sender);
    cp_put_u16(packet + OFF_PACKET_TOTAL_LEN, total);
    put_ptr(packet + OFF_PACKET_RAW_PTR, bytes);
    packet[OFF_PACKET_TRUSTED] = 0;
}

/* TrocTrKillCheatReq content (handler 0x2DE5670 -> worker 0x3098AA0): u32 target key, u32 lethal flag.
 * Flag 0 forces a real death (the transaction +0x4F path); nonzero may leave the target downed. Always 0. */
static void cp_build_kill_payload(uint8_t out[CP_KILL_PAYLOAD_SIZE], uint32_t target_key) {
    cp_put_u32(out + 0, target_key);
    cp_put_u32(out + 4, 0);
}

/* TrocTrVaryStatCheatReq content (handler 0x2DE52B0 -> worker 0x3097A90), 15 bytes:
 * +0 target key, +4 statusinfo key, +8 op (0 current, 1 max, 2 regen), +9 i32 amount (x1000 internally),
 * +13 modeA (amount is a percentage / ppm), +14 modeB (op 1: refill current to the new max). */
static void cp_build_varystat_payload(uint8_t out[CP_VARYSTAT_PAYLOAD_SIZE], uint32_t target_key, uint32_t stat_key,
                                      uint8_t op, int32_t amount, uint8_t mode_a, uint8_t mode_b) {
    memset(out, 0, CP_VARYSTAT_PAYLOAD_SIZE);
    cp_put_u32(out + 0, target_key);
    cp_put_u32(out + 4, stat_key);
    out[8] = op;
    memcpy(out + 9, &amount, 4);
    out[13] = mode_a;
    out[14] = mode_b;
}

static void cp_put_identity_frame(uint8_t *p, const float pos[3]) {
    /* {pos f3, quat f4 (0,0,0,1), scale f3 (1,1,1)} */
    const float quat[4] = {0.0f, 0.0f, 0.0f, 1.0f};
    const float scale[3] = {1.0f, 1.0f, 1.0f};
    memcpy(p + 0, pos, 12);
    memcpy(p + 12, quat, 16);
    memcpy(p + 28, scale, 12);
}

/* TrocTrSpawnItemToGroundByCheatReq content (handler 0x2E339F0 -> worker 0x309C9D0), 236 bytes:
 * +0 u32 item key, +4 i64 count, +12 i16 enchant, +14 local velocity info (64), +78 parent id (8),
 * +86 parent velocity info (64), +150 transform (40), +190 drop quat (16), +206 drop world position (12), +218 18 bytes.
 * The drop core (0x2F876F0) reads only the drop quat and position (struct +0xB0/+0xC0, gate DropCore.RotPosUse). */
#define CP_ITEM_GROUND_OFF_LOCAL_VEL   14u
#define CP_ITEM_GROUND_OFF_PARENT_VEL  86u
#define CP_ITEM_GROUND_OFF_TRANSFORM   150u
#define CP_ITEM_GROUND_OFF_DROP_ROT    190u
#define CP_ITEM_GROUND_OFF_DROP_POS    206u
static void cp_build_item_ground_payload(uint8_t out[CP_ITEM_GROUND_PAYLOAD_SIZE], uint32_t item_key, int64_t count,
                                         const float world_pos[3]) {
    const float zero[3] = {0.0f, 0.0f, 0.0f};
    const float quat[4] = {0.0f, 0.0f, 0.0f, 1.0f};
    memset(out, 0, CP_ITEM_GROUND_PAYLOAD_SIZE);
    cp_put_u32(out + 0, item_key);
    memcpy(out + 4, &count, 8);
    cp_put_identity_frame(out + CP_ITEM_GROUND_OFF_LOCAL_VEL, zero);        /* + linear/angular velocity zero */
    cp_put_identity_frame(out + CP_ITEM_GROUND_OFF_PARENT_VEL, zero);
    cp_put_identity_frame(out + CP_ITEM_GROUND_OFF_TRANSFORM, world_pos);
    memcpy(out + CP_ITEM_GROUND_OFF_DROP_ROT, quat, 16);
    memcpy(out + CP_ITEM_GROUND_OFF_DROP_POS, world_pos, 12);
}

/* TrocTrCreateItemFromTrItemValueCheatReq content (handler 0x2E337C0, parser 0x27A2E30), 369 bytes.
 * The sentinels mirror a freshly constructed TrItemValue (0x275BCC2..BD43); all-zero records would make the
 * converter 0x275C4D0 append junk entries. Stackable items only (socket count 0). */
static void cp_build_create_item_payload(uint8_t out[CP_CREATE_ITEM_PAYLOAD_SIZE], uint32_t item_key, int64_t count,
                                         uint16_t endurance) {
    const int64_t minus_one = -1;
    memset(out, 0, CP_CREATE_ITEM_PAYLOAD_SIZE);
    memcpy(out + 0, &minus_one, 8);                     /* instance id */
    cp_put_u32(out + 8, item_key);
    cp_put_u16(out + 12, 0);                            /* enchant */
    memcpy(out + 14, &count, 8);
    cp_put_u16(out + 38, endurance);                    /* max endurance (ignored) */
    cp_put_u16(out + 40, endurance);                    /* durability */
    for (unsigned i = 0; i < 5; ++i) out[58 + i * 7 + 6] = 0xFF;   /* 5 x {u32 0, u16 0, u8 FF} */
    out[93] = 0;                                        /* socket count */
    cp_put_u16(out + 94, 0x00FF);
    for (unsigned i = 0; i < 12; ++i) {                 /* 12 x {u32 0, FF, u32 0, FF, u16 FFFF, 00} */
        uint8_t *r = out + 96 + i * 13;
        r[4] = 0xFF;
        r[9] = 0xFF;
        r[10] = 0xFF;
        r[11] = 0xFF;
    }
    cp_put_u32(out + 260, 0xFFFFFFFFu);
    memcpy(out + 272, &minus_one, 8);
    for (unsigned i = 0; i < 6; ++i) out[296 + i * 5] = 0x12;      /* 6 x {u8 0x12 none, i32 0} */
    for (unsigned i = 0; i < 3; ++i) out[326 + i * 9 + 4] = 0xFF;  /* 3 x {u32 0, u8 FF, u32 0} */
    out[361] = 1;
}

/* Ring layout in the reference actor's frame (x right, y up, z forward): pack p of N sits on a circle of
 * `radius`, pack 0 straight ahead; its members sit on a small circle of `spread` around the pack centre. */
static void cp_pack_member_offset(uint32_t packs, uint32_t members, uint32_t p, uint32_t m,
                                  float radius, float spread, float height, float out[3]) {
    const float two_pi = 6.28318530718f;
    if (packs == 0) packs = 1;
    if (members == 0) members = 1;
    float a = two_pi * (float)(p % packs) / (float)packs;
    float cx = sinf(a) * radius, cz = cosf(a) * radius;
    if (members > 1) {
        float b = a + two_pi * (float)(m % members) / (float)members;
        cx += sinf(b) * spread;
        cz += cosf(b) * spread;
    }
    out[0] = cx;
    out[1] = height;
    out[2] = cz;
}

/* Run plan entry i: pack p = i / size, member m = i % size. The twisted profile turns the first
 * `twisted_per_pack` members of every pack into twisted soldiers (allied faction made hostile). */
static void cp_plan_spawn(uint32_t i, uint32_t profile, uint32_t pack_size, uint32_t twisted_per_pack,
                          const uint32_t *pack_keys, uint32_t pack_key_count,
                          const uint32_t *twisted_keys, uint32_t twisted_key_count,
                          uint32_t *out_char, uint8_t *out_role, uint8_t *out_pack, uint32_t *out_member) {
    if (pack_size == 0) pack_size = 1;
    uint32_t p = i / pack_size, m = i % pack_size;
    bool twisted = profile == CP_PROFILE_TWISTED && twisted_key_count > 0 && m < twisted_per_pack;
    if (twisted) {
        *out_char = twisted_keys[(p + m) % twisted_key_count];
        *out_role = CP_ROLE_TWISTED;
    } else {
        *out_char = pack_key_count ? pack_keys[(p * pack_size + m) % pack_key_count] : 0u;
        *out_role = CP_ROLE_PACK;
    }
    *out_pack = (uint8_t)(p > 255u ? 255u : p);
    *out_member = m;
}

/* "50025, 50028,50027" -> {50025, 50028, 50027}. Returns the count (0 on any malformed entry). */
static uint32_t cp_parse_u32_list(const wchar_t *text, uint32_t *out, uint32_t max) {
    uint32_t n = 0;
    const wchar_t *p = text;
    if (!p) return 0;
    while (*p) {
        while (*p == L' ' || *p == L'\t' || *p == L',') ++p;
        if (!*p) break;
        if (n >= max) return 0;
        wchar_t *end = NULL;
        unsigned long v = wcstoul(p, &end, 0);
        if (end == p || v == 0 || v > 0xFFFFFFFFul) return 0;
        out[n++] = (uint32_t)v;
        p = end;
        while (*p == L' ' || *p == L'\t') ++p;
        if (*p && *p != L',') return 0;
    }
    return n;
}

typedef struct CpTracked {
    uint32_t key;
    uint32_t char_key;
    uint8_t role;
    uint8_t pack;
    uint8_t state;
    uint8_t removed;      /* 1 once the actor no longer resolves (reclaimed or despawned) */
    uint8_t leave_sent;   /* RequestLeave (or the abort kill) was issued once */
    uint8_t dead_flag0;   /* status dead byte at spawn; the poll fallback only trusts a 0 -> nonzero change */
    uint8_t probe_stage;  /* harness follow-up reports already written (test roles and their companions) */
    uint8_t have_spawn_pos;
    uint32_t parent_key;  /* COMPANION: key of the primary actor the same spawn request created */
    float spawn_pos[3];   /* world position right after the spawn (harness movement report) */
    uint64_t spawn_tick;
    uint64_t end_tick;
    uint64_t leave_tick;
    uint64_t removed_tick; /* when the key stopped resolving */
} CpTracked;

typedef struct CpTrackSet {
    CpTracked e[CP_TRACK_MAX];
    uint32_t count;
} CpTrackSet;

static CpTracked *cp_track_find(CpTrackSet *s, uint32_t key) {
    if (!key) return NULL;
    for (uint32_t i = 0; i < s->count; ++i)
        if (s->e[i].key == key) return &s->e[i];
    return NULL;
}

static CpTracked *cp_track_add(CpTrackSet *s, uint32_t key, uint32_t char_key, uint8_t role, uint8_t pack, uint64_t tick) {
    if (!key || role == CP_ROLE_NONE) return NULL;
    CpTracked *t = cp_track_find(s, key);
    if (t) return t;
    if (s->count >= CP_TRACK_MAX) return NULL;
    t = &s->e[s->count++];
    memset(t, 0, sizeof(*t));
    t->key = key;
    t->char_key = char_key;
    t->role = role;
    t->pack = pack;
    t->state = CP_TRACK_ALIVE;
    t->spawn_tick = tick;
    return t;
}

/* ALIVE -> DEAD exactly once (NotifyDead may repeat through HandleDead, CDAL 386). Returns true on a new kill. */
static bool cp_track_mark_dead(CpTrackSet *s, uint32_t key, uint64_t tick) {
    CpTracked *t = cp_track_find(s, key);
    if (!t || t->state != CP_TRACK_ALIVE) return false;
    t->state = CP_TRACK_DEAD;
    t->end_tick = tick;
    return true;
}

/* The key no longer resolves: ALIVE -> GONE (vanished without a death); DEAD stays DEAD and is flagged removed.
 * Returns true only for ALIVE -> GONE. */
static bool cp_track_mark_gone(CpTrackSet *s, uint32_t key, uint64_t tick) {
    CpTracked *t = cp_track_find(s, key);
    if (!t) return false;
    if (!t->removed) t->removed_tick = tick;
    t->removed = 1;
    if (t->state != CP_TRACK_ALIVE) return false;
    t->state = CP_TRACK_GONE;
    t->end_tick = tick;
    return true;
}

/* Drop entries whose actor no longer resolves; keeps the order of the rest. Returns the number dropped. */
static uint32_t cp_track_compact(CpTrackSet *s) {
    uint32_t w = 0, dropped = 0;
    for (uint32_t r = 0; r < s->count; ++r) {
        if (s->e[r].removed) { ++dropped; continue; }
        if (w != r) s->e[w] = s->e[r];
        ++w;
    }
    for (uint32_t i = w; i < s->count; ++i) memset(&s->e[i], 0, sizeof(s->e[i]));
    s->count = w;
    return dropped;
}

static uint32_t cp_track_count(const CpTrackSet *s, uint32_t role_mask, uint8_t state) {
    uint32_t n = 0;
    for (uint32_t i = 0; i < s->count; ++i)
        if ((role_mask & CP_ROLE_BIT(s->e[i].role)) && (state == CP_TRACK_FREE || s->e[i].state == state)) ++n;
    return n;
}

/* A companion is sent away once its parent no longer resolves (or was never tracked) for `delay_ms`: if the game
 * removes it together with its parent, it is already gone by then and nothing is called. */
static bool cp_companion_should_leave(const CpTracked *companion, const CpTracked *parent, uint64_t now,
                                      uint32_t delay_ms) {
    if (!companion || companion->role != CP_ROLE_COMPANION || companion->removed || companion->leave_sent) return false;
    if (!parent) return true;
    return parent->removed && now >= parent->removed_tick && now - parent->removed_tick >= delay_ms;
}

/* Harness follow-up reports for test actors and their companions: stage 1 after 3 s, stage 2 after 10 s. */
#define CP_PROBE_STAGE1_MS 3000u
#define CP_PROBE_STAGE2_MS 10000u
static uint32_t cp_probe_due(const CpTracked *t, bool observed, uint64_t now) {
    if (!t || !observed || t->removed || t->probe_stage >= 2u || now < t->spawn_tick) return 0;
    uint64_t age = now - t->spawn_tick;
    if (t->probe_stage == 0u && age >= CP_PROBE_STAGE1_MS) return age >= CP_PROBE_STAGE2_MS ? 2u : 1u;
    if (t->probe_stage == 1u && age >= CP_PROBE_STAGE2_MS) return 2u;
    return 0;
}

/* Test candidate index for the next hotkey press (wraps; 0 when the list is empty). */
static uint32_t cp_test_index_wrap(uint32_t index, uint32_t count) { return count ? index % count : 0u; }

/* Lock-free open-addressing key set: inserts happen on the server pump only; reads from any thread. Cleared as a
 * whole between runs (readers seeing a half-cleared table only fall back to the game's own answer). */
static uint32_t cp_keyset_slot(uint32_t key) {
    return (key * 2654435761u) >> 24;   /* top 8 bits -> 0..255 */
}

static bool cp_keyset_insert(volatile LONG keys[CP_KEYSET_SIZE], volatile LONG roles[CP_KEYSET_SIZE],
                             uint32_t key, uint8_t role) {
    if (!key) return false;
    uint32_t h = cp_keyset_slot(key) & (CP_KEYSET_SIZE - 1u);
    for (uint32_t i = 0; i < CP_KEYSET_SIZE; ++i) {
        uint32_t slot = (h + i) & (CP_KEYSET_SIZE - 1u);
        uint32_t cur = (uint32_t)keys[slot];
        if (cur == key) { InterlockedExchange(&roles[slot], role); return true; }
        if (cur == 0) {
            InterlockedExchange(&roles[slot], role);
            InterlockedExchange(&keys[slot], (LONG)key);
            return true;
        }
    }
    return false;
}

static uint8_t cp_keyset_role(const volatile LONG keys[CP_KEYSET_SIZE], const volatile LONG roles[CP_KEYSET_SIZE],
                              uint32_t key) {
    if (!key) return CP_ROLE_NONE;
    uint32_t h = cp_keyset_slot(key) & (CP_KEYSET_SIZE - 1u);
    for (uint32_t i = 0; i < CP_KEYSET_SIZE; ++i) {
        uint32_t slot = (h + i) & (CP_KEYSET_SIZE - 1u);
        uint32_t cur = (uint32_t)keys[slot];
        if (cur == key) return (uint8_t)roles[slot];
        if (cur == 0) return CP_ROLE_NONE;
    }
    return CP_ROLE_NONE;
}

/* Scoped hostility rule (RelQuery 0x253A660 returns 0 Enemy / 1 Neutral / 2 Ally / 3 / 4).
 *   - our hostile actor vs a player-type actor (key 0xA.......)   -> Enemy (both argument orders)
 *   - two of our hostile actors (bandit pack + twisted soldiers)   -> Ally (one warband, no infighting)
 *   - anything else                                                -> the game's own answer (returns -1 here)
 * Bench, test and companion actors are tracked but never forced (they keep vanilla relations); a TEST_HOSTILE
 * actor ([TestSpawn] ForceHostile=1) is forced like a run boss. */
static bool cp_role_forced_hostile(uint8_t role, bool twisted_enabled) {
    return role == CP_ROLE_PACK || role == CP_ROLE_BOSS || role == CP_ROLE_TEST_HOSTILE ||
           (twisted_enabled && role == CP_ROLE_TWISTED);
}

static int cp_hostility_override(uint8_t role_a, uint8_t role_b, uint32_t key_a, uint32_t key_b,
                                 bool twisted_enabled, bool warband_allied) {
    bool hostile_a = cp_role_forced_hostile(role_a, twisted_enabled);
    bool hostile_b = cp_role_forced_hostile(role_b, twisted_enabled);
    if (hostile_a && hostile_b) return warband_allied ? (int)CP_REL_ALLY : -1;
    if (hostile_a && cp_actor_key_is_player(key_b)) return (int)CP_REL_ENEMY;
    if (hostile_b && cp_actor_key_is_player(key_a)) return (int)CP_REL_ENEMY;
    return -1;
}

typedef struct CpRunInputs {
    uint32_t phase;
    uint32_t planned;           /* pack + twisted spawns planned */
    uint32_t attempted;         /* spawn attempts made so far */
    uint32_t purge_tracked;     /* pack + twisted actors tracked */
    uint32_t purge_alive;       /* pack + twisted actors still ALIVE */
    uint32_t boss_tracked;
    uint32_t boss_dead;
    uint32_t boss_alive;
    bool boss_attempted;
    bool reward_attempted;
    bool player_dead;
    bool timed_out;
    uint64_t now;
    uint64_t phase_since;
    uint64_t boss_delay_ms;
} CpRunInputs;

/* Pure transition function of the run state machine (the pump performs the side effects of each phase). */
static uint32_t cp_run_next_phase(const CpRunInputs *in) {
    switch (in->phase) {
    case CP_RUN_SPAWNING:
    case CP_RUN_PURGE:
    case CP_RUN_BOSS_PENDING:
    case CP_RUN_BOSS:
    case CP_RUN_REWARD:
        if (in->player_dead || in->timed_out) return CP_RUN_FAILED;
        break;
    default:
        return in->phase;
    }
    switch (in->phase) {
    case CP_RUN_SPAWNING:
        if (in->attempted < in->planned) return CP_RUN_SPAWNING;
        return in->purge_tracked == 0 ? CP_RUN_FAILED : CP_RUN_PURGE;
    case CP_RUN_PURGE:
        return in->purge_alive == 0 ? CP_RUN_BOSS_PENDING : CP_RUN_PURGE;
    case CP_RUN_BOSS_PENDING:
        if (!in->boss_attempted) return CP_RUN_BOSS_PENDING;
        return in->boss_tracked ? CP_RUN_BOSS : CP_RUN_REWARD;   /* boss refused: still test the payout */
    case CP_RUN_BOSS:
        if (in->boss_dead) return CP_RUN_REWARD;
        return in->boss_alive ? CP_RUN_BOSS : CP_RUN_FAILED;     /* boss despawned without a death */
    case CP_RUN_REWARD:
        return in->reward_attempted ? CP_RUN_COMPLETE : CP_RUN_REWARD;
    default:
        return in->phase;
    }
}

static bool cp_run_phase_active(uint32_t phase) {
    return phase == CP_RUN_SPAWNING || phase == CP_RUN_PURGE || phase == CP_RUN_BOSS_PENDING ||
           phase == CP_RUN_BOSS || phase == CP_RUN_REWARD || phase == CP_RUN_BENCH;
}

/* START argument: field key in the upper bits, profile in the low 4 bits. */
static uint32_t cp_start_arg(uint32_t field_key, uint32_t profile) { return ((field_key & 0xFFFFFu) << 4) | (profile & 0xFu); }
static uint32_t cp_start_arg_field(uint32_t arg) { return (arg >> 4) & 0xFFFFFu; }
static uint32_t cp_start_arg_profile(uint32_t arg) { return arg & 0xFu; }

static bool cp_boss_delay_elapsed(const CpRunInputs *in) {
    return in->now >= in->phase_since && (in->now - in->phase_since) >= in->boss_delay_ms;
}

/* Client mailbox word: low 8 bits command, upper 24 bits argument. */
static LONG cp_mailbox_pack(uint32_t cmd, uint32_t arg) { return (LONG)(((arg & 0xFFFFFFu) << 8) | (cmd & 0xFFu)); }
static uint32_t cp_mailbox_cmd(LONG word) { return (uint32_t)word & 0xFFu; }
static uint32_t cp_mailbox_arg(LONG word) { return ((uint32_t)word >> 8) & 0xFFFFFFu; }

/* ------------------------------------------------------------------ configuration ------------------- */

typedef struct CombatConfig {
    bool enabled;
    bool auto_start_on_enter;
    bool spawn_relative;
    uint32_t pack_count;
    uint32_t pack_size;
    float pack_radius;
    float member_spread;
    float spawn_height;
    uint32_t spawn_interval_ms;
    uint32_t boss_delay_ms;
    float boss_distance;
    uint32_t max_run_seconds;
    uint32_t return_cleanup_timeout_ms;
    uint8_t spawn_kind;
    uint32_t pack_keys[CP_KEY_LIST_MAX];
    uint32_t pack_key_count;
    uint32_t twisted_keys[CP_KEY_LIST_MAX];
    uint32_t twisted_key_count;
    uint32_t twisted_per_pack;
    uint32_t boss_key;
    uint32_t hp_stat_key;
    int32_t boss_max_hp_bonus;      /* VaryStat op 1 flat (display units); 0 = off */
    int32_t boss_max_hp_ppm;        /* VaryStat op 1 modeA=1 (parts per million of max, refill); 0 = off */
    bool hostility_enabled;
    bool warband_allied;
    bool reclaim_enabled;
    uint32_t reclaim_delay_ms;
    uint32_t reward_item_key;
    uint32_t reward_count;
    uint16_t reward_endurance;
    bool reward_direct_on_300;
    uint32_t bench_max_spawns;
    uint32_t test_keys[CP_TEST_SPAWN_MAX];   /* [TestSpawn] Keys (resolved by name: analysis/resolve_keys.py) */
    uint32_t test_key_count;
    char test_names[CP_TEST_SPAWN_MAX][CP_TEST_NAME_LEN];
    uint32_t test_name_count;
    float test_distance;
    bool test_force_hostile;
    bool test_scale_hp;
    uint32_t companion_leave_delay_ms;
    UINT key_run_start;
    UINT key_run_abort;
    UINT key_pool_bench;
    UINT key_test_spawn;
} CombatConfig;

static CombatConfig combat_config = {
    .enabled = true,
    .auto_start_on_enter = true,
    .spawn_relative = true,
    .pack_count = 3,
    .pack_size = 4,
    .pack_radius = 12.0f,
    .member_spread = 2.5f,
    .spawn_height = 0.5f,
    .spawn_interval_ms = 150,
    .boss_delay_ms = 3000,
    .boss_distance = 10.0f,
    .max_run_seconds = 900,
    .return_cleanup_timeout_ms = 1500,
    .spawn_kind = CP_SPAWN_KIND_CHEAT,
    .pack_keys = {0},              /* keys come only from the INI (resolved by name: analysis/resolve_keys.py) */
    .pack_key_count = 0,
    .twisted_keys = {0},
    .twisted_key_count = 0,
    .twisted_per_pack = 2,
    .boss_key = 0,
    .hp_stat_key = 0,
    .boss_max_hp_bonus = 3000,
    .boss_max_hp_ppm = 0,
    .hostility_enabled = true,
    .warband_allied = true,
    .reclaim_enabled = true,
    .reclaim_delay_ms = 4000,
    .reward_item_key = 0,
    .reward_count = 5,
    .reward_endurance = 65535u,
    .reward_direct_on_300 = false,
    .bench_max_spawns = 24,
    .test_key_count = 0,
    .test_name_count = 0,
    .test_distance = 8.0f,
    .test_force_hostile = true,
    .test_scale_hp = false,
    .companion_leave_delay_ms = 1000,
    .key_run_start = '7',
    .key_run_abort = '8',
    .key_pool_bench = '9',
    .key_test_spawn = '0',
};

/* ------------------------------------------------------------------ shared runtime state ------------ */

enum { CP_CCMD_NONE = 0, CP_CCMD_START = 1, CP_CCMD_ABORT = 2, CP_CCMD_BENCH = 3, CP_CCMD_TEST = 4, CP_CCMD_STATUS = 5 };

static volatile LONG combat_mailbox;           /* client -> server command word */
static volatile LONG combat_reset_request;     /* any thread -> server: forget everything (save load, title) */
static volatile LONG combat_server_player_key; /* learned from TrocTrMoveActorReq (3038) on the server thread */
static volatile LONG combat_player_died;       /* NotifyDead saw the player body */
static volatile LONG combat_pump_busy;
static volatile LONG combat_hostility_active;  /* RelQuery early-out */
static volatile LONG combat_twisted_active;    /* RelQuery: twisted soldiers count as hostile */
static volatile LONG combat_keyset_keys[CP_KEYSET_SIZE];
static volatile LONG combat_keyset_roles[CP_KEYSET_SIZE];
static volatile LONG combat_death_ring[CP_DEATH_RING_SIZE];
static volatile LONG combat_death_head;
static LONG combat_death_tail;                 /* server pump only */

/* Published by the server pump for the client thread, overlay and save block. */
typedef struct CombatPublished {
    volatile LONG phase;
    volatile LONG profile;
    volatile LONG planned;
    volatile LONG spawned;
    volatile LONG kills;
    volatile LONG alive;           /* every tracked role, ALIVE */
    volatile LONG gone;
    volatile LONG boss_state;      /* 0 none, 1 alive, 2 dead, 3 gone, 4 refused */
    volatile LONG reward_state;    /* 0 none, 1 paid, 2 refused */
    volatile LONG last_error;
    volatile LONG untracked_spawn; /* a spawn may have created an actor we could not identify */
    volatile LONG run_serial;
    volatile LONG test_alive;      /* TEST / TEST_HOSTILE actors ALIVE */
} CombatPublished;
static CombatPublished combat_pub;

typedef struct CombatDiagnostics {
    volatile LONG exec_calls;
    volatile LONG exec_from_349;
    volatile LONG pump_runs;
    volatile LONG move_calls;
    volatile LONG apply_calls;
    volatile LONG error_lookups;
    volatile LONG notify_dead_calls;
    volatile LONG notify_dead_tracked;
    volatile LONG death_ring_overflow;
    volatile LONG relquery_calls;
    volatile LONG relquery_overrides;
    volatile LONG handler_calls;
    volatile LONG handler_refusals;
    volatile LONG companions_seen;       /* extra actors a spawn request applied (tracked as COMPANION) */
    volatile LONG companions_with_parent;/* gone on their own by the time the companion rule looked */
    volatile LONG companions_sent;       /* RequestLeave accepted after the parent was gone */
    volatile LONG companions_refused;    /* outlived the parent and are not a cheat-spawned normal actor */
} CombatDiagnostics;
static CombatDiagnostics combat_diag;

/* Server-pump-owned run state. */
typedef struct CombatRun {
    uint32_t phase;
    uint32_t profile;
    uint32_t field_key;
    uint64_t started;
    uint64_t phase_since;
    uint32_t planned;
    uint32_t attempted;
    uint32_t spawn_failures;
    uint32_t kills;
    uint32_t gone;
    uint32_t boss_key;
    bool boss_attempted;
    bool reward_attempted;
    uint32_t bench_attempted;
    uint64_t next_spawn_tick;
    uint64_t next_poll_tick;
    uint32_t last_error;
} CombatRun;
static CombatRun combat_run;
static CpTrackSet combat_track;

static ExecQueuedEventFn orig_exec_queued_event;
static TrocSlot2Fn orig_move_actor_req;
static DescApplyFn orig_desc_apply;
static ErrorLookupFn orig_error_lookup;
static NotifyDeadFn orig_notify_dead;
static RelQueryFn orig_rel_query;

static _Thread_local int t_in_combat_pump;
static _Thread_local int t_capture;
static _Thread_local uint32_t t_capture_lo, t_capture_hi;   /* worker RVA range for Error.Lookup capture */
static _Thread_local uint32_t t_captured_key;
static _Thread_local uint32_t t_captured_count;
static _Thread_local uint32_t t_worker_errors[4];
static _Thread_local uint32_t t_worker_error_count;
static _Thread_local uint32_t t_other_lookups;
static _Thread_local uint32_t t_captured_keys[4];
static _Thread_local uint8_t t_captured_normal[4];
static _Thread_local uint8_t t_captured_is_normal;

static volatile LONG combat_reclaim_gate_ok = 1;    /* soft gates RequestLeave.Body/StateGuard (.sxdata) */
static volatile LONG combat_move_logs, combat_relquery_logs, combat_dead_logs;

typedef uint32_t *(*RequestLeaveFn)(void *actor, uint32_t *result, uint8_t reason, uint32_t arg);

/* ------------------------------------------------------------------ server-thread helpers ------------ */

static bool tls_realm_is_server(void) {
    void **tls = (void **)__readgsqword(0x58);
    if (!tls || !tls[0]) return false;
    return ((const uint8_t *)tls[0])[OFF_TLS_REALM_SERVER] != 0;
}

/* RTTI class name of a polymorphic object (".?AVName@pa@@"), or NULL. Diagnostic use only. */
static const char *cp_rtti_name(const void *object) {
    const uint8_t *vtable = (const uint8_t *)read_ptr(object);
    if (!vtable || rva_of(vtable) == 0xFFFFFFFFu) return NULL;
    const uint8_t *col = (const uint8_t *)read_ptr(vtable - 8);
    if (!col || rva_of(col) == 0xFFFFFFFFu || !cp_readable(col, 24)) return NULL;
    uint32_t signature, td;
    memcpy(&signature, col, 4);
    memcpy(&td, col + 12, 4);
    if (signature != 1 || td >= image_size) return NULL;
    const char *name = (const char *)(image + td + 0x10);
    return cp_readable(name, 8) && name[0] == '.' && name[1] == '?' ? name : NULL;
}

/* Server realm actor manager, or NULL while the world is not there. 0x1A2C5B0 dereferences it unchecked. */
static uint8_t *combat_server_actor_manager(void) {
    const uint8_t *ctx = (const uint8_t *)read_ptr(image + CP_RVA_RealmContext_Server);
    if (!ctx) return NULL;
    uint8_t *mgr = (uint8_t *)read_ptr(ctx + OFF_REALM_ACTOR_MGR);
    if (!mgr || read_ptr(mgr) != image + CP_RVA_ServerActorManager_vtable) return NULL;
    return mgr;
}

static bool combat_world_ready(void) {
    return loading_is_complete() && combat_server_actor_manager() != NULL;
}

static uint32_t combat_actor_key(const uint8_t *actor) {
    uint32_t key = 0;
    if (actor && cp_readable(actor + OFF_ACTOR_KEY, 4)) memcpy(&key, actor + OFF_ACTOR_KEY, 4);
    return key;
}

static const uint8_t *combat_status_of(const uint8_t *actor) {
    const uint8_t *comps = actor ? (const uint8_t *)read_ptr(actor + OFF_ACTOR_COMPONENTS) : NULL;
    const uint8_t *status = comps ? (const uint8_t *)read_ptr(comps + OFF_COMP_STATUS_OR_INST) : NULL;
    return (status && cp_readable(status, OFF_STATUS_DESPAWN_DIST + 4u)) ? status : NULL;
}

/* [actor+0x88]+1 == 1: player-controlled body (worker 0x3097003, NotifyDead 0x2D55440). */
static bool combat_is_player_body(const uint8_t *actor) {
    const uint8_t *kind = actor ? (const uint8_t *)read_ptr(actor + OFF_ACTOR_KIND_INFO) : NULL;
    return kind && cp_readable(kind + 1, 1) && kind[1] == 1;
}

/* Kill / VaryStat / spawn workers dereference sender[+0xA0][+0x68][+0x130] with no null check: verify the chain. */
static bool combat_sender_admin_chain_ok(const uint8_t *body) {
    const uint8_t *user = (const uint8_t *)read_ptr(body + OFF_ACTOR_USER_ACTOR);
    const uint8_t *comps = user ? (const uint8_t *)read_ptr(user + OFF_ACTOR_COMPONENTS) : NULL;
    const uint8_t *admin = comps ? (const uint8_t *)read_ptr(comps + OFF_OWNER_COMP_HIDDEN) : NULL;  /* comps+0x130 */
    return admin && read_ptr(admin) != NULL;
}

static bool combat_server_world_pos(uint32_t key, float out[3]) {
    if (!key || !tls_realm_is_server() || !combat_server_actor_manager()) return false;
    CpRefRequest req = {key, {1.0f, 1.0f, 1.0f}, {0.0f, 0.0f, 0.0f, 1.0f}, {0.0f, 0.0f, 0.0f}, 1, {0}};
    _Alignas(16) uint8_t snap[0x80];
    _Alignas(16) uint8_t world[0x40];
    memset(snap, 0, sizeof(snap));
    memset(world, 0, sizeof(world));
    uint32_t err = 0xFFFFFFFFu;
    game_xform_from_packet(&err, &req, snap);
    if (err != 0) return false;
    game_transform_get(snap, world);
    memcpy(out, world + 0x1C, 12);
    return isfinite(out[0]) && isfinite(out[1]) && isfinite(out[2]);
}

static const char *combat_error_label(uint32_t code) {
    static const struct { uint32_t rva; const char *label; } known[] = {
        {CP_RVA_ErrNo_TrocParse, "TrocParse"},
        {CP_RVA_ErrNo_BadArgument, "BadArgument"},
        {CP_RVA_ErrNo_StatTargetMissing, "StatTargetMissing"},
        {CP_RVA_ErrNo_AdminGate, "AdminGate"},
        {CP_RVA_ErrNo_NoInventoryHolder, "NoInventoryHolder"},
        {CP_RVA_ErrNo_BadEnchant, "BadEnchant"},
        {CP_RVA_ErrNo_TooManySockets, "TooManySockets"},
        {CP_RVA_ErrNo_LeaveRefused, "LeaveRefused"},
    };
    if (code == 0) return "OK";
    for (size_t i = 0; i < CP_COUNT(known); ++i)
        if (read_u32_global(known[i].rva) == code) return known[i].label;
    return "unlabelled";
}

static void combat_log_actor(const char *label, const uint8_t *actor) {
    const uint8_t *status = combat_status_of(actor);
    uint32_t key = combat_actor_key(actor), e = 0, parent = 0, flag94 = 0;
    uint16_t state = 0;
    uint8_t reason = 0xFF, dead = 0xFF;
    float despawn = -1.0f;
    if (status) {
        reason = status[OFF_STATUS_SPAWN_REASON];
        dead = status[OFF_STATUS_DEAD_FLAG];
        memcpy(&e, status + OFF_STATUS_PAYLOAD_E, 4);
        memcpy(&despawn, status + OFF_STATUS_DESPAWN_DIST, 4);
    }
    if (actor && cp_readable(actor, 0xB0)) {
        memcpy(&state, actor + OFF_ACTOR_STATE_WORD, 2);
        memcpy(&parent, actor + OFF_ACTOR_PARENT_KEY, 4);
        memcpy(&flag94, actor + OFF_ACTOR_FLAG94, 4);
    }
    const char *name = cp_rtti_name(actor);
    log_message("%s: %s key=0x%08X reason(D)=0x%02X E=%u despawnDist=%.1f dead=%u state=0x%04X parentKey=0x%08X +0x94=%u",
                label, name ? name : "?", key, reason, e, (double)despawn, (unsigned)dead, (unsigned)state, parent, flag94);
}

/* Diagnostic: the player's child-actor pool (Trinity 2.03 layout; RTTI-checked, never written). */
static bool combat_child_pool(const uint8_t *body, uint32_t *out_used, uint32_t *out_cap) {
    *out_used = 0;
    *out_cap = 0;
    const uint8_t *user = (const uint8_t *)read_ptr(body + OFF_ACTOR_USER_ACTOR);
    const char *user_name = user ? cp_rtti_name(user) : NULL;
    if (!user_name || !strstr(user_name, "ServerUserActor")) return false;
    const uint8_t *comps = (const uint8_t *)read_ptr(user + OFF_ACTOR_COMPONENTS);
    const uint8_t *pool = comps ? (const uint8_t *)read_ptr(comps + OFF_USER_COMP_CHILDREN) : NULL;
    const char *pool_name = pool ? cp_rtti_name(pool) : NULL;
    if (!pool_name || !strstr(pool_name, "CommonChildContainerActorComponent") || read_ptr(pool + OFF_CHILD_OWNER) != user)
        return false;
    uint32_t cap = 0;
    memcpy(&cap, pool + OFF_CHILD_CAPACITY, 4);
    const uint8_t *slots = (const uint8_t *)read_ptr(pool + OFF_CHILD_SLOTS);
    if (!slots || cap == 0 || cap > 0x1000u || !cp_readable(slots, (size_t)cap * 0x10u)) return false;
    uint32_t used = 0;
    for (uint32_t i = 0; i < cap; ++i) used += slots[0x10u * i + 8u] != 0;
    *out_used = used;
    *out_cap = cap;
    return true;
}

/* ------------------------------------------------------------------ Troc handler calls --------------- */

typedef struct CpTrocHandler {
    const char *name;
    uint32_t object_rva;
    uint32_t vtable_rva;
    uint32_t slot2_rva;
    uint32_t worker_rva;
    uint32_t worker_size;
} CpTrocHandler;

static const CpTrocHandler cp_troc_spawn = {
    "SpawnCharacterCheat", CP_RVA_SpawnCheatHandler_Object, CP_RVA_SpawnCheatHandler_vtable,
    CP_RVA_TrocTrSpawnCharacterCheatReq_Slot2, CP_RVA_SpawnCharacterCheat_Worker, CP_SIZE_SpawnCharacterCheat_Worker};
static const CpTrocHandler cp_troc_kill = {
    "KillCheat", CP_RVA_KillCheatHandler_Object, CP_RVA_KillCheatHandler_vtable,
    CP_RVA_TrocTrKillCheatReq_Slot2, CP_RVA_KillCheat_Worker, CP_SIZE_KillCheat_Worker};
static const CpTrocHandler cp_troc_varystat = {
    "VaryStatCheat", CP_RVA_VaryStatCheatHandler_Object, CP_RVA_VaryStatCheatHandler_vtable,
    CP_RVA_TrocTrVaryStatCheatReq_Slot2, CP_RVA_VaryStatCheat_Worker, CP_SIZE_VaryStatCheat_Worker};
static const CpTrocHandler cp_troc_item_ground = {
    "SpawnItemToGroundByCheat", CP_RVA_ItemGroundHandler_Object, CP_RVA_ItemGroundHandler_vtable,
    CP_RVA_TrocTrSpawnItemToGroundByCheatReq_Slot2, CP_RVA_SpawnItemToGround_Worker, CP_SIZE_SpawnItemToGround_Worker};
static const CpTrocHandler cp_troc_create_item = {
    "CreateItemFromTrItemValueCheat", CP_RVA_CreateItemHandler_Object, CP_RVA_CreateItemHandler_vtable,
    CP_RVA_TrocTrCreateItemFromTrItemValueCheatReq_Slot2, CP_RVA_CreateItemFromTrItemValue_Worker,
    CP_SIZE_CreateItemFromTrItemValue_Worker};

typedef struct CpTrocResult {
    bool sent;
    uint32_t err;
    uint32_t refusals;          /* Error.Lookup calls returning into the worker = refusal replies */
    uint32_t refusal_code;
    uint32_t other_lookups;
    uint32_t applied_key;
    uint32_t applied_count;
} CpTrocResult;

static bool combat_refused(const CpTrocResult *r) { return !r->sent || r->err != 0 || r->refusals != 0; }

static bool combat_call_troc(const CpTrocHandler *h, uint8_t *sender, const uint8_t *payload, uint16_t len,
                             CpTrocResult *res) {
    memset(res, 0, sizeof(*res));
    uint8_t *handler = image + h->object_rva;
    if (!cp_readable(handler, 0x28) || read_ptr(handler) != image + h->vtable_rva) {
        log_message("%s: handler object not initialised (vtable mismatch); nothing sent.", h->name);
        return false;
    }
    uint16_t msg_id = 0;
    memcpy(&msg_id, handler + OFF_TROC_HANDLER_MSG_ID, 2);
    if (handler[OFF_TROC_HANDLER_DISABLED] || msg_id == 0) {
        log_message("%s: the game has disabled this request (disabled=%u msg=0x%04X); nothing sent.",
                    h->name, (unsigned)handler[OFF_TROC_HANDLER_DISABLED], (unsigned)msg_id);
        return false;
    }
    if (!sender || !combat_sender_admin_chain_ok(sender)) {
        log_message("%s: sender is not a player body with a user actor/admin component; nothing sent.", h->name);
        return false;
    }
    uint8_t bytes[CP_TROC_HEADER_SIZE + CP_TROC_MAX_PAYLOAD];
    _Alignas(16) uint8_t packet[CP_TROC_PACKET_SIZE];
    uint16_t total = cp_build_troc_message(bytes, sizeof(bytes), msg_id, payload, len);
    if (!total) return false;
    cp_build_troc_packet(packet, sender, bytes, total);

    t_capture = 1;
    t_capture_lo = h->worker_rva;
    t_capture_hi = h->worker_rva + h->worker_size;
    t_captured_key = 0;
    t_captured_count = 0;
    t_worker_error_count = 0;
    t_other_lookups = 0;
    memset(t_worker_errors, 0, sizeof(t_worker_errors));
    memset(t_captured_keys, 0, sizeof(t_captured_keys));
    memset(t_captured_normal, 0, sizeof(t_captured_normal));
    t_captured_is_normal = 0;
    uint32_t err = 0;
    TrocSlot2Fn slot2 = (TrocSlot2Fn)(image + h->slot2_rva);
    slot2(handler, &err, packet);
    t_capture = 0;

    res->sent = true;
    res->err = err;
    res->refusals = t_worker_error_count;
    res->refusal_code = t_worker_error_count ? t_worker_errors[0] : 0;
    res->other_lookups = t_other_lookups;
    res->applied_key = t_captured_key;
    res->applied_count = t_captured_count;
    InterlockedIncrement(&combat_diag.handler_calls);
    if (combat_refused(res)) {
        InterlockedIncrement(&combat_diag.handler_refusals);
        uint32_t code = err ? err : res->refusal_code;
        InterlockedExchange(&combat_pub.last_error, (LONG)code);
        combat_run.last_error = code;
    }
    return true;
}

/* Lease the player body on the server realm (sender of every request). Prefers the key learned from
 * TrocTrMoveActorReq; falls back to the client player key when it resolves to a player body on the server. */
static uint8_t *combat_lease_player_body(CpSelfScope *scope, uint32_t *out_key) {
    *out_key = 0;
    uint32_t key = (uint32_t)InterlockedCompareExchange(&combat_server_player_key, 0, 0);
    uint8_t *body = key ? lease_realm_actor(key, scope) : NULL;
    if (body && combat_is_player_body(body)) {
        *out_key = key;
        return body;
    }
    release_self_player(scope);
    uint32_t client_key = (uint32_t)InterlockedCompareExchange(&last_player_key, 0, 0);
    if (!client_key || client_key == key) return NULL;
    body = lease_realm_actor(client_key, scope);
    if (body && combat_is_player_body(body)) {
        InterlockedExchange(&combat_server_player_key, (LONG)client_key);
        log_message("Combat: adopted client player key 0x%08X as the server player body (TrocTrMoveActorReq not seen yet).",
                    client_key);
        *out_key = client_key;
        return body;
    }
    release_self_player(scope);
    return NULL;
}

static void combat_publish(void) {
    uint32_t alive = 0, gone = 0, test_alive = 0;
    for (uint32_t i = 0; i < combat_track.count; ++i) {
        const CpTracked *t = &combat_track.e[i];
        bool live = t->state == CP_TRACK_ALIVE && !t->removed;
        if (live && t->role != CP_ROLE_COMPANION) ++alive;   /* companions follow their parent */
        if (live && (CP_ROLES_TEST & CP_ROLE_BIT(t->role))) ++test_alive;
        if (t->state == CP_TRACK_GONE && t->role != CP_ROLE_COMPANION) ++gone;
    }
    InterlockedExchange(&combat_pub.test_alive, (LONG)test_alive);
    uint32_t boss_state = 0;
    if (combat_run.boss_key) {
        const CpTracked *b = cp_track_find(&combat_track, combat_run.boss_key);
        boss_state = !b ? 0u : b->state == CP_TRACK_ALIVE ? 1u : b->state == CP_TRACK_DEAD ? 2u : 3u;
    } else if (combat_run.boss_attempted) {
        boss_state = 4;
    }
    InterlockedExchange(&combat_pub.phase, (LONG)combat_run.phase);
    InterlockedExchange(&combat_pub.profile, (LONG)combat_run.profile);
    InterlockedExchange(&combat_pub.planned, (LONG)combat_run.planned);
    InterlockedExchange(&combat_pub.spawned, (LONG)cp_track_count(&combat_track, CP_ROLES_PURGE, CP_TRACK_FREE));
    InterlockedExchange(&combat_pub.kills, (LONG)combat_run.kills);
    InterlockedExchange(&combat_pub.alive, (LONG)alive);
    InterlockedExchange(&combat_pub.gone, (LONG)gone);
    InterlockedExchange(&combat_pub.boss_state, (LONG)boss_state);
}

static void combat_keyset_clear(void) {
    InterlockedExchange(&combat_hostility_active, 0);
    InterlockedExchange(&combat_twisted_active, 0);
    for (uint32_t i = 0; i < CP_KEYSET_SIZE; ++i) {
        InterlockedExchange(&combat_keyset_keys[i], 0);
        InterlockedExchange(&combat_keyset_roles[i], 0);
    }
}

/* Forget everything without calling the game (save load, title, world gone). */
static void combat_reset_state(const char *why) {
    if (combat_run.phase != CP_RUN_IDLE || combat_track.count)
        log_message("Combat: state reset (%s): phase=%s tracked=%u kills=%u.", why, cp_run_phase_name(combat_run.phase),
                    combat_track.count, combat_run.kills);
    combat_keyset_clear();
    memset(&combat_run, 0, sizeof(combat_run));
    memset(&combat_track, 0, sizeof(combat_track));
    InterlockedExchange(&combat_player_died, 0);
    InterlockedExchange(&combat_pub.untracked_spawn, 0);
    InterlockedExchange(&combat_pub.reward_state, 0);
    InterlockedExchange(&combat_pub.last_error, 0);
    combat_publish();
}

/* ------------------------------------------------------------------ spawn harness diagnostics ------- */

static const char *cp_relation_name(uint32_t rel) {
    switch (rel) {
    case 0: return "Enemy";
    case 1: return "Neutral";
    case 2: return "Ally";
    default: return "other";
    }
}

static volatile LONG combat_companion_logs;

/* Harness: the game's own relation between the player body and a spawned actor (both orders), next to what the
 * scoped override makes of it. Server thread, actors leased; RelQuery is a pure query (called by AI every frame). */
static void combat_log_relation(const char *tag, const uint8_t *actor, uint32_t key) {
    if (!orig_rel_query || !actor) return;
    CpSelfScope scope;
    uint32_t pkey = 0;
    uint8_t *body = combat_lease_player_body(&scope, &pkey);
    if (body) {
        uint32_t to_actor = orig_rel_query(body, (void *)actor, 0, NULL) & 0xFFu;
        uint32_t to_player = orig_rel_query((void *)actor, body, 0, NULL) & 0xFFu;
        uint8_t role = cp_keyset_role(combat_keyset_keys, combat_keyset_roles, key);
        int forced = cp_hostility_override(role, CP_ROLE_NONE, key, pkey, combat_twisted_active != 0,
                                           combat_config.warband_allied);
        log_message("%s: relation (vanilla) player->actor=%u %s, actor->player=%u %s; scoped override=%s%s.", tag,
                    to_actor, cp_relation_name(to_actor), to_player, cp_relation_name(to_player),
                    forced < 0 ? "none" : cp_relation_name((uint32_t)forced),
                    (forced >= 0 && !combat_hostility_active) ? " (inactive: [Hostility] Enabled=0)" : "");
    }
    release_self_player(&scope);
}

/* Every extra actor the spawn request applied besides the primary one becomes a COMPANION of it. */
static void combat_track_companions(uint32_t primary, uint32_t char_key, uint8_t pack, const uint32_t *keys,
                                    uint32_t n, const float *player_pos, uint64_t now, const char *tag, bool detail) {
    for (uint32_t i = 0; i < n; ++i) {
        uint32_t k = keys[i];
        if (!k || k == primary) continue;
        InterlockedIncrement(&combat_diag.companions_seen);
        bool verbose = detail || InterlockedIncrement(&combat_companion_logs) <= 6;
        CpSelfScope scope;
        uint8_t *actor = lease_realm_actor(k, &scope);
        if (!actor) {
            release_self_player(&scope);
            if (verbose) log_message("%s: companion apply #%u key=0x%08X of 0x%08X does not resolve (gone already).",
                                     tag, i, k, primary);
            continue;
        }
        CpTracked *t = cp_track_add(&combat_track, k, char_key, CP_ROLE_COMPANION, pack, now);
        if (t) {
            const uint8_t *status = combat_status_of(actor);
            t->dead_flag0 = status ? status[OFF_STATUS_DEAD_FLAG] : 1u;
            t->parent_key = primary;
            float at[3];
            if (combat_server_world_pos(k, at)) {
                memcpy(t->spawn_pos, at, sizeof(at));
                t->have_spawn_pos = 1;
            }
            cp_keyset_insert(combat_keyset_keys, combat_keyset_roles, k, CP_ROLE_COMPANION);  /* NotifyDead visibility */
        }
        if (verbose) {
            float d = -1.0f;
            if (t && t->have_spawn_pos && player_pos) {
                float dx = t->spawn_pos[0] - player_pos[0], dy = t->spawn_pos[1] - player_pos[1];
                float dz = t->spawn_pos[2] - player_pos[2];
                d = sqrtf(dx * dx + dy * dy + dz * dz);
            }
            log_message("%s: companion apply #%u key=0x%08X of 0x%08X%s, %.2fm from player.", tag, i, k, primary,
                        t ? "" : " (track set FULL, not tracked)", (double)d);
            combat_log_actor(tag, actor);
            if (detail) combat_log_relation(tag, actor, k);
        }
        release_self_player(&scope);
    }
}

/* Harness follow-up for a living test actor (or a test actor's companion): did it move, how far is the player. */
static void combat_probe_report(CpTracked *t, uint32_t stage, const uint8_t *actor, uint64_t now) {
    float at[3] = {0.0f, 0.0f, 0.0f}, player[3] = {0.0f, 0.0f, 0.0f};
    bool have_at = combat_server_world_pos(t->key, at);
    uint32_t pkey = (uint32_t)InterlockedCompareExchange(&combat_server_player_key, 0, 0);
    bool have_player = pkey && combat_server_world_pos(pkey, player);
    float moved = -1.0f, dist = -1.0f;
    if (have_at && t->have_spawn_pos) {
        float dx = at[0] - t->spawn_pos[0], dy = at[1] - t->spawn_pos[1], dz = at[2] - t->spawn_pos[2];
        moved = sqrtf(dx * dx + dy * dy + dz * dz);
    }
    if (have_at && have_player) {
        float dx = at[0] - player[0], dy = at[1] - player[1], dz = at[2] - player[2];
        dist = sqrtf(dx * dx + dy * dy + dz * dz);
    }
    uint16_t state = 0;
    if (cp_readable(actor, 0x60)) memcpy(&state, actor + OFF_ACTOR_STATE_WORD, 2);
    const uint8_t *status = combat_status_of(actor);
    log_message("Harness +%.0fs: key=0x%08X char=%u role=%s%s moved=%.2fm since spawn, %.2fm from player, state=0x%04X "
                "dead=%u track=%u.", (double)(now - t->spawn_tick) / 1000.0, t->key, t->char_key, cp_role_name(t->role),
                t->role == CP_ROLE_COMPANION ? " (companion)" : "", (double)moved, (double)dist, (unsigned)state,
                status ? (unsigned)status[OFF_STATUS_DEAD_FLAG] : 0xFFu, (unsigned)t->state);
    t->probe_stage = (uint8_t)stage;
}

/* Test roles, and companions whose parent is a test role, get the harness follow-up reports. */
static bool combat_probe_observed(const CpTracked *t) {
    if (CP_ROLES_TEST & CP_ROLE_BIT(t->role)) return true;
    if (t->role != CP_ROLE_COMPANION) return false;
    const CpTracked *parent = cp_track_find(&combat_track, t->parent_key);
    return parent && (CP_ROLES_TEST & CP_ROLE_BIT(parent->role));
}

/* ------------------------------------------------------------------ spawn / kill / reclaim ----------- */

static uint32_t combat_spawn_one(uint32_t char_key, const float offset[3], uint8_t role, uint8_t pack,
                                 uint64_t now, const char *tag) {
    CpSelfScope scope;
    uint32_t pkey = 0;
    uint8_t *body = combat_lease_player_body(&scope, &pkey);
    if (!body) {
        release_self_player(&scope);
        log_message("%s: no server player body yet (move the character once); spawn skipped.", tag);
        return 0;
    }
    float player_pos[3] = {0.0f, 0.0f, 0.0f}, pos[3];
    bool have_player_pos = combat_server_world_pos(pkey, player_pos);
    uint32_t ref_key = 0;
    if (combat_config.spawn_relative) {
        ref_key = pkey;
        memcpy(pos, offset, sizeof(pos));
    } else {
        if (!have_player_pos) {
            release_self_player(&scope);
            log_message("%s: player world position unavailable; absolute spawn skipped.", tag);
            return 0;
        }
        for (int i = 0; i < 3; ++i) pos[i] = player_pos[i] + offset[i];
    }
    const float rot[4] = {0.0f, 0.0f, 0.0f, 1.0f};
    const float scale[3] = {1.0f, 1.0f, 1.0f};
    uint8_t payload[CP_SPAWN_PAYLOAD_SIZE];
    cp_build_spawn_payload(payload, char_key, ref_key, pos, rot, scale, combat_config.spawn_kind, 0);
    CpTrocResult res;
    bool sent = combat_call_troc(&cp_troc_spawn, body, payload, CP_SPAWN_PAYLOAD_SIZE, &res);
    release_self_player(&scope);
    if (!sent) return 0;
    /* Copy the thread-local apply capture before anything else can call a handler. */
    uint32_t applied_keys[4];
    memcpy(applied_keys, t_captured_keys, sizeof(applied_keys));
    uint32_t applied_listed = res.applied_count < 4u ? res.applied_count : 4u;
    bool detail = (CP_ROLES_TEST & CP_ROLE_BIT(role)) != 0;   /* harness spawns log every applied actor */

    uint32_t key = res.applied_key;
    CpSelfScope spawned_scope;
    memset(&spawned_scope, 0, sizeof(spawned_scope));
    uint8_t *spawned = key ? lease_realm_actor(key, &spawned_scope) : NULL;
    if (spawned) {
        CpTracked *t = cp_track_add(&combat_track, key, char_key, role, pack, now);
        const uint8_t *status = combat_status_of(spawned);
        if (t) t->dead_flag0 = status ? status[OFF_STATUS_DEAD_FLAG] : 1u;
        cp_keyset_insert(combat_keyset_keys, combat_keyset_roles, key, role);
        float at[3] = {0.0f, 0.0f, 0.0f};
        bool have_at = combat_server_world_pos(key, at);
        if (t && have_at) {
            memcpy(t->spawn_pos, at, sizeof(at));
            t->have_spawn_pos = 1;
        }
        float dx = at[0] - player_pos[0], dy = at[1] - player_pos[1], dz = at[2] - player_pos[2];
        log_message("%s: char=%u role=%s pack=%u -> key=0x%08X%s at %s(%.2f, %.2f, %.2f) %.2fm from player "
                    "(B=0x%08X off=(%.1f, %.1f, %.1f) applied=%u).",
                    tag, char_key, cp_role_name(role), (unsigned)pack, key, t ? "" : " (track set FULL)",
                    have_at ? "" : "n/a ", (double)at[0], (double)at[1], (double)at[2],
                    (have_at && have_player_pos) ? (double)sqrtf(dx * dx + dy * dy + dz * dz) : -1.0,
                    ref_key, (double)pos[0], (double)pos[1], (double)pos[2], res.applied_count);
        if (detail || combat_track.count <= 2 || role == CP_ROLE_BOSS) combat_log_actor(tag, spawned);
        if (detail) combat_log_relation(tag, spawned, key);
        combat_track_companions(key, char_key, pack, applied_keys, applied_listed, have_player_pos ? player_pos : NULL,
                                now, tag, detail);
    } else if (key) {
        InterlockedExchange(&combat_pub.untracked_spawn, 1);
        log_message("%s: char=%u applied key 0x%08X does not resolve (creation rolled back?); not tracked.", tag, char_key, key);
    } else if (!combat_refused(&res)) {
        InterlockedExchange(&combat_pub.untracked_spawn, 1);
        log_message("%s: char=%u handler OK but no actor passed the apply step (untracked spawn possible).", tag, char_key);
    } else {
        log_message("%s: char=%u REFUSED err=0x%08X (%s) workerRefusals=%u code=0x%08X (%s).", tag, char_key,
                    res.err, combat_error_label(res.err), res.refusals, res.refusal_code,
                    combat_error_label(res.refusal_code));
    }
    if (res.applied_count > 1 || res.other_lookups)
        log_message("%s: apply calls=%u keys={0x%08X,0x%08X,0x%08X,0x%08X} otherErrorLookups=%u.", tag, res.applied_count,
                    t_captured_keys[0], t_captured_keys[1], t_captured_keys[2], t_captured_keys[3], res.other_lookups);
    release_self_player(&spawned_scope);
    return spawned ? key : 0;
}

static bool combat_kill_actor(uint32_t key, const char *why) {
    CpSelfScope scope;
    uint32_t pkey = 0;
    uint8_t *body = combat_lease_player_body(&scope, &pkey);
    if (!body || key == pkey) {
        release_self_player(&scope);
        return false;
    }
    uint8_t payload[CP_KILL_PAYLOAD_SIZE];
    cp_build_kill_payload(payload, key);
    CpTrocResult res;
    bool sent = combat_call_troc(&cp_troc_kill, body, payload, CP_KILL_PAYLOAD_SIZE, &res);
    release_self_player(&scope);
    log_message("Kill (%s): key=0x%08X sent=%u err=0x%08X refusals=%u code=0x%08X (%s).", why, key, sent ? 1u : 0u,
                res.err, res.refusals, res.refusal_code, combat_error_label(res.refusal_code));
    return sent && !combat_refused(&res);
}

/* Reclaim = Actor::RequestLeave(actor, &res, 0x19, [0x737BC68]), exactly the engine's cheat-cleanup despawn
 * (0x3090000). Only for our cheat-spawned ServerNormalInGameActor (spawn reason 0x21), never the player. */
static bool combat_reclaim_leased(uint8_t *actor, uint32_t key, const char *why) {
    if (!combat_config.reclaim_enabled || !InterlockedCompareExchange(&combat_reclaim_gate_ok, 0, 0)) return false;
    uint32_t pkey = (uint32_t)InterlockedCompareExchange(&combat_server_player_key, 0, 0);
    if (!actor || key == pkey || combat_is_player_body(actor) ||
        read_ptr(actor) != image + CP_RVA_ServerNormalInGameActor_vtable) {
        log_message("Reclaim (%s): key=0x%08X refused (not a cheat-spawned ServerNormalInGameActor).", why, key);
        return false;
    }
    const uint8_t *status = combat_status_of(actor);
    if (!status || status[OFF_STATUS_SPAWN_REASON] != CP_SPAWN_REASON_CHEAT) {
        log_message("Reclaim (%s): key=0x%08X refused (spawn reason 0x%02X, want 0x21).", why, key,
                    status ? (unsigned)status[OFF_STATUS_SPAWN_REASON] : 0xFFu);
        return false;
    }
    uint16_t state = 0;
    memcpy(&state, actor + OFF_ACTOR_STATE_WORD, 2);
    if (state == CP_ACTOR_STATE_LEAVING || state == CP_ACTOR_STATE_LEFT) return true;
    uint32_t result = 0;
    uint32_t arg = read_u32_global(CP_RVA_RequestLeave_CheatDespawnArg);
    RequestLeaveFn leave = (RequestLeaveFn)(image + CP_RVA_Actor_RequestLeaveStub);
    leave(actor, &result, CP_LEAVE_REASON_CHEAT, arg);
    uint16_t after = 0;
    memcpy(&after, actor + OFF_ACTOR_STATE_WORD, 2);
    log_message("Reclaim (%s): RequestLeave key=0x%08X reason=0x19 arg=0x%08X -> res=0x%08X (%s) state 0x%04X -> 0x%04X.",
                why, key, arg, result, combat_error_label(result), (unsigned)state, (unsigned)after);
    return result == 0;
}

static bool combat_reclaim_key(uint32_t key, const char *why) {
    CpSelfScope scope;
    uint8_t *actor = lease_realm_actor(key, &scope);
    bool ok = actor ? combat_reclaim_leased(actor, key, why) : true;   /* already gone counts as reclaimed */
    release_self_player(&scope);
    return ok;
}

/* ------------------------------------------------------------------ boss + reward -------------------- */

static bool combat_vary_stat(uint32_t key, uint8_t op, int32_t amount, uint8_t mode_a, uint8_t mode_b) {
    CpSelfScope scope;
    uint32_t pkey = 0;
    uint8_t *body = combat_lease_player_body(&scope, &pkey);
    if (!body) {
        release_self_player(&scope);
        return false;
    }
    uint8_t payload[CP_VARYSTAT_PAYLOAD_SIZE];
    cp_build_varystat_payload(payload, key, combat_config.hp_stat_key, op, amount, mode_a, mode_b);
    CpTrocResult res;
    bool sent = combat_call_troc(&cp_troc_varystat, body, payload, CP_VARYSTAT_PAYLOAD_SIZE, &res);
    release_self_player(&scope);
    log_message("Boss VaryStat: key=0x%08X stat=%u op=%u amount=%d modeA=%u modeB=%u -> sent=%u err=0x%08X refusals=%u (%s).",
                key, combat_config.hp_stat_key, (unsigned)op, amount, (unsigned)mode_a, (unsigned)mode_b,
                sent ? 1u : 0u, res.err, res.refusals, combat_error_label(res.refusals ? res.refusal_code : res.err));
    return sent && !combat_refused(&res);
}

static void combat_scale_boss(uint32_t key) {
    if (!combat_config.hp_stat_key) {
        log_message("Boss VaryStat skipped: [Boss] HpStatKey is not set (run analysis/resolve_keys.py).");
        return;
    }
    if (combat_config.boss_max_hp_ppm > 0) {
        /* op 1 modeA=1: +ppm of the current max, modeB=1 refills current to the new max (one request). */
        combat_vary_stat(key, 1, combat_config.boss_max_hp_ppm, 1, 1);
    } else if (combat_config.boss_max_hp_bonus > 0) {
        /* op 1 flat (display units), then op 0 modeA=1 sets current to 100 % of the new max. */
        if (combat_vary_stat(key, 1, combat_config.boss_max_hp_bonus, 0, 0))
            combat_vary_stat(key, 0, 100, 1, 0);
    }
}

static void combat_pay_reward(void) {
    if (!combat_config.reward_item_key || !combat_config.reward_count) {
        log_message("Reward skipped: [Reward] ItemKey/Count not set (run analysis/resolve_keys.py).");
        InterlockedExchange(&combat_pub.reward_state, 2);
        return;
    }
    CpSelfScope scope;
    uint32_t pkey = 0;
    uint8_t *body = combat_lease_player_body(&scope, &pkey);
    if (!body) {
        release_self_player(&scope);
        log_message("Reward: no server player body; not paid.");
        InterlockedExchange(&combat_pub.reward_state, 2);
        return;
    }
    bool direct = combat_run.field_key == CP_FIELD_BOSSRUSH && combat_config.reward_direct_on_300;
    CpTrocResult res;
    bool sent;
    float drop[3] = {0.0f, 0.0f, 0.0f};
    if (direct) {
        uint8_t payload[CP_CREATE_ITEM_PAYLOAD_SIZE];
        cp_build_create_item_payload(payload, combat_config.reward_item_key, (int64_t)combat_config.reward_count,
                                     combat_config.reward_endurance);
        sent = combat_call_troc(&cp_troc_create_item, body, payload, CP_CREATE_ITEM_PAYLOAD_SIZE, &res);
    } else {
        float player_pos[3];
        if (!combat_server_world_pos(pkey, player_pos)) {
            release_self_player(&scope);
            log_message("Reward: player world position unavailable; ground loot not dropped.");
            InterlockedExchange(&combat_pub.reward_state, 2);
            return;
        }
        drop[0] = player_pos[0] + 1.5f;
        drop[1] = player_pos[1] + 0.6f;
        drop[2] = player_pos[2] + 1.5f;
        uint8_t payload[CP_ITEM_GROUND_PAYLOAD_SIZE];
        cp_build_item_ground_payload(payload, combat_config.reward_item_key, (int64_t)combat_config.reward_count, drop);
        sent = combat_call_troc(&cp_troc_item_ground, body, payload, CP_ITEM_GROUND_PAYLOAD_SIZE, &res);
    }
    release_self_player(&scope);
    bool ok = sent && !combat_refused(&res);
    InterlockedExchange(&combat_pub.reward_state, ok ? 1 : 2);
    log_message("Reward (%s, field %u): item=%u x%u %s -> sent=%u err=0x%08X refusals=%u code=0x%08X (%s) appliedActor=0x%08X.",
                direct ? "direct inventory 0x2E337C0" : "ground loot 0x2E339F0", combat_run.field_key,
                combat_config.reward_item_key, combat_config.reward_count,
                direct ? "" : "near the player", sent ? 1u : 0u, res.err, res.refusals, res.refusal_code,
                combat_error_label(res.refusals ? res.refusal_code : res.err), res.applied_key);
    if (!direct)
        log_message("Reward: ground drop requested at (%.2f, %.2f, %.2f).", (double)drop[0], (double)drop[1], (double)drop[2]);
}

/* ------------------------------------------------------------------ run state machine (server pump) -- */

static void combat_log_child_pool(const char *tag) {
    CpSelfScope scope;
    uint32_t pkey = 0;
    uint8_t *body = combat_lease_player_body(&scope, &pkey);
    uint32_t used = 0, cap = 0;
    bool ok = body && combat_child_pool(body, &used, &cap);
    release_self_player(&scope);
    if (ok)
        log_message("%s: player child-actor pool %u/%u slots used.", tag, used, cap);
    else
        log_message("%s: player child-actor pool not readable (layout differs or no user actor); diagnostic only.", tag);
}

static bool combat_counts_as_kill(uint8_t role) {
    return role == CP_ROLE_PACK || role == CP_ROLE_TWISTED || role == CP_ROLE_BOSS;
}

static void combat_on_death(uint32_t key, uint64_t now, const char *source) {
    CpTracked *t = cp_track_find(&combat_track, key);
    if (!t || !cp_track_mark_dead(&combat_track, key, now)) return;
    bool counted = combat_counts_as_kill(t->role) && cp_run_phase_active(combat_run.phase);
    if (counted) ++combat_run.kills;
    if (t->role == CP_ROLE_COMPANION) {
        const CpTracked *parent = cp_track_find(&combat_track, t->parent_key);
        log_message("Death (%s): companion key=0x%08X of 0x%08X (parent %s) after %.1fs; not a kill.", source, key,
                    t->parent_key, !parent ? "untracked" : parent->state == CP_TRACK_ALIVE ? "alive" : "dead or gone",
                    (double)(now - t->spawn_tick) / 1000.0);
        return;
    }
    log_message("Death (%s): key=0x%08X role=%s pack=%u after %.1fs -> kills=%u, purge alive=%u/%u.", source, key,
                cp_role_name(t->role), (unsigned)t->pack, (double)(now - t->spawn_tick) / 1000.0, combat_run.kills,
                cp_track_count(&combat_track, CP_ROLES_PURGE, CP_TRACK_ALIVE),
                cp_track_count(&combat_track, CP_ROLES_PURGE, CP_TRACK_FREE));
}

static void combat_drain_deaths(uint64_t now) {
    LONG head = InterlockedCompareExchange(&combat_death_head, 0, 0);
    if ((uint32_t)(head - combat_death_tail) > CP_DEATH_RING_SIZE) {
        InterlockedIncrement(&combat_diag.death_ring_overflow);
        combat_death_tail = head - (LONG)CP_DEATH_RING_SIZE;
    }
    while (combat_death_tail != head) {
        volatile LONG *slot = &combat_death_ring[(uint32_t)combat_death_tail & (CP_DEATH_RING_SIZE - 1u)];
        uint32_t key = (uint32_t)InterlockedExchange(slot, 0);
        if (!key) break;                     /* reserved by a producer but not written yet: next pump */
        ++combat_death_tail;
        combat_on_death(key, now, "NotifyDead");
    }
}

/* A companion stopped resolving: did it go together with its parent? */
static void combat_note_companion_gone(const CpTracked *t, uint64_t now) {
    const CpTracked *parent = cp_track_find(&combat_track, t->parent_key);
    bool parent_ended = !parent || parent->removed || parent->state != CP_TRACK_ALIVE || parent->leave_sent;
    if (t->leave_sent) {
        log_message("Track: companion key=0x%08X of 0x%08X left on request after %.1fs.", t->key, t->parent_key,
                    (double)(now - t->spawn_tick) / 1000.0);
        return;
    }
    if (parent_ended) InterlockedIncrement(&combat_diag.companions_with_parent);
    log_message("Track: companion key=0x%08X of 0x%08X %s after %.1fs (parent %s).", t->key, t->parent_key,
                parent_ended ? "left with its parent" : "VANISHED while its parent lives",
                (double)(now - t->spawn_tick) / 1000.0,
                !parent ? "untracked" : parent->removed ? "gone" : parent->state == CP_TRACK_DEAD ? "dead" :
                parent->leave_sent ? "leaving" : "alive");
}

/* Companion rule: once its parent has been gone for [Reclaim] CompanionDelayMs, a companion that is still
 * there is sent away with the same gated RequestLeave (cheat-spawned ServerNormalInGameActor only). */
static void combat_companion_rule(CpTracked *t, uint8_t *actor, uint64_t now) {
    const CpTracked *parent = cp_track_find(&combat_track, t->parent_key);
    if (!cp_companion_should_leave(t, parent, now, combat_config.companion_leave_delay_ms)) return;
    t->leave_sent = 1;
    t->leave_tick = now;
    char why[48];
    snprintf(why, sizeof(why), "companion of 0x%08X", t->parent_key);
    if (combat_reclaim_leased(actor, t->key, why)) {
        InterlockedIncrement(&combat_diag.companions_sent);
    } else {
        InterlockedIncrement(&combat_diag.companions_refused);
        log_message("Track: companion key=0x%08X (%s) outlived its parent 0x%08X; left in place (the instance field "
                    "unloads it on return).", t->key, cp_rtti_name(actor) ? cp_rtti_name(actor) : "?", t->parent_key);
    }
}

/* Resolve every tracked key: vanished actors, the dead-byte fallback, delayed reclamation of the dead, the
 * companion rule and the harness follow-up reports. */
static void combat_poll(uint64_t now) {
    for (uint32_t i = 0; i < combat_track.count; ++i) {
        CpTracked *t = &combat_track.e[i];
        if (t->removed) continue;
        CpSelfScope scope;
        uint8_t *actor = lease_realm_actor(t->key, &scope);
        if (!actor) {
            release_self_player(&scope);
            uint8_t before = t->state;
            if (t->role == CP_ROLE_COMPANION) {
                cp_track_mark_gone(&combat_track, t->key, now);
                combat_note_companion_gone(t, now);
            } else if (cp_track_mark_gone(&combat_track, t->key, now)) {
                ++combat_run.gone;
                log_message("Track: key=0x%08X role=%s %s (no death seen) after %.1fs.", t->key, cp_role_name(t->role),
                            t->leave_sent ? "left on request" : "VANISHED", (double)(now - t->spawn_tick) / 1000.0);
            } else if (before == CP_TRACK_DEAD) {
                log_message("Track: key=0x%08X role=%s body %s %.0f ms after death.", t->key, cp_role_name(t->role),
                            t->leave_sent ? "reclaimed" : "removed by the game", (double)(now - t->end_tick));
            }
            continue;
        }
        if (t->state == CP_TRACK_ALIVE && !t->dead_flag0) {
            const uint8_t *status = combat_status_of(actor);
            if (status && status[OFF_STATUS_DEAD_FLAG]) combat_on_death(t->key, now, "dead-byte poll");
        }
        uint32_t stage = cp_probe_due(t, combat_probe_observed(t), now);
        if (stage) combat_probe_report(t, stage, actor, now);
        if (t->role == CP_ROLE_COMPANION) {
            combat_companion_rule(t, actor, now);
        } else if (t->state == CP_TRACK_DEAD && !t->leave_sent && now - t->end_tick >= combat_config.reclaim_delay_ms) {
            t->leave_sent = 1;
            t->leave_tick = now;
            combat_reclaim_leased(actor, t->key, "dead body");
        }
        release_self_player(&scope);
    }
}

/* Remove every living tracked actor: RequestLeave when reclamation is available, otherwise the kill cheat.
 * Companions are not touched here: the companion rule sends them away after their parent is gone. */
static uint32_t combat_remove_alive(uint64_t now, const char *why) {
    uint32_t n = 0;
    for (uint32_t i = 0; i < combat_track.count; ++i) {
        CpTracked *t = &combat_track.e[i];
        if (t->removed || t->state != CP_TRACK_ALIVE || t->leave_sent || t->role == CP_ROLE_COMPANION) continue;
        CpSelfScope scope;
        uint8_t *actor = lease_realm_actor(t->key, &scope);
        bool left = actor && combat_reclaim_leased(actor, t->key, why);
        release_self_player(&scope);
        if (!actor) continue;                /* the poll marks it gone */
        if (left) {
            t->leave_sent = 1;
            t->leave_tick = now;
        } else {
            combat_kill_actor(t->key, why);  /* dies -> NotifyDead -> reclaimed after the delay */
        }
        ++n;
    }
    combat_run.next_poll_tick = now + 200;
    return n;
}

static void combat_set_phase(uint32_t next, uint64_t now) {
    uint32_t prev = combat_run.phase;
    if (next == prev) return;
    combat_run.phase = next;
    combat_run.phase_since = now;
    double t = (double)(now - combat_run.started) / 1000.0;
    log_message("Run phase %s -> %s at %.1fs (kills=%u gone=%u tracked=%u).", cp_run_phase_name(prev),
                cp_run_phase_name(next), t, combat_run.kills, combat_run.gone, combat_track.count);
    if (next == CP_RUN_BOSS_PENDING)
        log_message("Run: purge complete (%u/%u pack kills); boss in %u ms.", combat_run.kills,
                    cp_track_count(&combat_track, CP_ROLES_PURGE, CP_TRACK_FREE), combat_config.boss_delay_ms);
    if (next == CP_RUN_FAILED) {
        uint32_t removed = combat_remove_alive(now, "run failed");
        InterlockedExchange(&combat_hostility_active, 0);
        log_message("Run FAILED: playerDead=%ld timedOut=%u lastError=0x%08X (%s); %u living actors removed.",
                    InterlockedCompareExchange(&combat_player_died, 0, 0),
                    (combat_config.max_run_seconds && now - combat_run.started >= combat_config.max_run_seconds * 1000ull) ? 1u : 0u,
                    combat_run.last_error, combat_error_label(combat_run.last_error), removed);
    }
    if (next == CP_RUN_COMPLETE) {
        InterlockedExchange(&combat_hostility_active, 0);
        log_message("Run COMPLETE in %.1fs: profile=%s planned=%u kills=%u gone=%u boss=0x%08X reward=%ld overrides=%ld.", t,
                    combat_run.profile == CP_PROFILE_TWISTED ? "twisted" : "standard", combat_run.planned,
                    combat_run.kills, combat_run.gone, combat_run.boss_key,
                    InterlockedCompareExchange(&combat_pub.reward_state, 0, 0),
                    InterlockedCompareExchange(&combat_diag.relquery_overrides, 0, 0));
    }
}

static void combat_step_spawning(uint64_t now) {
    if (combat_run.attempted >= combat_run.planned || now < combat_run.next_spawn_tick) return;
    uint32_t char_key = 0, member = 0;
    uint8_t role = CP_ROLE_PACK, pack = 0;
    cp_plan_spawn(combat_run.attempted, combat_run.profile, combat_config.pack_size, combat_config.twisted_per_pack,
                  combat_config.pack_keys, combat_config.pack_key_count,
                  combat_config.twisted_keys, combat_config.twisted_key_count, &char_key, &role, &pack, &member);
    float offset[3];
    cp_pack_member_offset(combat_config.pack_count, combat_config.pack_size, pack, member, combat_config.pack_radius,
                          combat_config.member_spread, combat_config.spawn_height, offset);
    uint32_t key = combat_spawn_one(char_key, offset, role, pack, now, "Run spawn");
    ++combat_run.attempted;
    combat_run.next_spawn_tick = now + combat_config.spawn_interval_ms;
    if (!key) {
        ++combat_run.spawn_failures;
        if (combat_track.count == 0 && combat_run.spawn_failures >= 3 && combat_run.attempted < combat_run.planned) {
            log_message("Run: the first %u spawns all failed; skipping the rest of the plan.", combat_run.spawn_failures);
            combat_run.attempted = combat_run.planned;
        }
    }
    if (combat_run.attempted == combat_run.planned) {
        log_message("Run: spawn plan done: %u/%u tracked (%u failed).",
                    cp_track_count(&combat_track, CP_ROLES_PURGE, CP_TRACK_FREE), combat_run.planned,
                    combat_run.spawn_failures);
        combat_log_child_pool("Run");
    }
}

static void combat_step_boss(uint64_t now) {
    if (combat_run.boss_attempted || now - combat_run.phase_since < combat_config.boss_delay_ms) return;
    combat_run.boss_attempted = true;
    if (!combat_config.boss_key) {
        log_message("Run: [Boss] Key is not set (run analysis/resolve_keys.py); skipping the boss.");
        return;
    }
    const float offset[3] = {0.0f, combat_config.spawn_height, combat_config.boss_distance};
    uint32_t key = combat_spawn_one(combat_config.boss_key, offset, CP_ROLE_BOSS, 0, now, "Boss spawn");
    combat_run.boss_key = key;
    if (key) combat_scale_boss(key);
}

static void combat_step_bench(uint64_t now) {
    uint32_t max = combat_config.bench_max_spawns;
    uint32_t room = CP_TRACK_MAX - combat_track.count;
    if (max > room) max = room;
    bool stopped = combat_run.spawn_failures > 0 || combat_run.bench_attempted >= max;
    if (!stopped) {
        if (now < combat_run.next_spawn_tick) return;
        uint32_t i = combat_run.bench_attempted;
        float a = 6.28318530718f * (float)(i % 8u) / 8.0f;
        float r = 18.0f + 4.0f * (float)(i / 8u);
        const float offset[3] = {sinf(a) * r, combat_config.spawn_height, cosf(a) * r};
        uint32_t key = combat_spawn_one(combat_config.pack_keys[i % combat_config.pack_key_count], offset,
                                        CP_ROLE_BENCH, (uint8_t)(i / 8u), now, "Bench spawn");
        ++combat_run.bench_attempted;
        combat_run.next_spawn_tick = now + (combat_config.spawn_interval_ms < 250u ? 250u : combat_config.spawn_interval_ms);
        if (!key) ++combat_run.spawn_failures;
        char tag[48];
        snprintf(tag, sizeof(tag), "Bench #%u (%s)", combat_run.bench_attempted, key ? "ok" : "FAILED");
        combat_log_child_pool(tag);
        combat_run.phase_since = now;
        return;
    }
    if (now - combat_run.phase_since < 1500u) return;    /* let the last spawn settle before measuring */
    uint32_t alive = cp_track_count(&combat_track, CP_ROLE_BIT(CP_ROLE_BENCH), CP_TRACK_ALIVE);
    log_message("Bench result: attempted=%u alive=%u firstFailure=%s (lastError=0x%08X %s); removing bench actors.",
                combat_run.bench_attempted, alive, combat_run.spawn_failures ? "yes" : "none",
                combat_run.last_error, combat_error_label(combat_run.last_error));
    combat_log_child_pool("Bench result");
    combat_remove_alive(now, "bench cleanup");
    combat_set_phase(CP_RUN_COMPLETE, now);
}

static void combat_step(uint64_t now) {
    combat_drain_deaths(now);
    if (now >= combat_run.next_poll_tick) {
        combat_poll(now);
        bool leaving = false;
        for (uint32_t i = 0; i < combat_track.count && !leaving; ++i)
            leaving = combat_track.e[i].leave_sent && !combat_track.e[i].removed;
        combat_run.next_poll_tick = now + (leaving ? 200u : 500u);
        bool all_removed = true;
        for (uint32_t i = 0; i < combat_track.count && all_removed; ++i) all_removed = combat_track.e[i].removed != 0;
        if (all_removed && combat_track.count && !cp_run_phase_active(combat_run.phase)) {
            cp_track_compact(&combat_track);
            combat_keyset_clear();
        }
    }
    switch (combat_run.phase) {
    case CP_RUN_SPAWNING: combat_step_spawning(now); break;
    case CP_RUN_BOSS_PENDING: combat_step_boss(now); break;
    case CP_RUN_REWARD:
        if (!combat_run.reward_attempted) {
            combat_run.reward_attempted = true;
            combat_pay_reward();
        }
        break;
    case CP_RUN_BENCH: combat_step_bench(now); break;
    default: break;
    }
    if (combat_run.phase >= CP_RUN_SPAWNING && combat_run.phase <= CP_RUN_REWARD) {
        const CpTracked *boss = combat_run.boss_key ? cp_track_find(&combat_track, combat_run.boss_key) : NULL;
        CpRunInputs in;
        memset(&in, 0, sizeof(in));
        in.phase = combat_run.phase;
        in.planned = combat_run.planned;
        in.attempted = combat_run.attempted;
        in.purge_tracked = cp_track_count(&combat_track, CP_ROLES_PURGE, CP_TRACK_FREE);
        in.purge_alive = cp_track_count(&combat_track, CP_ROLES_PURGE, CP_TRACK_ALIVE);
        in.boss_tracked = boss ? 1u : 0u;
        in.boss_dead = (boss && boss->state == CP_TRACK_DEAD) ? 1u : 0u;
        in.boss_alive = (boss && boss->state == CP_TRACK_ALIVE) ? 1u : 0u;
        in.boss_attempted = combat_run.boss_attempted;
        in.reward_attempted = combat_run.reward_attempted;
        in.player_dead = InterlockedCompareExchange(&combat_player_died, 0, 0) != 0;
        in.timed_out = combat_config.max_run_seconds && now - combat_run.started >= combat_config.max_run_seconds * 1000ull;
        in.now = now;
        in.phase_since = combat_run.phase_since;
        in.boss_delay_ms = combat_config.boss_delay_ms;
        combat_set_phase(cp_run_next_phase(&in), now);
    }
    combat_publish();
}

/* Start a run / bench: only inside 200 or 300, never with living leftovers. Dead leftovers stay tracked. */
static bool combat_prepare_start(uint32_t field_key, const char *what) {
    if (field_key != CP_FIELD_ROGUELIKE && field_key != CP_FIELD_BOSSRUSH) {
        log_message("%s refused: only inside RoguelikeField(200) or BossRushField(300) (field=%u).", what, field_key);
        return false;
    }
    if (cp_run_phase_active(combat_run.phase)) {
        log_message("%s refused: phase %s is still running (abort with Ctrl+Alt+8).", what, cp_run_phase_name(combat_run.phase));
        return false;
    }
    uint32_t alive = cp_track_count(&combat_track, CP_ROLES_ALL, CP_TRACK_ALIVE);
    if (alive) {
        log_message("%s refused: %u tracked actors are still alive (abort with Ctrl+Alt+8 first).", what, alive);
        return false;
    }
    if (!combat_config.pack_key_count) {
        log_message("%s refused: [Spawn] PackKeys is empty (run analysis/resolve_keys.py).", what);
        return false;
    }
    uint32_t dropped = cp_track_compact(&combat_track);
    combat_keyset_clear();
    for (uint32_t i = 0; i < combat_track.count; ++i)
        cp_keyset_insert(combat_keyset_keys, combat_keyset_roles, combat_track.e[i].key, combat_track.e[i].role);
    if (dropped || combat_track.count)
        log_message("%s: compacted the track set (%u dropped, %u dead bodies still tracked).", what, dropped, combat_track.count);
    InterlockedIncrement(&combat_pub.run_serial);
    memset(&combat_run, 0, sizeof(combat_run));
    combat_run.field_key = field_key;
    InterlockedExchange(&combat_player_died, 0);
    InterlockedExchange(&combat_pub.reward_state, 0);
    InterlockedExchange(&combat_pub.last_error, 0);
    InterlockedExchange(&combat_pub.untracked_spawn, 0);
    return true;
}

static void combat_start_run(uint32_t profile, uint32_t field_key, uint64_t now) {
    if (!combat_prepare_start(field_key, "Run start")) return;
    if (profile == CP_PROFILE_TWISTED && !combat_config.twisted_key_count) {
        log_message("Run start: [Spawn] TwistedKeys is empty; running the standard profile.");
        profile = CP_PROFILE_STANDARD;
    }
    uint32_t planned = combat_config.pack_count * combat_config.pack_size;
    uint32_t cap = CP_TRACK_MAX - 2u - combat_track.count;
    if (planned > cap) planned = cap;
    combat_run.profile = profile;
    combat_run.planned = planned;
    combat_run.started = now;
    combat_run.phase_since = now;
    combat_run.next_spawn_tick = now;
    combat_run.next_poll_tick = now + 500;
    combat_run.phase = CP_RUN_SPAWNING;
    InterlockedExchange(&combat_twisted_active, profile == CP_PROFILE_TWISTED ? 1 : 0);
    InterlockedExchange(&combat_hostility_active, combat_config.hostility_enabled ? 1 : 0);
    log_message("Run #%ld START field=%u profile=%s packs=%ux%u (planned=%u, twisted/pack=%u) boss=%u hostility=%s "
                "warband=%s reclaim=%s(gate %ld, delay %u ms) reward=%u x%u (%s).",
                InterlockedCompareExchange(&combat_pub.run_serial, 0, 0), field_key,
                profile == CP_PROFILE_TWISTED ? "twisted" : "standard", combat_config.pack_count, combat_config.pack_size,
                planned, profile == CP_PROFILE_TWISTED ? combat_config.twisted_per_pack : 0u, combat_config.boss_key,
                combat_config.hostility_enabled ? "on" : "off", combat_config.warband_allied ? "allied" : "vanilla",
                combat_config.reclaim_enabled ? "on" : "off", InterlockedCompareExchange(&combat_reclaim_gate_ok, 0, 0),
                combat_config.reclaim_delay_ms, combat_config.reward_item_key, combat_config.reward_count,
                (field_key == CP_FIELD_BOSSRUSH && combat_config.reward_direct_on_300) ? "direct inventory" : "ground loot");
    combat_log_child_pool("Run start");
}

static void combat_start_bench(uint32_t field_key, uint64_t now) {
    if (!combat_prepare_start(field_key, "Pool bench")) return;
    combat_run.started = now;
    combat_run.phase_since = now;
    combat_run.next_spawn_tick = now;
    combat_run.next_poll_tick = now + 500;
    combat_run.phase = CP_RUN_BENCH;
    InterlockedExchange(&combat_hostility_active, 0);
    log_message("Pool bench START: up to %u cheat spawns (one per %u ms), ring 18 m+, stops at the first failure. "
                "MiniGame spawn (0x2DF8200) is not benchmarked: it needs a live minigame object (see RESEARCH.md).",
                combat_config.bench_max_spawns, combat_config.spawn_interval_ms < 250u ? 250u : combat_config.spawn_interval_ms);
    combat_log_child_pool("Pool bench start");
}

/* Spawn verification harness: [TestSpawn] candidate `index` in front of the player (falls back to the first
 * [Spawn] PackKeys entry when the candidate list is empty). Allowed beside a run; never counts as a kill. */
static void combat_test_spawn(uint32_t field_key, uint32_t index, uint64_t now) {
    if (field_key != CP_FIELD_ROGUELIKE && field_key != CP_FIELD_BOSSRUSH) {
        log_message("Test spawn refused: only inside RoguelikeField(200) or BossRushField(300) (field=%u).", field_key);
        return;
    }
    uint32_t char_key;
    const char *name;
    if (combat_config.test_key_count) {
        index = cp_test_index_wrap(index, combat_config.test_key_count);
        char_key = combat_config.test_keys[index];
        name = index < combat_config.test_name_count ? combat_config.test_names[index] : "?";
    } else if (combat_config.pack_key_count) {
        index = 0;
        char_key = combat_config.pack_keys[0];
        name = "[Spawn] PackKeys #0";
    } else {
        log_message("Test spawn refused: [TestSpawn] Keys and [Spawn] PackKeys are empty (run analysis/resolve_keys.py).");
        return;
    }
    if (combat_track.count >= CP_TRACK_MAX - 4u) cp_track_compact(&combat_track);
    if (combat_track.count >= CP_TRACK_MAX - 4u) {
        log_message("Test spawn refused: the track set is full (%u); abort with Ctrl+Alt+8 first.", combat_track.count);
        return;
    }
    uint8_t role = combat_config.test_force_hostile ? CP_ROLE_TEST_HOSTILE : CP_ROLE_TEST;
    if (role == CP_ROLE_TEST_HOSTILE && combat_config.hostility_enabled) InterlockedExchange(&combat_hostility_active, 1);
    const float offset[3] = {0.0f, combat_config.spawn_height, combat_config.test_distance};
    char tag[80];
    snprintf(tag, sizeof(tag), "Test spawn #%u %s", index, name);
    log_message("%s: char=%u, %.1fm ahead, %s, HP scaling %s.", tag, char_key, (double)combat_config.test_distance,
                role == CP_ROLE_TEST_HOSTILE ? "forced hostile" : "vanilla relations",
                combat_config.test_scale_hp ? "on" : "off");
    combat_log_child_pool("Test spawn (before)");
    uint32_t key = combat_spawn_one(char_key, offset, role, 0, now, tag);
    combat_log_child_pool("Test spawn (after)");
    if (key && combat_config.test_scale_hp) combat_scale_boss(key);
    log_message("%s: %s. Follow-up reports at +3 s and +10 s; kill it to check NotifyDead; its body is reclaimed "
                "%u ms after death; Ctrl+Alt+8 sends living test actors away.", tag, key ? "tracked" : "NOT tracked",
                combat_config.reclaim_delay_ms);
    combat_run.next_poll_tick = now + 500;
}

static void combat_abort(uint64_t now, const char *why) {
    bool running = cp_run_phase_active(combat_run.phase);
    InterlockedExchange(&combat_hostility_active, 0);
    uint32_t removed = combat_remove_alive(now, why);
    if (running) {
        combat_run.last_error = 0;
        combat_set_phase(CP_RUN_FAILED, now);
    }
    log_message("Abort (%s): phase was %s; %u living actors asked to leave or killed.", why,
                running ? "running" : "idle", removed);
}

static void combat_log_status(void) {
    log_message("Combat status: phase=%s profile=%u field=%u planned=%u attempted=%u kills=%u gone=%u tracked=%u "
                "boss=0x%08X reward=%ld playerKey=0x%08lX hostility=%ld twisted=%ld reclaimGate=%ld lastError=0x%08X (%s).",
                cp_run_phase_name(combat_run.phase), combat_run.profile, combat_run.field_key, combat_run.planned,
                combat_run.attempted, combat_run.kills, combat_run.gone, combat_track.count, combat_run.boss_key,
                InterlockedCompareExchange(&combat_pub.reward_state, 0, 0),
                (unsigned long)InterlockedCompareExchange(&combat_server_player_key, 0, 0),
                InterlockedCompareExchange(&combat_hostility_active, 0, 0),
                InterlockedCompareExchange(&combat_twisted_active, 0, 0),
                InterlockedCompareExchange(&combat_reclaim_gate_ok, 0, 0), combat_run.last_error,
                combat_error_label(combat_run.last_error));
    for (uint32_t i = 0; i < combat_track.count; ++i) {
        const CpTracked *t = &combat_track.e[i];
        log_message("  #%u key=0x%08X char=%u role=%s pack=%u state=%u removed=%u leaveSent=%u parent=0x%08X", i, t->key,
                    t->char_key, cp_role_name(t->role), (unsigned)t->pack, (unsigned)t->state, (unsigned)t->removed,
                    (unsigned)t->leave_sent, t->parent_key);
    }
    log_message("Combat diag: exec=%ld from349=%ld pumpSteps=%ld move=%ld apply=%ld errLookups=%ld notifyDead=%ld/%ld "
                "ringOverflow=%ld relQuery=%ld overrides=%ld handlers=%ld refusals=%ld.",
                combat_diag.exec_calls, combat_diag.exec_from_349, combat_diag.pump_runs, combat_diag.move_calls,
                combat_diag.apply_calls, combat_diag.error_lookups, combat_diag.notify_dead_tracked,
                combat_diag.notify_dead_calls, combat_diag.death_ring_overflow, combat_diag.relquery_calls,
                combat_diag.relquery_overrides, combat_diag.handler_calls, combat_diag.handler_refusals);
    log_message("Companions: seen=%ld leftWithParent=%ld sentAway=%ld outlivedParent=%ld.", combat_diag.companions_seen,
                combat_diag.companions_with_parent, combat_diag.companions_sent, combat_diag.companions_refused);
    combat_log_child_pool("Combat status");
}

static void combat_handle_command(LONG word, uint64_t now) {
    uint32_t cmd = cp_mailbox_cmd(word), arg = cp_mailbox_arg(word);
    switch (cmd) {
    case CP_CCMD_START: combat_start_run(cp_start_arg_profile(arg), cp_start_arg_field(arg), now); break;
    case CP_CCMD_ABORT: combat_abort(now, "abort command"); break;
    case CP_CCMD_BENCH: combat_start_bench(cp_start_arg_field(arg), now); break;
    case CP_CCMD_TEST: combat_test_spawn(cp_start_arg_field(arg), cp_start_arg_profile(arg), now); break;
    case CP_CCMD_STATUS: combat_log_status(); break;
    default: break;
    }
}

static uint64_t combat_next_step_tick;

/* Runs on the server realm thread right after ExecuteQueuedEvent, outside any event handler. */
static void combat_server_pump(void) {
    uint64_t now = GetTickCount64();
    if (InterlockedExchange(&combat_reset_request, 0)) combat_reset_state("reset request");
    LONG word = InterlockedCompareExchange(&combat_mailbox, 0, 0);
    bool deaths = InterlockedCompareExchange(&combat_death_head, 0, 0) != combat_death_tail;
    if (!word && !deaths && combat_track.count == 0 && !cp_run_phase_active(combat_run.phase)) return;
    if (!word && !deaths && now < combat_next_step_tick) return;
    if (!combat_world_ready()) return;                       /* commands wait until the world is back */
    combat_next_step_tick = now + 15u;
    word = InterlockedExchange(&combat_mailbox, 0);
    InterlockedIncrement(&combat_diag.pump_runs);
    if (word) combat_handle_command(word, now);
    combat_step(now);
}

/* ------------------------------------------------------------------ hooks ---------------------------- */

static uint64_t hook_exec_queued_event(void *opaque, void *event, uint64_t arg, uint8_t *keep_going) {
    uint64_t result = orig_exec_queued_event(opaque, event, arg, keep_going);
    InterlockedIncrement(&combat_diag.exec_calls);
    if (t_in_combat_pump) return result;
    if ((uint8_t *)__builtin_return_address(0) != image + CP_RET_349_CALL) return result;
    InterlockedIncrement(&combat_diag.exec_from_349);
    if (!keep_going || !*keep_going || !tls_realm_is_server()) return result;
    if (InterlockedCompareExchange(&combat_pump_busy, 1, 0) != 0) return result;
    t_in_combat_pump = 1;
    combat_server_pump();
    t_in_combat_pump = 0;
    InterlockedExchange(&combat_pump_busy, 0);
    return result;
}

/* TrocTrMoveActorReq (CDAL 3038): its sender is the server-side player body. */
static uint32_t *hook_move_actor_req(void *handler, uint32_t *err, void *packet) {
    InterlockedIncrement(&combat_diag.move_calls);
    const uint8_t *sender = (packet && cp_readable(packet, 8)) ? (const uint8_t *)read_ptr(packet) : NULL;
    if (sender && cp_readable(sender, 0xC0) && combat_is_player_body(sender)) {
        uint32_t key = combat_actor_key(sender);
        LONG prev = InterlockedExchange(&combat_server_player_key, (LONG)key);
        if (prev != (LONG)key && InterlockedIncrement(&combat_move_logs) <= 8)
            log_message("Combat: server player body key 0x%08X learned from TrocTrMoveActorReq (was 0x%08lX).", key,
                        (unsigned long)prev);
    }
    return orig_move_actor_req(handler, err, packet);
}

/* ICreateServerActorDesc::ApplyToActor: identifies the actor a spawn handler created on this thread.
 * The first ServerNormalInGameActor wins; otherwise the first successful apply. */
static uint32_t *hook_desc_apply(void *desc, uint32_t *err, void *field, uint8_t *actor) {
    uint32_t *result = orig_desc_apply(desc, err, field, actor);
    if (!t_capture) return result;
    InterlockedIncrement(&combat_diag.apply_calls);
    if (err && *err == 0 && actor && cp_readable(actor, 0xC0)) {
        uint32_t key = combat_actor_key(actor);
        bool normal = read_ptr(actor) == image + CP_RVA_ServerNormalInGameActor_vtable;
        if (t_captured_count < 4) {
            t_captured_keys[t_captured_count] = key;
            t_captured_normal[t_captured_count] = normal ? 1u : 0u;
        }
        if (!t_captured_key || (normal && !t_captured_is_normal)) {
            t_captured_key = key;
            t_captured_is_normal = normal ? 1u : 0u;
        }
        ++t_captured_count;
    }
    return result;
}

/* Error.Lookup: called by a handler worker only on its refusal paths (reply 0x3F5). */
static void *hook_error_lookup(void *table, const uint32_t *code) {
    if (t_capture) {
        InterlockedIncrement(&combat_diag.error_lookups);
        uint32_t ret = rva_of(__builtin_return_address(0));
        uint32_t value = (code && cp_readable(code, 4)) ? *code : 0xFFFFFFFFu;
        if (ret >= t_capture_lo && ret < t_capture_hi) {
            if (t_worker_error_count < 4) t_worker_errors[t_worker_error_count] = value;
            ++t_worker_error_count;
        } else {
            ++t_other_lookups;
        }
    }
    return orig_error_lookup(table, code);
}

/* ServerStatusActorComponent::NotifyDead (CDAL 389): victims we track go to the ring; the player sets a flag. */
static void hook_notify_dead(void *status, void *source_actor, uint64_t time, uint8_t reason, uint8_t flag_a) {
    InterlockedIncrement(&combat_diag.notify_dead_calls);
    const uint8_t *owner = (status && cp_readable((uint8_t *)status + OFF_STATUS_OWNER, 8))
                               ? (const uint8_t *)read_ptr((uint8_t *)status + OFF_STATUS_OWNER) : NULL;
    uint32_t key = (owner && cp_readable(owner, 0xC0)) ? combat_actor_key(owner) : 0;
    bool player = key && combat_is_player_body(owner);
    orig_notify_dead(status, source_actor, time, reason, flag_a);
    if (!key) return;
    if (player) {
        if (cp_run_phase_active((uint32_t)InterlockedCompareExchange(&combat_pub.phase, 0, 0))) {
            InterlockedExchange(&combat_player_died, 1);
            log_message("NotifyDead: PLAYER body 0x%08X died (reason=%u flag=%u) during a run.", key, (unsigned)reason,
                        (unsigned)flag_a);
        }
        return;
    }
    if (cp_keyset_role(combat_keyset_keys, combat_keyset_roles, key) == CP_ROLE_NONE) return;
    InterlockedIncrement(&combat_diag.notify_dead_tracked);
    LONG idx = InterlockedIncrement(&combat_death_head) - 1;
    InterlockedExchange(&combat_death_ring[(uint32_t)idx & (CP_DEATH_RING_SIZE - 1u)], (LONG)key);
    if (InterlockedIncrement(&combat_dead_logs) <= 24) {
        const uint8_t *source = (const uint8_t *)source_actor;
        uint32_t source_key = (source && cp_readable(source, 0xC0)) ? combat_actor_key(source) : 0;
        log_message("NotifyDead: tracked key=0x%08X reason=%u flag=%u killer=0x%08X.", key, (unsigned)reason,
                    (unsigned)flag_a, source_key);
    }
}

/* Relation query (0x253A660, both realms): force the scoped warband rule for keys this module spawned.
 * Hot path: no game calls, no probing (the original already dereferenced both actors). */
static uint32_t hook_rel_query(void *actor_a, void *actor_b, uint8_t static_flag, void *unused_r9) {
    uint32_t result = orig_rel_query(actor_a, actor_b, static_flag, unused_r9);
    if (!combat_hostility_active || !actor_a || !actor_b) return result;
    uint32_t key_a, key_b;
    memcpy(&key_a, (const uint8_t *)actor_a + OFF_ACTOR_KEY, 4);
    memcpy(&key_b, (const uint8_t *)actor_b + OFF_ACTOR_KEY, 4);
    uint8_t role_a = cp_keyset_role(combat_keyset_keys, combat_keyset_roles, key_a);
    uint8_t role_b = cp_keyset_role(combat_keyset_keys, combat_keyset_roles, key_b);
    if (role_a == CP_ROLE_NONE && role_b == CP_ROLE_NONE) return result;
    InterlockedIncrement(&combat_diag.relquery_calls);
    int forced = cp_hostility_override(role_a, role_b, key_a, key_b, combat_twisted_active != 0,
                                       combat_config.warband_allied);
    if (forced < 0 || (uint32_t)forced == (result & 0xFFu)) return result;
    InterlockedIncrement(&combat_diag.relquery_overrides);
    if (InterlockedIncrement(&combat_relquery_logs) <= 16)
        log_message("RelQuery override (%s realm): 0x%08X(%s) vs 0x%08X(%s) static=%u: %u -> %d.",
                    tls_realm_is_client() ? "client" : "server", key_a, cp_role_name(role_a), key_b,
                    cp_role_name(role_b), (unsigned)static_flag, result & 0xFFu, forced);
    return (uint32_t)forced;
}

/* ------------------------------------------------------------------ client-thread API ---------------- */

static uint32_t combat_client_field;          /* client thread only */
static uint64_t combat_field_since;
static volatile LONG combat_autostart_field;  /* field armed by an Atlas launch (0 = none) */
static volatile LONG combat_autostart_profile;
static uint64_t combat_autostart_deadline;
static volatile LONG combat_pending_return;   /* CP_RETURN_* waiting for the cleanup */
static uint64_t combat_return_deadline;

static void combat_post(uint32_t cmd, uint32_t arg, const char *why) {
    if (!combat_config.enabled) {
        log_message("Combat command '%s' ignored: [Combat] Enabled=0.", why);
        return;
    }
    LONG prev = InterlockedExchange(&combat_mailbox, cp_mailbox_pack(cmd, arg));
    if (prev && cp_mailbox_cmd(prev) != cmd)
        log_message("Combat command '%s' replaced a pending command %u.", why, cp_mailbox_cmd(prev));
    else
        log_message("Combat command '%s' queued for the server pump.", why);
}

static uint32_t combat_current_field(void) {
    return (uint32_t)InterlockedCompareExchange(&diagnostics.last_field_key, 0, 0);
}

static void combat_ui_start(uint32_t profile, const char *why) {
    combat_post(CP_CCMD_START, cp_start_arg(combat_current_field(), profile), why);
}

static void combat_ui_abort(const char *why) { combat_post(CP_CCMD_ABORT, 0, why); }

static void combat_ui_status(void) {
    if (combat_config.enabled) InterlockedExchange(&combat_mailbox, cp_mailbox_pack(CP_CCMD_STATUS, 0));
}

/* Harness candidate selection (hotkey thread and client frame pump). */
static volatile LONG combat_test_next;          /* candidate the hotkey spawns next */
static volatile LONG combat_test_last;          /* candidate spawned last (Shift repeats it) */

static void combat_ui_test_spawn_index(uint32_t index, const char *why) {
    uint32_t count = combat_config.test_key_count;
    index = cp_test_index_wrap(index, count);
    InterlockedExchange(&combat_test_last, (LONG)index);
    InterlockedExchange(&combat_test_next, (LONG)cp_test_index_wrap(index + 1u, count));
    combat_post(CP_CCMD_TEST, cp_start_arg(combat_current_field(), index), why);
}

#ifndef CP_SELF_TEST
/* Ctrl+Alt+0: the next candidate; with Shift: the last one again. */
static void combat_ui_test_spawn(bool repeat, const char *why) {
    LONG index = repeat ? InterlockedCompareExchange(&combat_test_last, 0, 0)
                        : InterlockedCompareExchange(&combat_test_next, 0, 0);
    combat_ui_test_spawn_index((uint32_t)index, why);
}
#endif

static bool combat_blocks_save(void) {
    return combat_config.enabled && (InterlockedCompareExchange(&combat_pub.alive, 0, 0) > 0 ||
                                     cp_run_phase_active((uint32_t)InterlockedCompareExchange(&combat_pub.phase, 0, 0)));
}

/* Save load / title / field left: forget everything. Hostility stops at once; the pump clears its state. */
static void combat_request_reset(const char *why, bool clear_player_key) {
    InterlockedExchange(&combat_hostility_active, 0);
    InterlockedExchange(&combat_mailbox, 0);
    InterlockedExchange(&combat_reset_request, 1);
    InterlockedExchange(&combat_pub.alive, 0);
    InterlockedExchange(&combat_pub.phase, CP_RUN_IDLE);
    InterlockedExchange(&combat_autostart_field, 0);
    if (clear_player_key) InterlockedExchange(&combat_server_player_key, 0);
    InterlockedExchange(&combat_pending_return, 0);
    log_message("Combat reset requested (%s%s).", why, clear_player_key ? ", player key cleared" : "");
}

/* Every LoadingManager::QueueRequest: the server player body may be rebuilt, so relearn its key. */
static void combat_note_loading_request(bool full_reset, const char *why) {
    InterlockedExchange(&combat_server_player_key, 0);
    if (full_reset) combat_request_reset(why, true);
}

static void combat_arm_autostart(uint32_t field_key, uint32_t profile) {
    if (!combat_config.enabled || !combat_config.auto_start_on_enter) return;
    if (field_key != CP_FIELD_ROGUELIKE && field_key != CP_FIELD_BOSSRUSH) return;
    if (combat_client_field == CP_FIELD_ROGUELIKE || combat_client_field == CP_FIELD_BOSSRUSH)
        combat_request_reset("re-entering an instance field", false);
    combat_client_field = 0;                  /* the arrival observation restarts the 4 s settle timer */
    InterlockedExchange(&combat_autostart_profile, (LONG)profile);
    InterlockedExchange(&combat_autostart_field, (LONG)field_key);
    combat_autostart_deadline = GetTickCount64() + 90000u;
    log_message("Combat: run (%s) armed to start about 4 s after arriving in field %u.",
                profile == CP_PROFILE_TWISTED ? "twisted" : "standard", field_key);
}

/* Field observed by the client poll (once per second, loading complete). */
static void combat_note_field(uint32_t field_key, uint64_t now) {
    if (field_key == combat_client_field) return;
    uint32_t prev = combat_client_field;
    combat_client_field = field_key;
    combat_field_since = now;
    if ((prev == CP_FIELD_ROGUELIKE || prev == CP_FIELD_BOSSRUSH) && field_key != prev)
        combat_request_reset("left the instance field", false);
}

/* A return to MainField waits for the abort cleanup (living actors leave first), bounded by a timeout. */
static bool combat_defer_return(int kind, const char *label) {
    if (!combat_config.enabled) return false;
    if (InterlockedCompareExchange(&combat_pending_return, 0, 0)) {
        log_message("Return '%s' ignored: already waiting for the combat cleanup.", label);
        return true;
    }
    if (!combat_blocks_save()) return false;
    combat_ui_abort("return to MainField");
    InterlockedExchange(&combat_pending_return, kind);
    combat_return_deadline = GetTickCount64() + combat_config.return_cleanup_timeout_ms;
    log_message("Return '%s' deferred up to %u ms while spawned actors leave.", label,
                combat_config.return_cleanup_timeout_ms);
    return true;
}

/* Client frame tick: returns a CP_RETURN_* kind when a deferred return may run now. */
static int combat_client_tick(uint64_t now) {
    LONG armed = InterlockedCompareExchange(&combat_autostart_field, 0, 0);
    if (armed) {
        if (now >= combat_autostart_deadline) {
            InterlockedExchange(&combat_autostart_field, 0);
            log_message("Combat: armed run expired (field %ld never reached).", armed);
        } else if (combat_client_field == (uint32_t)armed && now - combat_field_since >= 4000u && loading_is_complete()) {
            InterlockedExchange(&combat_autostart_field, 0);
            combat_ui_start((uint32_t)InterlockedCompareExchange(&combat_autostart_profile, 0, 0), "Atlas auto-start");
        }
    }
    if (InterlockedCompareExchange(&combat_pending_return, 0, 0)) {
        bool clear = !combat_blocks_save();
        if (clear || now >= combat_return_deadline) {
            int kind = (int)InterlockedExchange(&combat_pending_return, 0);
            log_message("Return: %s; continuing.", clear ? "combat cleanup finished" : "cleanup TIMED OUT, returning anyway");
            return kind;
        }
    }
    return CP_RETURN_NONE;
}

static void combat_fill_snapshot(CpOverlaySnapshot *snap) {
    snap->combat_enabled = combat_config.enabled ? 1u : 0u;
    snap->combat_phase = (uint32_t)InterlockedCompareExchange(&combat_pub.phase, 0, 0);
    snap->combat_profile = (uint32_t)InterlockedCompareExchange(&combat_pub.profile, 0, 0);
    snap->combat_planned = (int32_t)InterlockedCompareExchange(&combat_pub.planned, 0, 0);
    snap->combat_spawned = (int32_t)InterlockedCompareExchange(&combat_pub.spawned, 0, 0);
    snap->combat_kills = (int32_t)InterlockedCompareExchange(&combat_pub.kills, 0, 0);
    snap->combat_alive = (int32_t)InterlockedCompareExchange(&combat_pub.alive, 0, 0);
    snap->combat_boss_state = (uint32_t)InterlockedCompareExchange(&combat_pub.boss_state, 0, 0);
    snap->combat_reward_state = (uint32_t)InterlockedCompareExchange(&combat_pub.reward_state, 0, 0);
    snap->combat_overrides = (int32_t)InterlockedCompareExchange(&combat_diag.relquery_overrides, 0, 0);
    snap->combat_last_error = (uint32_t)InterlockedCompareExchange(&combat_pub.last_error, 0, 0);
    snprintf(snap->combat_phase_name, sizeof(snap->combat_phase_name), "%s", cp_run_phase_name(snap->combat_phase));
    snap->test_count = combat_config.test_key_count;
    snap->test_next = (uint32_t)InterlockedCompareExchange(&combat_test_next, 0, 0);
    snap->test_alive = (int32_t)InterlockedCompareExchange(&combat_pub.test_alive, 0, 0);
    for (uint32_t i = 0; i < CP_TEST_SPAWN_MAX; ++i) {
        const char *name = i < combat_config.test_name_count ? combat_config.test_names[i] : "";
        if (i < combat_config.test_key_count && !name[0]) name = "(unnamed)";
        snprintf(snap->test_names[i], sizeof(snap->test_names[i]), "%s", i < combat_config.test_key_count ? name : "");
    }
}

static void combat_log_client_status(void) {
    log_message("Combat (client view): enabled=%u phase=%s planned=%ld spawned=%ld kills=%ld alive=%ld gone=%ld boss=%ld "
                "reward=%ld lastError=0x%08lX untracked=%ld playerKey=0x%08lX exec349=%ld pumpSteps=%ld.",
                combat_config.enabled ? 1u : 0u,
                cp_run_phase_name((uint32_t)InterlockedCompareExchange(&combat_pub.phase, 0, 0)),
                combat_pub.planned, combat_pub.spawned, combat_pub.kills, combat_pub.alive, combat_pub.gone,
                combat_pub.boss_state, combat_pub.reward_state, (unsigned long)combat_pub.last_error,
                combat_pub.untracked_spawn, (unsigned long)combat_server_player_key, combat_diag.exec_from_349,
                combat_diag.pump_runs);
}

/* ------------------------------------------------------------------ configuration (INI) -------------- */

#ifndef CP_SELF_TEST
static UINT ini_key(const wchar_t *ini, const wchar_t *name, UINT fallback);   /* CelestialPath.c startup */

static void combat_read_key_list(const wchar_t *ini, const wchar_t *section, const wchar_t *name,
                                 uint32_t *out, uint32_t *out_count, uint32_t max) {
    wchar_t text[512];
    GetPrivateProfileStringW(section, name, L"", text, 512, ini);
    uint32_t tmp[CP_TEST_SPAWN_MAX > CP_KEY_LIST_MAX ? CP_TEST_SPAWN_MAX : CP_KEY_LIST_MAX];
    if (max > CP_COUNT(tmp)) max = (uint32_t)CP_COUNT(tmp);
    uint32_t n = cp_parse_u32_list(text, tmp, max);
    if (text[0] && !n)
        log_message("Config: [%ls] %ls is malformed (comma-separated numeric keys, max %u); ignored.", section, name,
                    (unsigned)max);
    if (n) {
        memcpy(out, tmp, n * sizeof(uint32_t));
        *out_count = n;
    }
}

/* [TestSpawn] Names: comma-separated ASCII internal names (log and overlay labels only; the keys come from Keys). */
static uint32_t combat_read_name_list(const wchar_t *ini, const wchar_t *section, const wchar_t *name,
                                      char out[][CP_TEST_NAME_LEN], uint32_t max) {
    wchar_t text[1024];
    GetPrivateProfileStringW(section, name, L"", text, 1024, ini);
    uint32_t n = 0;
    const wchar_t *p = text;
    while (*p && n < max) {
        while (*p == L' ' || *p == L'\t' || *p == L',') ++p;
        if (!*p) break;
        size_t len = 0;
        while (p[len] && p[len] != L',') ++len;
        size_t end = len;
        while (end && (p[end - 1] == L' ' || p[end - 1] == L'\t')) --end;
        size_t w = 0;
        for (size_t i = 0; i < end && w + 1 < CP_TEST_NAME_LEN; ++i) out[n][w++] = p[i] < 0x80 ? (char)p[i] : '?';
        out[n][w] = '\0';
        ++n;
        p += len;
    }
    return n;
}

static float combat_read_float(const wchar_t *ini, const wchar_t *section, const wchar_t *name, float fallback,
                               float lo, float hi) {
    wchar_t text[64];
    float v[1];
    GetPrivateProfileStringW(section, name, L"", text, 64, ini);
    return (text[0] && cp_parse_floats(text, v, 1) && v[0] >= lo && v[0] <= hi) ? v[0] : fallback;
}

static uint32_t combat_read_u32(const wchar_t *ini, const wchar_t *section, const wchar_t *name, uint32_t fallback,
                                uint32_t lo, uint32_t hi) {
    wchar_t text[32];
    GetPrivateProfileStringW(section, name, L"", text, 32, ini);
    if (!text[0]) return fallback;
    wchar_t *end = NULL;
    unsigned long v = wcstoul(text, &end, 0);
    return (end != text && v >= lo && v <= hi) ? (uint32_t)v : fallback;
}

static void combat_read_config(const wchar_t *ini) {
    CombatConfig *c = &combat_config;
    c->enabled = GetPrivateProfileIntW(L"Combat", L"Enabled", 1, ini) != 0;
    c->auto_start_on_enter = GetPrivateProfileIntW(L"Combat", L"AutoStartOnAtlasEnter", 1, ini) != 0;
    c->max_run_seconds = combat_read_u32(ini, L"Combat", L"MaxRunSeconds", c->max_run_seconds, 0, 7200);
    c->return_cleanup_timeout_ms = combat_read_u32(ini, L"Combat", L"ReturnCleanupTimeoutMs",
                                                   c->return_cleanup_timeout_ms, 0, 10000);
    c->spawn_relative = GetPrivateProfileIntW(L"Spawn", L"RelativeToPlayer", 1, ini) != 0;
    c->spawn_kind = (uint8_t)combat_read_u32(ini, L"Spawn", L"Kind", c->spawn_kind, 1, 255);
    c->pack_count = combat_read_u32(ini, L"Spawn", L"PackCount", c->pack_count, 1, 8);
    c->pack_size = combat_read_u32(ini, L"Spawn", L"PackSize", c->pack_size, 1, 10);
    c->pack_radius = combat_read_float(ini, L"Spawn", L"PackRadius", c->pack_radius, 3.0f, 60.0f);
    c->member_spread = combat_read_float(ini, L"Spawn", L"MemberSpread", c->member_spread, 0.0f, 10.0f);
    c->spawn_height = combat_read_float(ini, L"Spawn", L"Height", c->spawn_height, -2.0f, 10.0f);
    c->spawn_interval_ms = combat_read_u32(ini, L"Spawn", L"IntervalMs", c->spawn_interval_ms, 50, 5000);
    combat_read_key_list(ini, L"Spawn", L"PackKeys", c->pack_keys, &c->pack_key_count, CP_KEY_LIST_MAX);
    combat_read_key_list(ini, L"Spawn", L"TwistedKeys", c->twisted_keys, &c->twisted_key_count, CP_KEY_LIST_MAX);
    c->twisted_per_pack = combat_read_u32(ini, L"Spawn", L"TwistedPerPack", c->twisted_per_pack, 0, 10);
    c->boss_key = combat_read_u32(ini, L"Boss", L"Key", c->boss_key, 0, 0xFFFFFFFFu);
    c->hp_stat_key = combat_read_u32(ini, L"Boss", L"HpStatKey", c->hp_stat_key, 0, 0xFFFFFFFFu);
    c->boss_max_hp_bonus = (int32_t)combat_read_u32(ini, L"Boss", L"MaxHpBonus", (uint32_t)c->boss_max_hp_bonus, 0, 1000000);
    c->boss_max_hp_ppm = (int32_t)combat_read_u32(ini, L"Boss", L"MaxHpPpm", (uint32_t)c->boss_max_hp_ppm, 0, 20000000);
    c->boss_delay_ms = combat_read_u32(ini, L"Boss", L"DelayMs", c->boss_delay_ms, 0, 60000);
    c->boss_distance = combat_read_float(ini, L"Boss", L"Distance", c->boss_distance, 3.0f, 60.0f);
    c->hostility_enabled = GetPrivateProfileIntW(L"Hostility", L"Enabled", 1, ini) != 0;
    c->warband_allied = GetPrivateProfileIntW(L"Hostility", L"WarbandAllied", 1, ini) != 0;
    c->reclaim_enabled = GetPrivateProfileIntW(L"Reclaim", L"Enabled", 1, ini) != 0;
    c->reclaim_delay_ms = combat_read_u32(ini, L"Reclaim", L"DelayMs", c->reclaim_delay_ms, 0, 60000);
    c->companion_leave_delay_ms = combat_read_u32(ini, L"Reclaim", L"CompanionDelayMs", c->companion_leave_delay_ms,
                                                  0, 60000);
    combat_read_key_list(ini, L"TestSpawn", L"Keys", c->test_keys, &c->test_key_count, CP_TEST_SPAWN_MAX);
    c->test_name_count = combat_read_name_list(ini, L"TestSpawn", L"Names", c->test_names, CP_TEST_SPAWN_MAX);
    c->test_distance = combat_read_float(ini, L"TestSpawn", L"Distance", c->test_distance, 2.0f, 40.0f);
    c->test_force_hostile = GetPrivateProfileIntW(L"TestSpawn", L"ForceHostile", 1, ini) != 0;
    c->test_scale_hp = GetPrivateProfileIntW(L"TestSpawn", L"ScaleHp", 0, ini) != 0;
    c->reward_item_key = combat_read_u32(ini, L"Reward", L"ItemKey", c->reward_item_key, 0, 0xFFFFFFFFu);
    c->reward_count = combat_read_u32(ini, L"Reward", L"Count", c->reward_count, 1, 100);
    c->reward_direct_on_300 = GetPrivateProfileIntW(L"Reward", L"DirectInventoryOnField300", 0, ini) != 0;
    c->bench_max_spawns = combat_read_u32(ini, L"Bench", L"MaxSpawns", c->bench_max_spawns, 1, CP_TRACK_MAX - 8u);
    c->key_run_start  = ini_key(ini, L"RunStart",  c->key_run_start);
    c->key_run_abort  = ini_key(ini, L"RunAbort",  c->key_run_abort);
    c->key_pool_bench = ini_key(ini, L"PoolBench", c->key_pool_bench);
    c->key_test_spawn = ini_key(ini, L"TestSpawn", c->key_test_spawn);
}

static void combat_log_config(void) {
    const CombatConfig *c = &combat_config;
    log_message("Combat config: enabled=%u autoStart=%u packs=%ux%u radius=%.1f spread=%.1f kind=0x%02X relative=%u "
                "packKeys=%u twistedKeys=%u twisted/pack=%u boss=%u hpStat=%u maxHp+%d ppm=%d hostility=%u warband=%u "
                "reclaim=%u/%ums reward=%u x%u direct300=%u bench=%u maxRun=%us.",
                c->enabled, c->auto_start_on_enter, c->pack_count, c->pack_size, (double)c->pack_radius,
                (double)c->member_spread, (unsigned)c->spawn_kind, c->spawn_relative, c->pack_key_count,
                c->twisted_key_count, c->twisted_per_pack, c->boss_key, c->hp_stat_key, c->boss_max_hp_bonus,
                c->boss_max_hp_ppm, c->hostility_enabled, c->warband_allied, c->reclaim_enabled, c->reclaim_delay_ms,
                c->reward_item_key, c->reward_count, c->reward_direct_on_300, c->bench_max_spawns, c->max_run_seconds);
    if (!c->pack_key_count || !c->boss_key || !c->hp_stat_key || !c->reward_item_key)
        log_message("Combat config: some keys are 0. Resolve them by name with analysis/resolve_keys.py before a run.");
    log_message("Test spawn harness: %u candidates (%u names), %.1fm ahead, %s, HP scaling %s, companion delay %u ms.",
                c->test_key_count, c->test_name_count, (double)c->test_distance,
                c->test_force_hostile ? "forced hostile" : "vanilla relations", c->test_scale_hp ? "on" : "off",
                c->companion_leave_delay_ms);
    if (c->test_key_count && c->test_name_count != c->test_key_count)
        log_message("Test spawn harness: [TestSpawn] Names (%u) and Keys (%u) differ in length; rerun "
                    "analysis/resolve_keys.py --write.", c->test_name_count, c->test_key_count);
    for (uint32_t i = 0; i < c->test_key_count; ++i)
        log_message("  candidate #%u: %s = %u", i, i < c->test_name_count ? c->test_names[i] : "?", c->test_keys[i]);
}
#endif /* !CP_SELF_TEST */
