"""Integration tests: round-physics checks through decode_build.

The compiler now catches, at decode time, the two classes of defect that
let the stale playbook survive four mandates:

1. a speculative width past the measured marginal-yield boundary, and
2. a claimed throughput the round-cost law cannot produce.
"""

from semantic_compiler.expansion.gem_decode import decode_build
from semantic_compiler.expansion.gem_decode.ontology import lookup_component

# Note the anointment: without an authority layer the ADAPA fixture fires
# (critical flag -> STRAINS) — the compiler enforcing Enki's lesson against
# our own test build. That firing is correct behavior, not noise.
PROD_SPEC = (
    "verifier: Qwen3.5-27B dense; draft: MTP; supports: vLLM; "
    "auras: scheduler, Discipline; anointment: authority_gate"
)

#: Measured 4B acceptance curve (K-sweep receipts) — used as check input.
ACC_4B = {1: 0.864078, 2: 0.804054, 3: 0.710383, 4: 0.638889,
          5: 0.549020, 6: 0.514184, 7: 0.437690}

#: Measured 27B acceptance points (K6/K7 receipts).
ACC_27B = {6: 0.560606, 7: 0.510204}


# --- N/A: NO ANALOGUE as a first-class, non-degrading result -----------------

def test_dense_architecture_makes_expert_prefetch_na():
    result = decode_build(PROD_SPEC, params={"target_architecture": "dense"})
    by_id = {c["check_id"]: c for c in result.checks}
    check = by_id["prefetch_lead_vs_latency"]
    assert check["status"] == "N/A"
    assert "dense" in check["reason"]
    assert "NO ANALOGUE" in check["reason"]


def test_na_does_not_degrade_verdict():
    """A build whose only non-PASS check result is N/A must HOLD: the
    negative space is an answer, not missing data."""
    result = decode_build(
        PROD_SPEC,
        params={
            "target_architecture": "dense",
            "draft_rate": 4000, "verifier_acceptance_capacity": 5000,
            "concurrent_sequences": 4, "kv_vram_budget": 5.48,
            "trigger_frequency": 120, "execution_recovery_rate": 150,
        },
    )
    statuses = {c["check_id"]: c["status"] for c in result.checks}
    assert statuses["prefetch_lead_vs_latency"] == "N/A"
    non_na = [s for cid, s in statuses.items() if cid != "prefetch_lead_vs_latency"]
    assert all(s == "PASS" for s in non_na), statuses
    assert result.verdict == "HOLDS"


def test_moe_architecture_still_evaluates_prefetch():
    """Control: the N/A path must not swallow the check for MoE targets."""
    result = decode_build(
        PROD_SPEC,
        params={
            "target_architecture": "moe",
            "prefetch_lead": 0.05,
            "decompression_latency": 0.02,
            "transfer_latency": 0.01,
        },
    )
    by_id = {c["check_id"]: c for c in result.checks}
    assert by_id["prefetch_lead_vs_latency"]["status"] == "PASS"


# --- speculative width vs marginal yield -------------------------------------

def test_width_check_passes_at_measured_optimum():
    result = decode_build(
        PROD_SPEC,
        params={"rig": "qwen4b_int8_3080ti", "speculative_k": 4,
                "acceptance_by_k": ACC_4B},
    )
    by_id = {c["check_id"]: c for c in result.checks}
    check = by_id["speculative_width_vs_marginal_yield"]
    assert check["status"] == "PASS"
    assert check["values"]["boundary_k"] == 4


def test_width_check_fails_past_the_boundary():
    """K=7 on the 4B is measured over-inversion — the compiler must now
    refuse the very config class the playbook would have blessed."""
    result = decode_build(
        PROD_SPEC,
        params={"rig": "qwen4b_int8_3080ti", "speculative_k": 7,
                "acceptance_by_k": ACC_4B},
    )
    by_id = {c["check_id"]: c for c in result.checks}
    check = by_id["speculative_width_vs_marginal_yield"]
    assert check["status"] == "FAIL"
    assert "over-inversion" in check["reason"]
    assert result.verdict == "STRAINS"


def test_width_check_flags_27b_k7():
    result = decode_build(
        PROD_SPEC,
        params={"rig": "dense27b_pro6000", "speculative_k": 7,
                "acceptance_by_k": ACC_27B},
    )
    by_id = {c["check_id"]: c for c in result.checks}
    assert by_id["speculative_width_vs_marginal_yield"]["status"] == "FAIL"


def test_width_check_skips_loudly_on_partial_params():
    result = decode_build(PROD_SPEC, params={"speculative_k": 6})
    by_id = {c["check_id"]: c for c in result.checks}
    assert by_id["speculative_width_vs_marginal_yield"]["status"] == "SKIP"


def test_width_check_absent_when_not_engaged():
    """Backward compatibility: callers that claim nothing about width get
    no width check row at all (not a silent PASS, not a punishing SKIP)."""
    result = decode_build(PROD_SPEC, params={"draft_rate": 4000,
                                             "verifier_acceptance_capacity": 5000})
    ids = {c["check_id"] for c in result.checks}
    assert "speculative_width_vs_marginal_yield" not in ids
    assert "claimed_throughput_vs_round_law" not in ids


# --- claimed throughput vs the round-cost law --------------------------------

def test_playbook_claim_550_fails_at_decode_time():
    result = decode_build(
        PROD_SPEC,
        params={"rig": "dense27b_pro6000", "claimed_tok_s": 550,
                "lambda_measured_max": 4.571, "lambda_hypothetical_max": 7.0,
                "t_draft_parallel_ms": 3.0},
    )
    by_id = {c["check_id"]: c for c in result.checks}
    check = by_id["claimed_throughput_vs_round_law"]
    assert check["status"] == "FAIL"
    assert check["values"]["binding_constraint"] == "fixed_round_cost"
    assert result.verdict == "STRAINS"


def test_measured_number_passes_at_decode_time():
    result = decode_build(
        PROD_SPEC,
        params={"rig": "dense27b_pro6000", "claimed_tok_s": 131.139,
                "lambda_measured_max": 4.571},
    )
    by_id = {c["check_id"]: c for c in result.checks}
    assert by_id["claimed_throughput_vs_round_law"]["status"] == "PASS"


def test_claim_check_with_caller_supplied_model():
    """Explicit coefficients work without a named rig, and are labelled
    CLAIMED so a fabricated model cannot masquerade as measurement."""
    result = decode_build(
        PROD_SPEC,
        params={"round_t_fixed_ms": 20.44, "round_t_step_ms": 2.14,
                "claimed_tok_s": 700, "lambda_measured_max": 4.571},
    )
    by_id = {c["check_id"]: c for c in result.checks}
    check = by_id["claimed_throughput_vs_round_law"]
    assert check["status"] == "FAIL"
    assert check["values"]["model_evidence"] == "CLAIMED"


# --- ontology correction: Discipline -----------------------------------------

def test_discipline_resolves_to_resident_headroom_not_doctrine():
    entry = lookup_component("Discipline")
    assert entry.canonical == "Discipline"
    assert "headroom" in entry.compute_analogue
    # doctrine remains reachable under its own names
    doctrine = lookup_component("doctrine")
    assert doctrine.canonical == "system prompt / doctrine"
    assert lookup_component("system prompt").canonical == "system prompt / doctrine"
