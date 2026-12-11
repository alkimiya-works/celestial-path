/* Native unit tests for Celestial Path PoC #1 pure helpers and ABI layouts. */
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

    if (failures) {
        fprintf(stderr, "SELFTEST FAILED (%d failures)\n", failures);
        return 1;
    }
    printf("SELFTEST PASSED (all checks ok)\n");
    return 0;
}
