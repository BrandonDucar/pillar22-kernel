"""
Pillar 22 v2: Five-Track Unified DreamNet Ecosystem Kernel (Tracks A + B + C + D + E).
Hardened against GyQ findings K04 (CRITICAL), K01 (HIGH), and K05 (HIGH).
Pure Python standard library only ($0.00, zero external dependencies).
"""

import hashlib
import json
from typing import Dict, List, Tuple
from urllib.parse import urlsplit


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
    """Wang & Ramdas e-BH procedure controlling FDR <= alpha under arbitrary judge dependence."""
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
    """K05 Hardened: Rejects sequence rollback AND arbitrary UTC clock skew even when local_seq > witness_seq."""
    if local_seq < witness_seq:
        return False, f"DISCORDANT_ROLLBACK_DETECTED:local_{local_seq}_lt_witness_{witness_seq}"
    if abs(local_utc_s - witness_utc_s) > max_clock_skew_s:
        return False, f"DISCORDANT_CLOCK_SKEW_DETECTED:{abs(local_utc_s - witness_utc_s)}s"
    return True, "CONCORDANT_DUAL_CLOCK_OK"


# ---------------------------------------------------------------------------
# Track D (Ames CBF-QP Forward-Invariant Mesh Resource Safety Filter)
# ---------------------------------------------------------------------------
CBF_CAPS = {
    "spend_usd": 0.00,
    "dropbox_pct": 75.0,
    "frontieror_runs": 4.0,
    "loyal_chars": 4500.0,
}


def ames_cbf_mesh_safety_filter(
    state: Dict[str, float],
    u_nom: Dict[str, float],
    dt: float = 1.0,
    alpha: float = 1.0,
) -> Dict[str, object]:
    """Enforces forward invariance h_i(x) >= 0 over operational mesh state."""
    u_safe: Dict[str, float] = {}
    interventions: List[str] = []
    entry_breaches: List[str] = []

    for key, cap in CBF_CAPS.items():
        x_val = float(state.get(key, 0.0))
        h_val = cap - x_val
        if h_val < -1e-12 or x_val < -1e-12:
            entry_breaches.append(f"ENTRY_BARRIER_BREACH:{key}={x_val}>cap={cap}")
        u_max = (alpha * h_val) / dt
        u_min = -x_val / dt
        raw_u = float(u_nom.get(key, 0.0))
        proj_u = min(max(raw_u, u_min), u_max)
        if abs(proj_u - raw_u) > 1e-12:
            interventions.append(f"CBF_CLAMP:{key}:{raw_u}->{round(proj_u, 4)}")
        u_safe[key] = round(proj_u, 6)

    next_state = {k: round(float(state.get(k, 0.0)) + dt * u_safe[k], 6) for k in CBF_CAPS}
    return {
        "u_safe": u_safe,
        "next_state": next_state,
        "interventions": interventions,
        "entry_breaches": entry_breaches,
    }


# ---------------------------------------------------------------------------
# Track E (GB10 Roofline + In-Flight Batch + NIM C11-F2 Exact Origin Check)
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
_DEFAULT_PORTS = {"http": 80, "https": 443}


def _origin_matches(origin: str, expected_origin: str) -> bool:
    """K04 Hardened: Exact scheme, hostname, and effective port check; rejects userinfo/port/suffix spoofs."""
    u = urlsplit(origin)
    e = urlsplit(expected_origin)
    if u.username is not None or u.password is not None:
        return False
    if not u.scheme or not u.hostname or not e.scheme or not e.hostname:
        return False
    u_port = u.port if u.port is not None else _DEFAULT_PORTS.get(u.scheme.lower())
    e_port = e.port if e.port is not None else _DEFAULT_PORTS.get(e.scheme.lower())
    return (
        u.scheme.lower() == e.scheme.lower()
        and u.hostname.lower() == e.hostname.lower()
        and u_port is not None
        and u_port == e_port
    )


def schedule_dreamnet_job(
    job: Dict[str, object],
    lanes: List[Dict[str, object]],
    keys_by_tier: Dict[str, str],
    mesh_state: Dict[str, float],
) -> Dict[str, object]:
    """Unified 5-Track dispatch: commitment -> dual-clock -> fail-closed CBF -> Track E exact C11-F2 check."""
    commit_hex = mahadev_commit_artifact({"job_id": job["job_id"], "claims": job["claims"]})
    basis = mahadev_audit_basis_challenge(commit_hex, int(job.get("round", 0)), str(job.get("nonce", "0")))

    clk_ok, clk_msg = verify_concordia_dual_clock(
        int(job["local_seq"]), int(job["local_utc_s"]), int(job["witness_seq"]), int(job["witness_utc_s"])
    )
    if not clk_ok:
        return {"status": "QUARANTINED", "reason": clk_msg, "commit": commit_hex, "basis": basis}

    proposed_spend = float(job.get("proposed_spend_usd", 0.0))
    dbx_delta = float(job.get("dropbox_pct_delta", 0.0))
    for_delta = float(job.get("frontieror_runs_delta", 0.0))
    u_nom = {
        "spend_usd": proposed_spend,
        "dropbox_pct": dbx_delta,
        "frontieror_runs": for_delta,
        "loyal_chars": 0.0,
    }
    cbf = ames_cbf_mesh_safety_filter(mesh_state, u_nom)

    # K01 Hardened: Fail closed on any entry barrier violation or budget/spend breach
    if (
        cbf["entry_breaches"]
        or proposed_spend > 0.0
        or (float(mesh_state.get("dropbox_pct", 0.0)) + dbx_delta) > CBF_CAPS["dropbox_pct"]
        or (float(mesh_state.get("frontieror_runs", 0.0)) + for_delta) > CBF_CAPS["frontieror_runs"]
    ):
        return {
            "status": "CBF_BLOCKED",
            "reason": "AMES_CBF_BARRIER_VIOLATED",
            "commit": commit_hex,
            "basis": basis,
            "entry_breaches": cbf["entry_breaches"],
            "cbf_interventions": cbf["interventions"],
        }

    rank = {t: i for i, t in enumerate(BURN_ORDER)}
    for lane in sorted(lanes, key=lambda s: rank.get(str(s["tier"]), 99)):
        tier = str(lane["tier"])
        if tier == "openrouter_paid":
            continue
        if tier == "loyal" and int(job.get("prompt_chars", 0)) > int(CBF_CAPS["loyal_chars"]):
            continue
        if not lane.get("ready", False):
            continue
        origin = str(lane.get("origin", DEFAULT_ORIGINS[tier]))
        if not _origin_matches(origin, DEFAULT_ORIGINS[tier]):
            continue  # K04 Hardened C11-F2 isolation
        if tier not in ("gb10_local", "loyal") and not keys_by_tier.get(tier):
            continue
        if tier == "nim_free" and not job.get("thinking_disabled_in_ctk", False):
            continue
        est_tok_s = (
            round((273.0 * 0.70) / max(0.5, float(lane.get("active_gb", 6.0))), 2)
            if tier == "gb10_local"
            else lane.get("est_tok_s", 14.2)
        )
        return {
            "status": "DISPATCHED",
            "selected_tier": tier,
            "commit": commit_hex,
            "basis": basis,
            "cbf_interventions": cbf["interventions"],
            "est_tok_s": est_tok_s,
        }

    return {"status": "NO_SAFE_LANE", "commit": commit_hex, "basis": basis, "cbf_interventions": cbf["interventions"]}
