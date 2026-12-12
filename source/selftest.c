/* Native unit tests for Celestial Path PoC #1 / #2 pure helpers and ABI layouts. */
#define CP_SELF_TEST 1
#include "CelestialPath.c"

static int failures;
#define CHECK(cond, msg) do { \
    if (!(cond)) { fprintf(stderr, "FAIL: %s (line %d)\n", msg, __LINE__); ++failures; } \
} while (0)

int main(void) {
    /* 1. Transform layout & normalization */
    CpTransform t;
    float pos[3] = {100.5f, 240.25f, -3881.83f};
    float unnorm_q[4] = {0.0f, 3.0f, 0.0f, 4.0f};
    cp_init_transform(&t, pos, unnorm_q);
    CHECK(cp_transform_valid(&t), "normalized transform is valid");
    CHECK(fabsf(t.scale[0] - 1.0f) < 1e-6f && fabsf(t.scale[1] - 1.0f) < 1e-6f && fabsf(t.scale[2] - 1.0f) < 1e-6f, "scale == 1");
    CHECK(fabsf(t.quat[1] - 0.6f) < 1e-5f && fabsf(t.quat[3] - 0.8f) < 1e-5f, "quaternion normalized");
    CHECK(fabsf(t.pos[0] - 100.5f) < 1e-5f && fabsf(t.pos[2] - (-3881.83f)) < 1e-4f, "position copied");

    /* Zero / NaN quaternion must fall back safely to identity (0,0,0,1) */
    float zero_q[4] = {0.0f, 0.0f, 0.0f, 0.0f};
    cp_init_transform(&t, pos, zero_q);
    CHECK(fabsf(t.quat[0]) < 1e-6f && fabsf(t.quat[3] - 1.0f) < 1e-6f, "zero quat falls back to identity");

    float nan_pos[3] = {NAN, 0.0f, 0.0f};
    cp_init_transform(&t, nan_pos, NULL);
    CHECK(!cp_transform_valid(&t), "NaN pos rejected");

    /* 2. LoadingRequest reload flags match 0x78792E..0x787942 */
    uint8_t req[CP_LOADING_REQUEST_SIZE];
    memset(req, 0, sizeof(req));
    cp_apply_reload_request_flags(req);
    uint16_t stage_w = 0;
    memcpy(&stage_w, req + OFF_LOAD_STAGE, 2);
    CHECK(stage_w == 0x0905u, "stage word is 0x0905 (stage=5, substate=9)");
    CHECK(req[OFF_LOAD_FLAG_BF] == 1 && req[OFF_LOAD_FLAG_C8] == 1 && req[OFF_LOAD_FLAG_CC] == 4, "reload flags match");

    /* 3. Save block logic */
    CHECK(cp_save_block_code(0, true, false, CP_RET_MANUAL_CHECK, 0x111u, 0x222u) == 0u, "MainField allows save");
    CHECK(cp_save_block_code(0, true, true,  CP_RET_MANUAL_CHECK, 0x111u, 0x222u) == 0x111u, "Instance blocks manual save");
    CHECK(cp_save_block_code(0, true, true,  CP_RET_AUTO_CHECK,   0x111u, 0x222u) == 0x222u, "Instance blocks auto save");
    CHECK(cp_save_block_code(0, false, true, CP_RET_MANUAL_CHECK, 0x111u, 0x222u) == 0u, "Disabled save block allows save");
    CHECK(cp_save_block_code(0x999u, true, true, CP_RET_MANUAL_CHECK, 0x111u, 0x222u) == 0x999u, "Preserves existing game refusal code");

    /* 4. Float parser */
    float parsed[3] = {0};
    CHECK(cp_parse_floats(L"-10661.75, 1801.56, -3881.83", parsed, 3), "parse 3 floats");
    CHECK(fabsf(parsed[0] - (-10661.75f)) < 1e-3f && fabsf(parsed[1] - 1801.56f) < 1e-3f && fabsf(parsed[2] - (-3881.83f)) < 1e-3f, "parsed values match");
    CHECK(!cp_parse_floats(L"1.0, nope, 3.0", parsed, 3), "invalid float rejected");

    /* 5. Cross-field MoveField promotion gating & flags */
    CHECK(cp_should_promote_cross_field(CP_RET_RELOAD_WORKER_MOVEFIELD, 300u, 300u, 1000, 16000),
          "armed matching target + reload worker caller promotes");
    CHECK(!cp_should_promote_cross_field(CP_RET_RELOAD_WORKER_MOVEFIELD, 1u, 300u, 1000, 16000),
          "mismatched target field does not promote");
    CHECK(!cp_should_promote_cross_field(0x2C6A203u, 300u, 300u, 1000, 16000),
          "non-reload-worker caller does not promote");
    CHECK(!cp_should_promote_cross_field(CP_RET_RELOAD_WORKER_MOVEFIELD, 300u, 0u, 1000, 16000),
          "unarmed state does not promote");
    CHECK(!cp_should_promote_cross_field(CP_RET_RELOAD_WORKER_MOVEFIELD, 300u, 300u, 17000, 16000),
          "expired arm window does not promote");

    uint8_t desc[0x10];
    memset(desc, 0, sizeof(desc));
    desc[OFF_MOVEDESC_IS_CROSS_FIELD] = 0;
    desc[OFF_MOVEDESC_IS_SAME_RELOAD] = 1;
    desc[OFF_MOVEDESC_RELOAD_FLAG2]   = 1;
    cp_promote_move_desc_cross_field(desc);
    CHECK(desc[OFF_MOVEDESC_IS_CROSS_FIELD] == 1 &&
          desc[OFF_MOVEDESC_IS_SAME_RELOAD] == 0 &&
          desc[OFF_MOVEDESC_RELOAD_FLAG2]   == 0,
          "cross-field promotion writes (+0x0C=1, +0x0D=0, +0x0E=0)");

    /* 6. Appear packet OOM circuit breaker & inspection filter */
    CHECK(!cp_appear_packet_oversized(0u), "0B appear packet is safe");
    CHECK(!cp_appear_packet_oversized(0x7FBEu), "32702B (0x7FBE) appear packet is max safe (< 0x7FC1 after +2)");
    CHECK(cp_appear_packet_oversized(0x7FBFu), "32703B (0x7FBF) appear packet hits 0xEC2D304 infinite loop");
    CHECK(cp_appear_packet_oversized(65536u), "64KB appear packet blocked");
    CHECK(cp_actor_key_is_player(0xA0100001u), "Kliff 0xA0100001 recognized as player actor");
    CHECK(!cp_actor_key_is_player(0x50100001u), "Non-player actor key not misclassified as player");
    CHECK(cp_should_inspect_appear_actor(0xA0100001u, false, 200u), "Player always inspected even outside transition");
    CHECK(!cp_should_inspect_appear_actor(0x50100001u, false, 1u), "NPC skipped outside transition window");
    CHECK(cp_should_inspect_appear_actor(0x50100001u, true, 128u), "NPC inspected during transition window <=128");
    CHECK(!cp_should_inspect_appear_actor(0x50100001u, true, 129u), "Huge NPC batch capped at 128");

    /* 7. ServerSkillActorComponent sub-container byte estimator */
    CHECK(cp_skill_estimate_bytes(0, 0, 0, 0, 0, 0) == 47u, "empty SkillComp header estimate == 47B");
    CHECK(cp_skill_estimate_bytes(10, 5, 20, 2, 1, 100) == (27u + 634u + 624u + 112u + 58u + 404u),
          "non-empty SkillComp estimate matches S0..S5 weights");

    /* 8. TrocTrProcessUseItemOpenUIAck (0xD8B9F0) wire payload parser */
    uint8_t openui_pkt[13] = {0};
    uint16_t plen = 8u;
    uint32_t exp_actor = 0xA0100001u;
    uint32_t exp_use = CP_DEFAULT_ASTROLABE_USE_KEY;
    memcpy(openui_pkt + OFF_PACKET_RAW_PAYLOAD_LEN, &plen, 2);
    memcpy(openui_pkt + 5u, &exp_actor, 4);
    memcpy(openui_pkt + 9u, &exp_use, 4);
    uint32_t got_actor = 0, got_use = 0;
    CHECK(cp_parse_openui_ack_bytes(13u, openui_pkt, sizeof(openui_pkt), &got_actor, &got_use),
          "valid 8B OpenUIAck payload parses");
    CHECK(got_actor == exp_actor && got_use == exp_use, "OpenUIAck actorKey & itemUseInfoKey match");
    CHECK(!cp_parse_openui_ack_bytes(12u, openui_pkt, sizeof(openui_pkt), &got_actor, &got_use),
          "mismatched total_len rejected");
    plen = 4u;
    memcpy(openui_pkt + OFF_PACKET_RAW_PAYLOAD_LEN, &plen, 2);
    CHECK(!cp_parse_openui_ack_bytes(9u, openui_pkt, sizeof(openui_pkt), &got_actor, &got_use),
          "non-8B payload rejected");
    CHECK(!cp_parse_openui_ack_bytes(13u, NULL, 13u, &got_actor, &got_use), "NULL raw buffer rejected");

    /* 9. World pause predicate & UiPhaseManager closable screen filter */
    CHECK(cp_should_pause_game(true, true, true, 1u), "pauses while Atlas is open in MainField");
    CHECK(cp_should_pause_game(true, true, true, 200u), "pauses while Atlas is open in RoguelikeField");
    CHECK(!cp_should_pause_game(false, true, true, 1u), "respects PauseGameWhileOpen=0");
    CHECK(!cp_should_pause_game(true, false, true, 1u), "does not pause when Atlas is closed");
    CHECK(!cp_should_pause_game(true, true, false, 1u), "never pauses during loading transitions");
    CHECK(!cp_should_pause_game(true, true, true, 0u), "never pauses before entering world");
    CHECK(cp_is_closable_ingame_screen(CP_UISCREEN_MAINMENU), "screen 0x0D (mainmenu/inventory) closable");
    CHECK(cp_is_closable_ingame_screen(CP_UISCREEN_INGAMEMENU), "screen 0x0E (ingamemenu) closable");
    CHECK(!cp_is_closable_ingame_screen(0x0Fu), "screen 0x0F (hud-play) never closed");
    CHECK(!cp_is_closable_ingame_screen(0x11u), "screen 0x11 (hud-play + interaction) never closed");
    CHECK(!cp_is_closable_ingame_screen(0x00u), "screen 0x00 never closed");

    /* 10. PoC #2: Troc message, packet and payload layouts */
    {
        const float sp_pos[3] = {1.0f, 2.0f, 3.0f};
        const float sp_rot[4] = {0.0f, 0.0f, 0.0f, 1.0f};
        const float sp_scale[3] = {1.0f, 1.0f, 1.0f};
        uint8_t spawn[CP_SPAWN_PAYLOAD_SIZE];
        cp_build_spawn_payload(spawn, 50025u, 0xA0000001u, sp_pos, sp_rot, sp_scale, CP_SPAWN_KIND_CHEAT, 0u);
        uint32_t u = 0;
        float f = 0.0f;
        memcpy(&u, spawn + 0, 4);  CHECK(u == 50025u, "spawn +0 character key");
        memcpy(&u, spawn + 8, 4);  CHECK(u == 0xA0000001u, "spawn +8 reference actor key");
        memcpy(&f, spawn + 20, 4); CHECK(f == 3.0f, "spawn +12 position z");
        memcpy(&f, spawn + 36, 4); CHECK(f == 1.0f, "spawn +24 quat w");
        CHECK(spawn[52] == 1 && spawn[53] == 0x2A, "spawn C=1, D=0x2A");
        memcpy(&u, spawn + 54, 4); CHECK(u == 0u, "spawn E (u32) zero");

        uint8_t bytes[CP_TROC_HEADER_SIZE + CP_TROC_MAX_PAYLOAD];
        uint16_t total = cp_build_troc_message(bytes, sizeof(bytes), 0x1234u, spawn, CP_SPAWN_PAYLOAD_SIZE);
        uint16_t w = 0;
        CHECK(total == CP_TROC_HEADER_SIZE + CP_SPAWN_PAYLOAD_SIZE, "troc total = header + payload");
        memcpy(&w, bytes, 2);     CHECK(w == 0x1234u, "troc msg id");
        CHECK(bytes[2] == 0, "troc flag byte 0");
        memcpy(&w, bytes + 3, 2); CHECK(w == CP_SPAWN_PAYLOAD_SIZE, "troc content length");
        CHECK(memcmp(bytes + CP_TROC_HEADER_SIZE, spawn, CP_SPAWN_PAYLOAD_SIZE) == 0, "troc content copied");
        CHECK(cp_build_troc_message(bytes, 10u, 1u, spawn, CP_SPAWN_PAYLOAD_SIZE) == 0, "troc overflow rejected");
        CHECK(cp_build_troc_message(bytes, sizeof(bytes), 1u, spawn, CP_TROC_MAX_PAYLOAD + 1u) == 0, "troc max payload enforced");

        _Alignas(16) uint8_t packet[CP_TROC_PACKET_SIZE];
        int sender_marker = 7;
        cp_build_troc_packet(packet, &sender_marker, bytes, total);
        void *pp = NULL;
        memcpy(&pp, packet + OFF_PACKET_SENDER, sizeof(pp)); CHECK(pp == (void *)&sender_marker, "packet +0 sender");
        memcpy(&w, packet + OFF_PACKET_TOTAL_LEN, 2);        CHECK(w == total, "packet +0x10 total");
        memcpy(&pp, packet + OFF_PACKET_RAW_PTR, sizeof(pp)); CHECK(pp == (void *)bytes, "packet +0x18 bytes");
        CHECK(packet[OFF_PACKET_TRUSTED] == 0, "packet +0x38 untrusted");

        uint8_t kill[CP_KILL_PAYLOAD_SIZE];
        cp_build_kill_payload(kill, 0x12345678u);
        memcpy(&u, kill, 4);     CHECK(u == 0x12345678u, "kill target key");
        memcpy(&u, kill + 4, 4); CHECK(u == 0u, "kill lethal flag 0");

        uint8_t vary[CP_VARYSTAT_PAYLOAD_SIZE];
        cp_build_varystat_payload(vary, 0x11u, 1000000u, 1u, -250, 1u, 1u);
        int32_t amount = 0;
        memcpy(&u, vary + 4, 4);      CHECK(u == 1000000u, "varystat stat key");
        memcpy(&amount, vary + 9, 4); CHECK(vary[8] == 1 && amount == -250, "varystat op/amount");
        CHECK(vary[13] == 1 && vary[14] == 1, "varystat modeA/modeB");

        uint8_t ground[CP_ITEM_GROUND_PAYLOAD_SIZE];
        const float drop[3] = {-10661.75f, 1801.5f, -3881.25f};
        cp_build_item_ground_payload(ground, 720002u, 5, drop);
        int64_t count = 0;
        memcpy(&u, ground, 4);         CHECK(u == 720002u, "ground item key");
        memcpy(&count, ground + 4, 8); CHECK(count == 5, "ground count");
        memcpy(&f, ground + CP_ITEM_GROUND_OFF_DROP_POS + 4, 4); CHECK(f == 1801.5f, "ground drop pos y @206");
        memcpy(&f, ground + CP_ITEM_GROUND_OFF_DROP_ROT + 12, 4); CHECK(f == 1.0f, "ground drop quat w @190");
        memcpy(&f, ground + CP_ITEM_GROUND_OFF_TRANSFORM, 4);    CHECK(f == -10661.75f, "ground transform pos x @150");
        CHECK(CP_ITEM_GROUND_OFF_DROP_POS + 12u + 18u == CP_ITEM_GROUND_PAYLOAD_SIZE, "ground layout ends at 236");

        uint8_t create[CP_CREATE_ITEM_PAYLOAD_SIZE];
        cp_build_create_item_payload(create, 720002u, 5, 65535u);
        int64_t iid = 0;
        memcpy(&iid, create, 8);         CHECK(iid == -1, "create instance id -1");
        memcpy(&u, create + 8, 4);       CHECK(u == 720002u, "create item key");
        memcpy(&count, create + 14, 8);  CHECK(count == 5, "create count");
        CHECK(create[93] == 0 && create[361] == 1, "create socket count 0, trailing flag 1");
    }

    /* 11. PoC #2: pack layout, spawn plan, key list parser */
    {
        float off[3];
        cp_pack_member_offset(3u, 1u, 0u, 0u, 12.0f, 2.5f, 0.5f, off);
        CHECK(fabsf(off[0]) < 1e-4f && fabsf(off[2] - 12.0f) < 1e-4f && off[1] == 0.5f, "pack 0 straight ahead");
        float max_r = 0.0f, min_r = 1e9f;
        for (uint32_t p = 0; p < 3; ++p)
            for (uint32_t m = 0; m < 4; ++m) {
                cp_pack_member_offset(3u, 4u, p, m, 12.0f, 2.5f, 0.5f, off);
                float r = sqrtf(off[0] * off[0] + off[2] * off[2]);
                if (r > max_r) max_r = r;
                if (r < min_r) min_r = r;
            }
        CHECK(min_r >= 9.4f && max_r <= 14.6f, "members stay within radius +- spread");

        const uint32_t packs_k[3] = {50025u, 50028u, 50027u};
        const uint32_t twisted_k[3] = {53201u, 53202u, 53228u};
        uint32_t ck = 0, member = 0;
        uint8_t role = 0, pack = 0;
        cp_plan_spawn(0u, CP_PROFILE_STANDARD, 4u, 2u, packs_k, 3u, twisted_k, 3u, &ck, &role, &pack, &member);
        CHECK(role == CP_ROLE_PACK && ck == 50025u && pack == 0 && member == 0, "standard plan uses pack keys");
        cp_plan_spawn(5u, CP_PROFILE_TWISTED, 4u, 2u, packs_k, 3u, twisted_k, 3u, &ck, &role, &pack, &member);
        CHECK(role == CP_ROLE_TWISTED && pack == 1 && member == 1 && ck == twisted_k[2], "twisted plan: first members twisted");
        cp_plan_spawn(6u, CP_PROFILE_TWISTED, 4u, 2u, packs_k, 3u, twisted_k, 3u, &ck, &role, &pack, &member);
        CHECK(role == CP_ROLE_PACK && member == 2, "twisted plan: remaining members bandits");
        cp_plan_spawn(1u, CP_PROFILE_TWISTED, 4u, 2u, packs_k, 3u, twisted_k, 0u, &ck, &role, &pack, &member);
        CHECK(role == CP_ROLE_PACK, "twisted plan without twisted keys falls back to packs");

        uint32_t keys[CP_KEY_LIST_MAX];
        CHECK(cp_parse_u32_list(L"50025, 50028,50027", keys, CP_KEY_LIST_MAX) == 3u && keys[2] == 50027u, "key list parsed");
        CHECK(cp_parse_u32_list(L"0x10", keys, CP_KEY_LIST_MAX) == 1u && keys[0] == 16u, "hex key parsed");
        CHECK(cp_parse_u32_list(L"", keys, CP_KEY_LIST_MAX) == 0u, "empty list");
        CHECK(cp_parse_u32_list(L"12,abc", keys, CP_KEY_LIST_MAX) == 0u, "malformed list rejected");
        CHECK(cp_parse_u32_list(L"0", keys, CP_KEY_LIST_MAX) == 0u, "zero key rejected");
        CHECK(cp_parse_u32_list(L"1,2,3,4,5,6,7,8,9", keys, CP_KEY_LIST_MAX) == 0u, "too many keys rejected");
    }

    /* 12. PoC #2: track set, key set, hostility rule */
    {
        static CpTrackSet ts;
        memset(&ts, 0, sizeof(ts));
        CHECK(cp_track_add(&ts, 0u, 1u, CP_ROLE_PACK, 0, 10u) == NULL, "key 0 never tracked");
        CHECK(cp_track_add(&ts, 0x100u, 1u, CP_ROLE_NONE, 0, 10u) == NULL, "role NONE never tracked");
        CHECK(cp_track_add(&ts, 0x100u, 50025u, CP_ROLE_PACK, 0, 10u) != NULL, "track add");
        CHECK(cp_track_add(&ts, 0x100u, 50025u, CP_ROLE_PACK, 0, 11u) == &ts.e[0] && ts.count == 1, "track add is idempotent");
        cp_track_add(&ts, 0x101u, 53201u, CP_ROLE_TWISTED, 0, 12u);
        cp_track_add(&ts, 0x102u, 50011u, CP_ROLE_BOSS, 0, 13u);
        CHECK(cp_track_count(&ts, CP_ROLES_PURGE, CP_TRACK_ALIVE) == 2u, "two purge actors alive");
        CHECK(cp_track_mark_dead(&ts, 0x100u, 20u), "first death counts");
        CHECK(!cp_track_mark_dead(&ts, 0x100u, 21u), "repeated NotifyDead ignored");
        CHECK(!cp_track_mark_dead(&ts, 0x999u, 21u), "unknown key ignored");
        CHECK(!cp_track_mark_gone(&ts, 0x100u, 30u) && ts.e[0].state == CP_TRACK_DEAD && ts.e[0].removed, "dead body removed stays DEAD");
        CHECK(cp_track_mark_gone(&ts, 0x101u, 31u) && ts.e[1].state == CP_TRACK_GONE, "alive -> GONE when it vanishes");
        CHECK(cp_track_count(&ts, CP_ROLES_PURGE, CP_TRACK_ALIVE) == 0u, "purge complete");
        CHECK(cp_track_count(&ts, CP_ROLES_ALL, CP_TRACK_FREE) == 3u, "any-state count");
        CHECK(cp_track_compact(&ts) == 2u && ts.count == 1u && ts.e[0].key == 0x102u, "compact keeps unresolved-not-yet entries");
        for (uint32_t i = 0; i < CP_TRACK_MAX + 4u; ++i) cp_track_add(&ts, 0x1000u + i, 1u, CP_ROLE_PACK, 0, 1u);
        CHECK(ts.count == CP_TRACK_MAX, "track set capped");

        static volatile LONG ks[CP_KEYSET_SIZE], kr[CP_KEYSET_SIZE];
        bool all_in = true;
        for (uint32_t i = 1; i <= 2u * CP_TRACK_MAX; ++i)
            all_in = all_in && cp_keyset_insert(ks, kr, 0xC0000000u + i * 977u, (uint8_t)(1u + i % 3u));
        CHECK(all_in, "key set holds 2x the track capacity");
        bool all_found = true;
        for (uint32_t i = 1; i <= 2u * CP_TRACK_MAX; ++i)
            all_found = all_found && cp_keyset_role(ks, kr, 0xC0000000u + i * 977u) == (uint8_t)(1u + i % 3u);
        CHECK(all_found, "key set lookups");
        CHECK(cp_keyset_role(ks, kr, 0xA0000001u) == CP_ROLE_NONE, "unknown key -> NONE");
        CHECK(cp_keyset_role(ks, kr, 0u) == CP_ROLE_NONE, "key 0 -> NONE");
        cp_keyset_insert(ks, kr, 0xC0000000u + 977u, CP_ROLE_BOSS);
        CHECK(cp_keyset_role(ks, kr, 0xC0000000u + 977u) == CP_ROLE_BOSS, "re-insert updates the role");

        const uint32_t player = 0xA0000123u, npc = 0x80000042u, mob = 0xC0000001u, mob2 = 0xC0000002u;
        CHECK(cp_hostility_override(CP_ROLE_TWISTED, CP_ROLE_NONE, mob, player, true, true) == (int)CP_REL_ENEMY, "twisted vs player -> Enemy");
        CHECK(cp_hostility_override(CP_ROLE_NONE, CP_ROLE_TWISTED, player, mob, true, true) == (int)CP_REL_ENEMY, "player vs twisted -> Enemy");
        CHECK(cp_hostility_override(CP_ROLE_TWISTED, CP_ROLE_NONE, mob, player, false, true) == -1, "standard profile leaves soldiers vanilla");
        CHECK(cp_hostility_override(CP_ROLE_PACK, CP_ROLE_TWISTED, mob, mob2, true, true) == (int)CP_REL_ALLY, "warband allied");
        CHECK(cp_hostility_override(CP_ROLE_PACK, CP_ROLE_TWISTED, mob, mob2, true, false) == -1, "warband vanilla when disabled");
        CHECK(cp_hostility_override(CP_ROLE_PACK, CP_ROLE_NONE, mob, npc, true, true) == -1, "non-player NPCs untouched");
        CHECK(cp_hostility_override(CP_ROLE_BENCH, CP_ROLE_NONE, mob, player, true, true) == -1, "bench actors never forced");
        CHECK(cp_hostility_override(CP_ROLE_TEST, CP_ROLE_NONE, mob, player, true, true) == -1, "test actors never forced");
        CHECK(cp_hostility_override(CP_ROLE_NONE, CP_ROLE_NONE, npc, player, true, true) == -1, "MainField pairs untouched");
    }

    /* 13. PoC #2: run state machine, mailbox, start argument */
    {
        CpRunInputs in;
        memset(&in, 0, sizeof(in));
        in.phase = CP_RUN_SPAWNING; in.planned = 12; in.attempted = 5;
        CHECK(cp_run_next_phase(&in) == CP_RUN_SPAWNING, "spawning continues");
        in.attempted = 12; in.purge_tracked = 0;
        CHECK(cp_run_next_phase(&in) == CP_RUN_FAILED, "nothing tracked -> FAILED");
        in.purge_tracked = 10; in.purge_alive = 10;
        CHECK(cp_run_next_phase(&in) == CP_RUN_PURGE, "spawned -> PURGE");
        in.phase = CP_RUN_PURGE;
        CHECK(cp_run_next_phase(&in) == CP_RUN_PURGE, "purge waits for kills");
        in.purge_alive = 0;
        CHECK(cp_run_next_phase(&in) == CP_RUN_BOSS_PENDING, "purge done -> BOSS_PENDING");
        in.phase = CP_RUN_BOSS_PENDING;
        CHECK(cp_run_next_phase(&in) == CP_RUN_BOSS_PENDING, "waits for the boss attempt");
        in.boss_attempted = true;
        CHECK(cp_run_next_phase(&in) == CP_RUN_REWARD, "refused boss still tests the payout");
        in.boss_tracked = 1; in.boss_alive = 1;
        CHECK(cp_run_next_phase(&in) == CP_RUN_BOSS, "boss tracked -> BOSS");
        in.phase = CP_RUN_BOSS;
        CHECK(cp_run_next_phase(&in) == CP_RUN_BOSS, "boss alive");
        in.boss_alive = 0;
        CHECK(cp_run_next_phase(&in) == CP_RUN_FAILED, "boss vanished without death -> FAILED");
        in.boss_dead = 1;
        CHECK(cp_run_next_phase(&in) == CP_RUN_REWARD, "boss dead -> REWARD");
        in.phase = CP_RUN_REWARD;
        CHECK(cp_run_next_phase(&in) == CP_RUN_REWARD, "reward pending");
        in.reward_attempted = true;
        CHECK(cp_run_next_phase(&in) == CP_RUN_COMPLETE, "reward -> COMPLETE");
        in.phase = CP_RUN_PURGE; in.player_dead = true;
        CHECK(cp_run_next_phase(&in) == CP_RUN_FAILED, "player death fails the run");
        in.player_dead = false; in.timed_out = true;
        CHECK(cp_run_next_phase(&in) == CP_RUN_FAILED, "timeout fails the run");
        in.phase = CP_RUN_COMPLETE;
        CHECK(cp_run_next_phase(&in) == CP_RUN_COMPLETE, "COMPLETE is terminal");
        in.phase = CP_RUN_BENCH;
        CHECK(cp_run_next_phase(&in) == CP_RUN_BENCH, "BENCH is driven by the pump");
        CHECK(cp_run_phase_active(CP_RUN_BENCH) && cp_run_phase_active(CP_RUN_REWARD), "active phases");
        CHECK(!cp_run_phase_active(CP_RUN_IDLE) && !cp_run_phase_active(CP_RUN_COMPLETE) &&
              !cp_run_phase_active(CP_RUN_FAILED), "terminal phases inactive");

        in.now = 5000; in.phase_since = 2000; in.boss_delay_ms = 3000;
        CHECK(cp_boss_delay_elapsed(&in), "boss delay elapsed");
        in.now = 4999;
        CHECK(!cp_boss_delay_elapsed(&in), "boss delay pending");

        LONG word = cp_mailbox_pack(CP_CCMD_START, cp_start_arg(200u, CP_PROFILE_TWISTED));
        CHECK(cp_mailbox_cmd(word) == CP_CCMD_START, "mailbox command");
        CHECK(cp_start_arg_field(cp_mailbox_arg(word)) == 200u, "mailbox field 200");
        CHECK(cp_start_arg_profile(cp_mailbox_arg(word)) == CP_PROFILE_TWISTED, "mailbox profile");
        word = cp_mailbox_pack(CP_CCMD_BENCH, cp_start_arg(300u, 0u));
        CHECK(cp_mailbox_cmd(word) == CP_CCMD_BENCH && cp_start_arg_field(cp_mailbox_arg(word)) == 300u, "mailbox field 300");
        CHECK(word != 0, "every command word is nonzero");
        CHECK(strcmp(cp_run_phase_name(CP_RUN_BOSS_PENDING), "BOSS_PENDING") == 0, "phase names");
    }

    /* 14. Overlay bridge: combat fields */
    {
        CpOverlaySnapshot snap;
        memset(&snap, 0, sizeof(snap));
        CHECK(sizeof(snap.combat_phase_name) >= sizeof("BOSS_PENDING"), "phase name fits the snapshot");
        CpOverlayLaunchRequest lr;
        memset(&lr, 0, sizeof(lr));
        lr.action = CP_UI_ACTION_COMBAT_START;
        lr.run_profile = CP_RUN_PROFILE_TWISTED;
        CHECK(lr.action == 4u && (uint32_t)CP_RUN_PROFILE_TWISTED == (uint32_t)CP_PROFILE_TWISTED, "UI profile ids match");
        CHECK((uint32_t)CP_RUN_PROFILE_STANDARD == (uint32_t)CP_PROFILE_STANDARD, "UI standard profile id");
    }

    /* 15. Spawn verification harness: test roles, companions, follow-up reports, candidate selection */
    {
        const uint32_t player = 0xA0000123u, npc = 0x80000042u, mob = 0xC0000001u, mob2 = 0xC0000002u;
        CHECK(cp_hostility_override(CP_ROLE_TEST_HOSTILE, CP_ROLE_NONE, mob, player, false, true) == (int)CP_REL_ENEMY,
              "forced-hostile test actor vs player -> Enemy");
        CHECK(cp_hostility_override(CP_ROLE_NONE, CP_ROLE_TEST_HOSTILE, player, mob, false, true) == (int)CP_REL_ENEMY,
              "player vs forced-hostile test actor -> Enemy");
        CHECK(cp_hostility_override(CP_ROLE_TEST_HOSTILE, CP_ROLE_PACK, mob, mob2, false, true) == (int)CP_REL_ALLY,
              "forced-hostile test actor joins the warband");
        CHECK(cp_hostility_override(CP_ROLE_TEST_HOSTILE, CP_ROLE_NONE, mob, npc, false, true) == -1,
              "forced-hostile test actor leaves NPC relations vanilla");
        CHECK(cp_hostility_override(CP_ROLE_COMPANION, CP_ROLE_NONE, mob, player, true, true) == -1,
              "companions are never forced");
        CHECK(cp_hostility_override(CP_ROLE_COMPANION, CP_ROLE_PACK, mob, mob2, true, true) == -1,
              "companion vs pack stays vanilla");
        CHECK((CP_ROLES_ALL & CP_ROLE_BIT(CP_ROLE_COMPANION)) == 0u, "companions are outside CP_ROLES_ALL");
        CHECK((CP_ROLES_ALL & CP_ROLES_TEST) == CP_ROLES_TEST, "test roles are inside CP_ROLES_ALL");
        CHECK(CP_ROLE_BIT(CP_ROLE_COMPANION) != 0u && CP_ROLE_COMPANION < 32, "role bit fits the mask");
        CHECK(strcmp(cp_role_name(CP_ROLE_TEST_HOSTILE), "test-hostile") == 0 &&
              strcmp(cp_role_name(CP_ROLE_COMPANION), "companion") == 0, "new role names");

        static CpTrackSet ts;
        memset(&ts, 0, sizeof(ts));
        CpTracked *parent = cp_track_add(&ts, 0xB0100E95u, 50025u, CP_ROLE_PACK, 0, 1000u);
        CpTracked *comp = cp_track_add(&ts, 0xB0100E96u, 50025u, CP_ROLE_COMPANION, 0, 1000u);
        CHECK(parent && comp, "parent and companion tracked");
        if (parent && comp) {
            comp->parent_key = parent->key;
            CHECK(!cp_companion_should_leave(comp, parent, 5000u, 1000u), "companion stays while the parent lives");
            CHECK(!cp_companion_should_leave(parent, NULL, 5000u, 1000u), "the rule applies to companions only");
            cp_track_mark_dead(&ts, parent->key, 6000u);
            CHECK(!cp_companion_should_leave(comp, parent, 7000u, 1000u), "dead parent body still present: stay");
            cp_track_mark_gone(&ts, parent->key, 8000u);
            CHECK(parent->removed && parent->removed_tick == 8000u, "removal tick recorded");
            cp_track_mark_gone(&ts, parent->key, 8500u);
            CHECK(parent->removed_tick == 8000u, "removal tick kept on repeated polls");
            CHECK(!cp_companion_should_leave(comp, parent, 8999u, 1000u), "waits for the companion delay");
            CHECK(cp_companion_should_leave(comp, parent, 9000u, 1000u), "parent gone + delay -> leave");
            CHECK(cp_companion_should_leave(comp, NULL, 1u, 1000u), "orphan companion leaves");
            comp->leave_sent = 1;
            CHECK(!cp_companion_should_leave(comp, parent, 9500u, 1000u), "leave is sent once");
            CHECK(cp_track_count(&ts, CP_ROLES_ALL, CP_TRACK_ALIVE) == 0u, "companions never count as living run actors");

            CpTracked probe;
            memset(&probe, 0, sizeof(probe));
            probe.role = CP_ROLE_TEST_HOSTILE;
            probe.spawn_tick = 10000u;
            CHECK(cp_probe_due(&probe, true, 12999u) == 0u, "no report before 3 s");
            CHECK(cp_probe_due(&probe, true, 13000u) == 1u, "first report at 3 s");
            CHECK(cp_probe_due(&probe, false, 13000u) == 0u, "unobserved actors get no report");
            probe.probe_stage = 1;
            CHECK(cp_probe_due(&probe, true, 19999u) == 0u, "second report waits for 10 s");
            CHECK(cp_probe_due(&probe, true, 20000u) == 2u, "second report at 10 s");
            probe.probe_stage = 0;
            CHECK(cp_probe_due(&probe, true, 25000u) == 2u, "a late poll jumps to the final report");
            probe.probe_stage = 2;
            CHECK(cp_probe_due(&probe, true, 99999u) == 0u, "reports end after stage 2");
            probe.probe_stage = 0;
            probe.removed = 1;
            CHECK(cp_probe_due(&probe, true, 13000u) == 0u, "removed actors get no report");
        }

        CHECK(cp_test_index_wrap(0u, 0u) == 0u && cp_test_index_wrap(5u, 0u) == 0u, "empty list -> index 0");
        CHECK(cp_test_index_wrap(3u, 3u) == 0u && cp_test_index_wrap(4u, 3u) == 1u, "index wraps");
        CHECK(CP_TEST_SPAWN_MAX <= 16u, "candidate index fits the 4-bit mailbox argument");
        LONG word = cp_mailbox_pack(CP_CCMD_TEST, cp_start_arg(200u, CP_TEST_SPAWN_MAX - 1u));
        CHECK(cp_mailbox_cmd(word) == CP_CCMD_TEST && cp_start_arg_field(cp_mailbox_arg(word)) == 200u &&
              cp_start_arg_profile(cp_mailbox_arg(word)) == CP_TEST_SPAWN_MAX - 1u, "test spawn mailbox word");
        uint32_t keys[CP_TEST_SPAWN_MAX];
        CHECK(cp_parse_u32_list(L"1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16", keys, CP_TEST_SPAWN_MAX) == 16u,
              "16 test keys parsed");
        CHECK(cp_parse_u32_list(L"1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17", keys, CP_TEST_SPAWN_MAX) == 0u,
              "17 test keys rejected");

        CpOverlaySnapshot snap;
        memset(&snap, 0, sizeof(snap));
        CHECK(sizeof(snap.test_names[0]) >= sizeof("NHM_Hernand_Soldiers_OneHandSword_53201"), "candidate name fits");
        CpOverlayLaunchRequest lr;
        memset(&lr, 0, sizeof(lr));
        lr.action = CP_UI_ACTION_TEST_SPAWN;
        lr.test_index = 2u;
        CHECK(lr.action == 6u && lr.test_index == 2u, "test spawn UI action");
    }

    /* 16. Density test: profiles, plan cap, wave gate, frame clock, run HUD */
    {
        CHECK(cp_profile_is_density(CP_PROFILE_DENSITY) && cp_profile_is_density(CP_PROFILE_STRESS) &&
              !cp_profile_is_density(CP_PROFILE_STANDARD) && !cp_profile_is_density(CP_PROFILE_TWISTED),
              "density profiles");
        CHECK(strcmp(cp_profile_name(CP_PROFILE_DENSITY), "density") == 0 &&
              strcmp(cp_profile_name(CP_PROFILE_STRESS), "stress") == 0 && strcmp(cp_profile_name(9u), "?") == 0,
              "profile names");
        CHECK((uint32_t)CP_RUN_PROFILE_DENSITY == (uint32_t)CP_PROFILE_DENSITY &&
              (uint32_t)CP_RUN_PROFILE_STRESS == (uint32_t)CP_PROFILE_STRESS, "UI density profile ids match");
        LONG word = cp_mailbox_pack(CP_CCMD_START, cp_start_arg(300u, CP_PROFILE_STRESS));
        CHECK(cp_start_arg_field(cp_mailbox_arg(word)) == 300u &&
              cp_start_arg_profile(cp_mailbox_arg(word)) == CP_PROFILE_STRESS, "stress start word");

        /* Capacity: the largest plan plus one companion each and the reserve fits the track set; the key set is
         * twice the track set (open addressing stays under half full). */
        CHECK(cp_run_plan_cap(0u) >= CP_DENSITY_TOTAL_MAX, "an empty track set holds the largest plan");
        CHECK(2u * CP_DENSITY_TOTAL_MAX + CP_TRACK_RESERVE <= CP_TRACK_MAX, "plan + companions + reserve fit");
        CHECK(CP_KEYSET_SIZE >= 2u * CP_TRACK_MAX, "key set is at least twice the track set");
        CHECK(cp_run_plan_cap(CP_TRACK_MAX) == 0u && cp_run_plan_cap(CP_TRACK_MAX - CP_TRACK_RESERVE) == 0u,
              "a full track set plans nothing");
        CHECK(cp_run_plan_cap(100u) == (CP_TRACK_MAX - 100u - CP_TRACK_RESERVE) / 2u, "plan cap leaves room for companions");
        CHECK(CP_DEATH_RING_SIZE >= CP_DENSITY_WAVE_MAX * 4u, "death ring holds several waves of deaths");

        CHECK(cp_density_waves(238u, 24u) == 10u && cp_density_waves(300u, 24u) == 13u, "238 -> 10 packs, 300 -> 13");
        CHECK(cp_density_waves(24u, 24u) == 1u && cp_density_waves(0u, 24u) == 0u && cp_density_waves(5u, 0u) == 0u,
              "pack count edges");

        /* Gate: packs of 24, the next one when at most 2 are left alive. */
        const uint32_t room = CP_TRACK_MAX;
        CHECK(cp_density_wave_gate(0u, 24u, 2u, room, 60u, 15u, 1000u, 0u) == CP_WAVE_GO, "first pack goes");
        CHECK(cp_density_wave_gate(0u, 24u, 2u, room, 60u, 15u, 1000u, 3000u) == CP_WAVE_WAIT_GAP, "gap holds the pack");
        CHECK(cp_density_wave_gate(3u, 24u, 2u, room, 60u, 15u, 5000u, 3000u) == CP_WAVE_WAIT_ALIVE, "3 left: wait");
        CHECK(cp_density_wave_gate(2u, 24u, 2u, room, 60u, 15u, 5000u, 3000u) == CP_WAVE_GO, "2 left: next pack");
        CHECK(cp_density_wave_gate(0u, 24u, 0u, room, 60u, 15u, 5000u, 3000u) == CP_WAVE_GO &&
              cp_density_wave_gate(1u, 24u, 0u, room, 60u, 15u, 5000u, 3000u) == CP_WAVE_WAIT_ALIVE,
              "NextWaveAt=0 waits for a clear field");
        CHECK(cp_density_wave_gate(2u, 24u, 2u, room, 10u, 15u, 5000u, 3000u) == CP_WAVE_WAIT_FPS, "low fps holds the pack");
        CHECK(cp_density_wave_gate(0u, 24u, 2u, room, 10u, 15u, 5000u, 3000u) == CP_WAVE_GO,
              "low fps with none of ours alive does not hold");
        CHECK(cp_density_wave_gate(2u, 24u, 2u, room, 0u, 15u, 5000u, 3000u) == CP_WAVE_GO, "no fps sample yet: go");
        CHECK(cp_density_wave_gate(2u, 24u, 2u, room, 10u, 0u, 5000u, 3000u) == CP_WAVE_GO, "MinFps=0 never waits");
        CHECK(cp_density_wave_gate(0u, 24u, 2u, 2u * 24u + CP_TRACK_RESERVE - 1u, 60u, 15u, 5000u, 0u) == CP_WAVE_NO_ROOM,
              "no room for the pack and its companions");
        CHECK(cp_density_wave_gate(0u, 24u, 2u, 2u * 24u + CP_TRACK_RESERVE, 60u, 15u, 5000u, 0u) == CP_WAVE_GO,
              "exactly enough room");
        CHECK(strcmp(cp_wave_gate_name(CP_WAVE_WAIT_FPS), "low fps") == 0 && strcmp(cp_wave_gate_name(99), "?") == 0,
              "gate names");

        /* Whole run, one kill at a time: 238 in packs of 24, each pack only once 2 or fewer are left. */
        {
            uint32_t total = 238u, size = 24u, next_at = 2u, spawned = 0u, alive = 0u, packs = 0u, peak = 0u;
            uint32_t worst_start = 0u;
            while (spawned < total || alive > 0u) {
                if (spawned < total && cp_density_wave_gate(alive, size, next_at, room, 60u, 15u, 0u, 0u) == CP_WAVE_GO) {
                    if (alive > worst_start) worst_start = alive;
                    uint32_t n = total - spawned < size ? total - spawned : size;
                    spawned += n;
                    alive += n;
                    ++packs;
                    if (alive > peak) peak = alive;
                } else {
                    --alive;
                }
            }
            CHECK(packs == cp_density_waves(total, size) && packs == 10u, "simulated run: 10 packs");
            CHECK(worst_start <= next_at, "simulated run: every pack starts with at most 2 left");
            CHECK(peak == size + next_at, "simulated run: at most 26 alive at once");
        }

        /* Density plan: every entry is a pack actor; pack p = i / pack size. */
        const uint32_t packs_k[3] = {50025u, 50028u, 50027u};
        const uint32_t twisted_k[3] = {53201u, 53202u, 53228u};
        uint32_t ck = 0, member = 0;
        uint8_t role = 0, pack = 0;
        bool all_pack = true;
        for (uint32_t i = 0; i < 300u; ++i) {
            cp_plan_spawn(i, CP_PROFILE_STRESS, 24u, 2u, packs_k, 3u, twisted_k, 3u, &ck, &role, &pack, &member);
            all_pack = all_pack && role == CP_ROLE_PACK && ck != 0u && pack == (uint8_t)(i / 24u) && member == i % 24u;
        }
        CHECK(all_pack, "density plan: 300 pack actors, pack index and member");
        float off[3];
        float min_r = 1e9f, max_r = 0.0f, min_gap = 1e9f;
        for (uint32_t p = 0; p < 13u; ++p) {
            float prev[3] = {0.0f, 0.0f, 0.0f};
            for (uint32_t m = 0; m < 24u; ++m) {
                cp_pack_member_offset(6u, 24u, p, m, 14.0f, 6.0f, 0.5f, off);
                float r = sqrtf(off[0] * off[0] + off[2] * off[2]);
                if (r < min_r) min_r = r;
                if (r > max_r) max_r = r;
                if (m) {
                    float gx = off[0] - prev[0], gz = off[2] - prev[2];
                    float g = sqrtf(gx * gx + gz * gz);
                    if (g < min_gap) min_gap = g;
                }
                memcpy(prev, off, sizeof(prev));
            }
        }
        CHECK(min_r >= 7.9f && max_r <= 20.1f, "packs stay within radius +- spread");
        CHECK(min_gap >= 1.5f, "24 members stand at least 1.5 m apart");

        CpFrameStats fs;
        memset(&fs, 0, sizeof(fs));
        const uint64_t freq = 1000000u;          /* 1 tick = 1 us */
        CHECK(!cp_frame_stats_tick(&fs, 5000000u, freq), "first frame starts the window");
        bool closed = false;
        uint64_t t = 5000000u;
        for (int i = 0; i < 59 && !closed; ++i) {
            t += (i == 30) ? 50000u : 16000u;    /* one 50 ms hitch */
            closed = cp_frame_stats_tick(&fs, t, freq);
        }
        CHECK(!closed, "window still open below one second");
        t += 100000u;
        CHECK(cp_frame_stats_tick(&fs, t, freq), "window closes after one second");
        CHECK(fs.fps >= 55u && fs.fps <= 61u, "about 60 frames in the window");
        CHECK(fs.worst_us == 100000u, "worst frame interval measured");
        CHECK(!cp_frame_stats_tick(&fs, t - 10u, freq) && fs.frames == 0u, "clock going backwards restarts");
        CHECK(!cp_frame_stats_tick(NULL, t, freq) && !cp_frame_stats_tick(&fs, t, 0u), "bad input ignored");

        CHECK(cp_run_remaining(238, 100, 3, 0) == 135 && cp_run_remaining(238, 238, 0, 0) == 0 &&
              cp_run_remaining(10, 9, 5, 0) == 0, "remaining = planned - slain - vanished, never negative");
        CHECK(cp_run_remaining(300, 280, 0, 20) == 0 && cp_run_remaining(300, 200, 2, 8) == 90,
              "refused spawns are not left to kill");
        CpOverlaySnapshot s;
        memset(&s, 0, sizeof(s));
        s.combat_enabled = 1u; s.hud_enabled = 1u; s.field_key = 200u; s.combat_phase = CP_RUN_PURGE;
        CHECK(cp_run_hud_visible(&s), "HUD shows during a run in Field 200");
        s.field_key = 1u;
        CHECK(!cp_run_hud_visible(&s), "HUD never shows in MainField");
        s.field_key = 300u; s.combat_phase = CP_RUN_BENCH;
        CHECK(cp_run_hud_visible(&s), "HUD shows during a bench in Field 300");
        s.combat_phase = CP_RUN_IDLE;
        CHECK(!cp_run_hud_visible(&s), "HUD hidden while idle");
        s.combat_phase = CP_RUN_COMPLETE; s.combat_phase_age_ms = CP_RUN_HUD_LINGER_MS - 1u;
        CHECK(cp_run_hud_visible(&s), "HUD lingers after the run ends");
        s.combat_phase_age_ms = CP_RUN_HUD_LINGER_MS;
        CHECK(!cp_run_hud_visible(&s), "HUD hides after the linger time");
        s.combat_phase = CP_RUN_SPAWNING; s.hud_enabled = 0u;
        CHECK(!cp_run_hud_visible(&s), "RunHud=0 hides the HUD");
        s.hud_enabled = 1u; s.combat_enabled = 0u;
        CHECK(!cp_run_hud_visible(&s) && !cp_run_hud_visible(NULL), "combat off / no snapshot hides the HUD");
        CHECK(cp_run_phase_is_live(CP_RUN_REWARD) && !cp_run_phase_is_live(CP_RUN_FAILED), "live phases match the run");
    }

    if (failures) {
        fprintf(stderr, "SELFTEST FAILED (%d failures)\n", failures);
        return 1;
    }
    printf("SELFTEST PASSED (all checks ok)\n");
    return 0;
}
