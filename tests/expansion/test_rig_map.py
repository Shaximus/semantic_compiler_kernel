"""Tests for the dense-27B rig isomorphism map (playbook coverage contract).

The founder deliverable: every gem/support/interaction in the playbook gets
a mapping in the compiler, or an explicit NO ANALOGUE entry stating why.
These tests make that contract executable — a playbook gem with no row, a
NO ANALOGUE with no reason, or a TESTED/REJECTED verdict with no number
and receipt each fail the suite.
"""

from semantic_compiler.expansion.gem_decode import rig_map as rm


def test_playbook_coverage_is_complete():
    report = rm.coverage_report()
    assert report["missing"] == [], f"unmapped playbook gems: {report['missing']}"
    assert report["covered"] == report["playbook_gems"] == 28


def test_row_ids_unique_and_contiguous():
    ids = [r.row_id for r in rm.DENSE27B_MAP]
    assert ids == list(range(1, 30))  # 28 playbook rows + 1 derived


def test_every_no_analogue_row_states_its_reason():
    for row in rm.DENSE27B_MAP:
        if row.verdict is rm.RigVerdict.NO_ANALOGUE:
            assert row.no_analogue_category in rm.NO_ANALOGUE_REASONS, row.gem
        else:
            assert row.no_analogue_category is None, (
                f"{row.gem}: category set on a non-NO_ANALOGUE verdict"
            )


def test_no_analogue_census():
    """The negative space is a first-class result: exactly these seven gems
    have no target on the dense rig, for exactly these reasons."""
    negatives = {
        r.gem: r.no_analogue_category
        for r in rm.DENSE27B_MAP if r.verdict is rm.RigVerdict.NO_ANALOGUE
    }
    assert negatives == {
        "Increased Critical Strikes": "moe_only",
        "Unleash Support": "not_shipped",
        "Arcanist Brand": "moe_only",
        "Brand Recall": "moe_only",
        "Precision": "moe_only",
        "Spell Totem Support": "hardware",
        "Temporal Rift": "not_throughput",
    }


def test_measured_verdicts_carry_number_and_receipt():
    for row in rm.DENSE27B_MAP:
        if row.verdict in (rm.RigVerdict.TESTED, rm.RigVerdict.REJECTED):
            assert row.number, f"{row.gem}: {row.verdict.value} without a number"
            assert row.receipt, f"{row.gem}: {row.verdict.value} without a receipt"


def test_merged_rows_name_their_target():
    for row in rm.DENSE27B_MAP:
        if row.verdict is rm.RigVerdict.MERGED:
            assert "row" in row.notes.lower(), f"{row.gem}: MERGED without target row"


def test_map_row_lookup():
    assert rm.map_row("Discipline").row_id == 21
    assert rm.map_row("greater multiple projectiles").row_id == 10
    assert rm.map_row("Nonexistent Gem XYZ") is None


def test_cadence_recalibrations_cover_the_playbook_audit():
    ids = {c.check_id for c in rm.CADENCE_RECALIBRATIONS}
    assert ids == {
        "draft_rate_vs_verifier_capacity",
        "prefetch_lead_vs_latency",
        "concurrency_vs_kv_vram_budget",
        "trigger_frequency_vs_recovery",
        "flask_fanout_breakpoint",
    }
    # the playbook reported PASS on all five; none survives unchanged
    for c in rm.CADENCE_RECALIBRATIONS:
        assert c.playbook_status.startswith("PASS")
        assert c.rig_status != "PASS"
        assert c.detail


def test_collapse_conditions_include_the_acceptance_refutation():
    by_name = {c.name: c for c in rm.COLLAPSE_CONDITIONS}
    assert len(by_name) == 5
    acceptance = by_name["Acceptance Collapse"]
    assert acceptance.rig_status == "REFUTED-RECALIBRATED"
    assert "51-56%" in acceptance.correction
    assert "marginal" in acceptance.correction.lower()


def test_red_line_single_stream_targets_are_dead_with_numbers():
    by_target = {r.target: r for r in rm.RED_LINE_STATUS}
    assert by_target["credible single-stream"].status.startswith("DEAD")
    assert "342.5" in by_target["credible single-stream"].killing_number
    assert by_target["single-stream ceiling"].status.startswith("DEAD")
    assert by_target["current baseline"].status == "SUPERSEDED"
    assert "131.139" in by_target["current baseline"].killing_number
    # honesty check: the aggregate target stays OPEN — we must not
    # overclaim a kill we have not measured
    assert by_target["credible aggregate"].status.startswith("OPEN")


def test_dflash_row_records_the_gate_miss_honestly():
    row = rm.map_row("Greater Multiple Projectiles")
    assert row.verdict is rm.RigVerdict.TESTED
    assert "1.362x" in row.number
    assert "FAILED" in row.number
