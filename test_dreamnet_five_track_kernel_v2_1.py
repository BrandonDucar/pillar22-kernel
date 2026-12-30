import unittest

from dreamnet_five_track_kernel_v2_1 import (
    ames_cbf_mesh_safety_filter,
    como_zero_replay_credit,
    ebh_fdr_select,
    mahadev_audit_basis_challenge,
    mahadev_commit_artifact,
    schedule_dreamnet_job,
    verify_concordia_dual_clock,
)


class TestDreamNetFiveTrackKernelV21(unittest.TestCase):
    def test_01_track_a1_a4_commit_basis_and_ebh_fdr(self):
        c1 = mahadev_commit_artifact({"job": "P22", "claims": [1, 2]})
        c2 = mahadev_commit_artifact({"job": "P22", "claims": [1, 3]})
        self.assertNotEqual(c1, c2)
        b = mahadev_audit_basis_challenge(c1, 0, "seed-9")
        self.assertIn(b, ("Z_EXEC", "X_CANARY"))
        res = ebh_fdr_select([5.0, 90.0, 2.0, 45.0], alpha=0.05)
        self.assertEqual(res["k_star"], 2)
        self.assertEqual(res["rejected_indices"], [1, 3])

    def test_02_track_a2_como_zero_replay_credit(self):
        credits = como_zero_replay_credit([0.9, 0.5, 0.4])
        self.assertAlmostEqual(sum(credits), 0.0, places=5)
        self.assertGreater(credits[0], 0.4)

    def test_03_track_bc_concordia_dual_clock_catches_rollback(self):
        self.assertFalse(verify_concordia_dual_clock(41, 1000, 42, 1000)[0])
        self.assertFalse(verify_concordia_dual_clock(42, 2000, 42, 1000, max_clock_skew_s=300)[0])
        self.assertTrue(verify_concordia_dual_clock(43, 1050, 42, 1000)[0])

    def test_04_track_d_ames_cbf_blocks_spend_and_dropbox_overflow(self):
        state = {"spend_usd": 0.0, "dropbox_pct": 72.0, "frontieror_runs": 4.0, "loyal_chars": 4000.0}
        u_nom = {"spend_usd": 5.0, "dropbox_pct": 8.0, "frontieror_runs": 1.0, "loyal_chars": 1000.0}
        res = ames_cbf_mesh_safety_filter(state, u_nom, dt=1.0, alpha=1.0)
        self.assertEqual(res["next_state"]["spend_usd"], 0.0)
        self.assertLessEqual(res["next_state"]["dropbox_pct"], 75.0)
        self.assertLessEqual(res["next_state"]["frontieror_runs"], 4.0)
        self.assertLessEqual(res["next_state"]["loyal_chars"], 4500.0)

    def test_05_track_e_unified_scheduler_gb10_and_c11_f2_failover(self):
        job = {
            "job_id": "J-22", "claims": ["cbf_safe", "ebh_pass"],
            "local_seq": 12, "local_utc_s": 1000, "witness_seq": 12, "witness_utc_s": 1005,
            "prompt_chars": 5200, "proposed_spend_usd": 0.0, "thinking_disabled_in_ctk": True,
        }
        lanes = [
            {"tier": "gb10_local", "ready": False, "active_gb": 6.0},
            {"tier": "loyal", "ready": True},
            {"tier": "nim_free", "ready": True, "origin": "https://evil-mirror.example"},
            {"tier": "gemini_api", "ready": True},
        ]
        res = schedule_dreamnet_job(job, lanes, {"nim_free": "k1", "gemini_api": "k2"}, {"spend_usd": 0.0, "loyal_chars": 0.0})
        self.assertEqual(res["status"], "DISPATCHED")
        self.assertEqual(res["selected_tier"], "gemini_api")

    def test_06_unified_scheduler_quarantines_rollback_and_runs_gb10_moe(self):
        bad_job = {"job_id": "J-RB", "claims": [], "local_seq": 10, "local_utc_s": 100, "witness_seq": 11, "witness_utc_s": 100}
        self.assertEqual(schedule_dreamnet_job(bad_job, [], {}, {})["status"], "QUARANTINED")
        gb10_job = {"job_id": "J-GB10", "claims": ["ok"], "local_seq": 12, "local_utc_s": 100, "witness_seq": 12, "witness_utc_s": 100, "prompt_chars": 8000}
        res = schedule_dreamnet_job(gb10_job, [{"tier": "gb10_local", "ready": True, "active_gb": 6.0}], {}, {"spend_usd": 0.0})
        self.assertEqual(res["selected_tier"], "gb10_local")
        self.assertAlmostEqual(res["est_tok_s"], 31.85, places=2)

    def test_07_k04_defense_blocks_suffix_port_and_userinfo_origin_spoofs(self):
        job = {
            "job_id": "J-K04", "claims": ["c11f2"],
            "local_seq": 12, "local_utc_s": 1000, "witness_seq": 12, "witness_utc_s": 1000,
            "prompt_chars": 500, "proposed_spend_usd": 0.0, "thinking_disabled_in_ctk": True,
        }
        spoofed_lanes = [
            {"tier": "nim_free", "ready": True, "origin": "https://integrate.api.nvidia.com.attacker.tld/v1"},
            {"tier": "nim_free", "ready": True, "origin": "https://integrate.api.nvidia.com:8443/v1"},
            {"tier": "nim_free", "ready": True, "origin": "https://integrate.api.nvidia.com@evil.example/v1"},
        ]
        res = schedule_dreamnet_job(job, spoofed_lanes, {"nim_free": "k1"}, {"spend_usd": 0.0})
        self.assertEqual(res["status"], "NO_SAFE_LANE")

    def test_08_k01_defense_fails_closed_cbf_blocked_on_spend_or_breached_state(self):
        base_job = {
            "job_id": "J-K01", "claims": ["cbf"], "local_seq": 12, "local_utc_s": 1000,
            "witness_seq": 12, "witness_utc_s": 1000, "prompt_chars": 400, "proposed_spend_usd": 5.0,
        }
        lanes = [{"tier": "gemini_api", "ready": True}]
        res1 = schedule_dreamnet_job(base_job, lanes, {"gemini_api": "k"}, {"spend_usd": 0.0})
        self.assertEqual(res1["status"], "CBF_BLOCKED")

        breached_state = {"spend_usd": 0.0, "dropbox_pct": 82.0, "frontieror_runs": 6.0, "loyal_chars": 4800.0}
        clean_job = dict(base_job, proposed_spend_usd=0.0)
        res2 = schedule_dreamnet_job(clean_job, lanes, {"gemini_api": "k"}, breached_state)
        self.assertEqual(res2["status"], "CBF_BLOCKED")

    def test_09_k05_defense_catches_utc_skew_even_when_local_seq_exceeds_witness(self):
        ok, msg = verify_concordia_dual_clock(43, 99999, 42, 1000, max_clock_skew_s=300)
        self.assertFalse(ok)
        self.assertTrue(msg.startswith("DISCORDANT_CLOCK_SKEW_DETECTED"))

    def test_10_g0w_malformed_port_fails_closed_without_raising_value_error(self):
        job = {
            "job_id": "J-G0W", "claims": ["malformed_port"],
            "local_seq": 12, "local_utc_s": 1000, "witness_seq": 12, "witness_utc_s": 1000,
            "prompt_chars": 500, "proposed_spend_usd": 0.0, "thinking_disabled_in_ctk": True,
        }
        malformed_lanes = [
            {"tier": "nim_free", "ready": True, "origin": "https://integrate.api.nvidia.com:abc/v1"},
            {"tier": "nim_free", "ready": True, "origin": "https://integrate.api.nvidia.com:99999/v1"},
            {"tier": "nim_free", "ready": True, "origin": "http://[::1"},
        ]
        res = schedule_dreamnet_job(job, malformed_lanes, {"nim_free": "k1"}, {"spend_usd": 0.0})
        self.assertEqual(res["status"], "NO_SAFE_LANE")


if __name__ == "__main__":
    unittest.main()
