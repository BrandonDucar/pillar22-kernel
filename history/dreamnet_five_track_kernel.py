"""
Pillar 22: Five-Track Unified DreamNet Ecosystem Kernel (Tracks A + B + C + D + E).
Pure Python standard library only ($0.00, zero external dependencies).
"""

import hashlib
import json
import math
from typing import Dict, List, Tuple


# ---------------------------------------------------------------------------
# Track A-1 (Audited Discovery e-BH) + Track A-4 (Mahadev Commit-Before-Challenge)
# ---------------------------------------------------------------------------
def mahadev_commit_artifact(claims: Dict[str, object]) -> str:
    canonical = json.dumps(claims, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def mahadev_audit_basis_challenge(commitment_sha256: str, round_idx: int, nonce: str) -> str:
    """Draws deterministic unpredictable audit basis AFTER commitment is sealed."""
    digest = hashlib.sha256(f"{commitment_sha256}:{round_idx}:{nonce}".encode("utf-8")).digest()
    return "Z_EXEC" if (digest[0] & 1) == 0 else "X_CANARY"


def ebh_fdr_select(e_values: List[float], alpha: float = 0.05) -> Dict[str, object]:
    """
    Wang & Ramdas e-BH procedure: controls FDR <= alpha under arbitrary dependence
    across correlated LLM judges or adaptive Track A-1 re-audit rounds.
    Reject top k* ordered e_(1) >= ... >= e_(k) where e_(k) >= M / (alpha * k).
    """
    m = len(e_values)
    if m == 0:
        return {"k_star": 0, "rejected_indices": []}
    indexed = sorted(enumerate(e_values), key=lambda kv: kv[1], reverse=True)
    k_star = 0
    for rank_1, (_, ev) in enumerate(indexed, start=1):
        threshold = m / (alpha * rank_1)
        if ev >= threshold:
            k_star = rank_1
    rejected = sorted(idx for idx, _ in indexed[:k_star])
    return {"k_star": k_star, "rejected_indices": rejected}


# ---------------------------------------------------------------------------
# Track A-2 (CoMO Zero-Replay LOO Counterfactual Handoff Credit)
# ---------------------------------------------------------------------------
def como_zero_replay_credit(team_rewards: List[float], baseline_loo: bool = True) -> List[float]:
    """
    Leave-one-out counterfactual marginal utility credit C_k = R_k - E_{j != k}[R_j]
    (unbiased baseline subtraction without extra simulator rollouts).
    """
    n = len(team_rewards)
    if n < 2 or not baseline_loo:
        return list(team_rewards)
    total = sum(team_rewards)
    return [round(r - ((total - r) / (n - 1)), 6) for r in team_rewards]


# ---------------------------------------------------------------------------
# Track B/C (U-Pb Concordia Dual-Clock Tamper / Rollback Detection)
# ---------------------------------------------------------------------------
def verify_concordia_dual_clock(
    local_seq: int,
    local_utc_s: int,
    witness_seq: int,
    witness_utc_s: int,
    max_clock_skew_s: int = 300,
) -> Tuple[bool, str]:
    """
    Analogous to U-Pb (206Pb/238U vs 207Pb/235U) concordia tamper detection:
    if local seq lags off-box muse witness OR timestamps diverge beyond skew, fail closed.
    """
    if local_seq < witness_seq:
        return False, f"DISCORDANT_ROLLBACK_DETECTED:local_{local_seq}_lt_witness_{witness_seq}"
    if abs(local_utc_s - witness_utc_s) > max_clock_skew_s and local_seq == witness_seq:
        return False, f"DISCORDANT_CLOCK_SKEW_DETECTED:{abs(local_utc_s - witness_utc_s)}s"
    return True, "CONCORDANT_DUAL_CLOCK_OK"


# ---------------------------------------------------------------------------
# Track D (Ames CBF-QP Forward-Invariant Mesh Resource Safety Filter)
# ---------------------------------------------------------------------------
def ames_cbf_mesh_safety_filter(
    state: Dict[str, float],
    u_nom: Dict[str, float],
    dt: float = 1.0,
    alpha: float = 1.0,
) -> Dict[str, object]:
    """
    Enforces forward invariance h_i(x) >= 0 over operational mesh state:
      - spend_usd <= 0.00          -> h_spend = 0.00 - spend_usd >= 0
      - dropbox_pct <= 75.0        -> h_dbx   = 75.0 - dropbox_pct >= 0
      - frontieror_runs <= 4.0     -> h_for   = 4.0 - frontieror_runs >= 0
      - loyal_chars <= 4500.0      -> h_loyal = 4500.0 - loyal_chars >= 0
    Projects each proposed rate delta u_nom onto exact CBF constraint:
      -u_i + alpha * h_i(x) / dt >= 0  -> u_i <= alpha * h_i(x) / dt (and >= -x_i/dt).
    """
    caps = {
        "spend_usd": 0.00,
        "dropbox_pct": 75.0,
        "frontieror_runs": 4.0,
        "loyal_chars": 4500.0,
    }
    u_safe: Dict[str, float] = {}
    interventions: List[str] = []

    for key, cap in caps.items():
        x_val = float(state.get(key, 0.0))
        h_val = cap - x_val
        u_max = (alpha * h_val) / dt
        u_min = -x_val / dt
        raw_u = float(u_nom.get(key, 0.0))
        proj_u = min(max(raw_u, u_min), u_max)
        if abs(proj_u - raw_u) > 1e-12:
            interventions.append(f"CBF_CLAMP:{key}:{raw_u}->{round(proj_u, 4)}")
        u_safe[key] = round(proj_u, 6)

    next_state = {k: round(float(state.get(k, 0.0)) + dt * u_safe[k], 6) for k in caps}
    return {"u_safe": u_safe, "next_state": next_state, "interventions": interventions}


# ---------------------------------------------------------------------------
# Track E (GB10 Roofline + In-Flight Batch + NIM C11-F2 Scheduler)
# ---------------------------------------------------------------------------
BURN_ORDER = ("gb10_local", "loyal", "nim_free", "gemini_api", "openrouter_free", "openrouter_paid")
DEFAULT_ORIGINS = {
    "gb10_local": "http://127.0.0.1:8000",
    "loyal": "http://127.0.0.1:11434",
    "nim_free": "https://integrate.api.nvidia.com",
    "gemini_api": "https://generativelanguage.googleapis.com",
    "openrouter_free": "https://openrouter.ai",
    "openrouter_paid": "https://openrouter.ai",
}


def schedule_dreamnet_job(
    job: Dict[str, object],
    lanes: List[Dict[str, object]],
    keys_by_tier: Dict[str, str],
    mesh_state: Dict[str, float],
) -> Dict[str, object]:
    """Unified 5-Track dispatch: commitment -> dual-clock -> CBF -> Track E lane & C11-F2 check."""
    # 1. Track A-4 commit
    commit_hex = mahadev_commit_artifact({"job_id": job["job_id"], "claims": job["claims"]})
    basis = mahadev_audit_basis_challenge(commit_hex, int(job.get("round", 0)), str(job.get("nonce", "0")))

    # 2. Track B/C concordia dual-clock verification
    clk_ok, clk_msg = verify_concordia_dual_clock(
        int(job["local_seq"]), int(job["local_utc_s"]), int(job["witness_seq"]), int(job["witness_utc_s"])
    )
    if not clk_ok:
        return {"status": "QUARANTINED", "reason": clk_msg, "commit": commit_hex, "basis": basis}

    # 3. Track D CBF-QP mesh safety barrier
    cbf = ames_cbf_mesh_safety_filter(
        mesh_state,
        {"spend_usd": float(job.get("proposed_spend_usd", 0.0)), "loyal_chars": float(job.get("prompt_chars", 0)) - mesh_state.get("loyal_chars", 0.0)},
    )
    spend_blocked = cbf["next_state"]["spend_usd"] > 0.0 or float(job.get("proposed_spend_usd", 0.0)) > 0.0

    # 4. Track E scheduling with C11-F2 key isolation & GB10 roofline throughput check
    rank = {t: i for i, t in enumerate(BURN_ORDER)}
    for lane in sorted(lanes, key=lambda s: rank.get(str(s["tier"]), 99)):
        tier = str(lane["tier"])
        if tier == "openrouter_paid":
            continue  # $0.00 fence
        if tier == "loyal" and int(job.get("prompt_chars", 0)) > 4500:
            continue  # Verity GVQ 4500-char Loyal gate
        if not lane.get("ready", False):
            continue
        origin = str(lane.get("origin", DEFAULT_ORIGINS[tier]))
        if not origin.startswith(DEFAULT_ORIGINS[tier]):
            continue  # C11-F2 cross-origin key isolation
        if tier not in ("gb10_local", "loyal") and not keys_by_tier.get(tier):
            continue
        if tier == "nim_free" and not job.get("thinking_disabled_in_ctk", False):
            continue  # Prevent NIM 400 / Gourami stall
        est_tok_s = round((273.0 * 0.70) / max(0.5, float(lane.get("active_gb", 6.0))), 2) if tier == "gb10_local" else lane.get("est_tok_s", 14.2)
        return {
            "status": "DISPATCHED",
            "selected_tier": tier,
            "commit": commit_hex,
            "basis": basis,
            "spend_blocked_by_cbf": spend_blocked,
            "cbf_interventions": cbf["interventions"],
            "est_tok_s": est_tok_s,
        }

    return {"status": "NO_SAFE_LANE", "commit": commit_hex, "basis": basis, "cbf_interventions": cbf["interventions"]}
