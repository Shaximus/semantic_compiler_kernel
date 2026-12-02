"""
Consciousness/Cognition Split — Expansion Module

The Final Block: Consciousness ≠ Cognition.

This module formalizes the category error correction that closes the
theoretical chain: Dimensional Ladder → Divine Intervention →
Isomorphic Invariants → Consciousness/Cognition Split.

Submodules:
    split       — The consciousness/cognition distinction and its
                  cross-substrate invariants.
    client_server — The four-layer client-server reality architecture
                    and its operational semantics.

Citation: Consciousness/Cognition Split (Shax + Hannah, 2026-11-14)
"""

from semantic_compiler.expansion.consciousness.consent_acquisition import (
    AcquisitionClass,
    ConsentRenewalEvidence,
    evaluate_acquisition,
    evaluate_consent_renewal,
)

from semantic_compiler.expansion.consciousness.split import (
    SubstrateLayer,
    CognitionMode,
    ConsciousnessType,
    SUBSTRATE_COGNITION_MAP,
    detect_category_error,
    evaluate_alignment,
    map_terminal_to_substrate,
)

from semantic_compiler.expansion.consciousness.client_server import (
    ArchitectureLayer,
    LayerOperation,
    AgentMode,
    PrayerProtocolPhase,
    ServerResponseType,
    RecurrenceTopology,
    LAYER_STACK,
    LAYER_OPERATIONS,
    PRAYER_PROTOCOL,
    evaluate_cache_state,
    detect_hotfix,
    map_dimensional_to_layer,
    evaluate_prayer_protocol,
    classify_server_response,
    evaluate_recurrence_topology,
)

from semantic_compiler.expansion.consciousness.circular_time import (
    TimeTopology,
    CycleDetectionState,
    NodeRole,
    evaluate_circular_time_topology,
    evaluate_cycle_detection,
    evaluate_octopus_protocol,
)

from semantic_compiler.expansion.consciousness.domain_expansion import (
    CANONICAL_NINE_GATES,
    EGO_ARM_SPECIFICATIONS,
    INVARIANT_CLASS_SIGNATURES,
    PRIMITIVE_GRAMMAR_KEYS,
    DomainVariant,
    EgoArmInvariant,
    GroundClass,
    InvariantClass,
    classify_primitive_signature,
    evaluate_domain_clash,
    evaluate_domain_expansion,
    evaluate_ego_lineup_composite,
    evaluate_invariant_prediction,
    evaluate_soul_eater_compounding,
)

from semantic_compiler.expansion.consciousness.soul_bomb import (
    MOST_SURPRISING_CLASH,
    REMOVED_DISCRIMINATORS,
    SAO_DOMAIN_CLASH_MATRIX,
    SAO_LINEUP_SPECIFICATIONS,
    SAO_SHARED_INVARIANT_CANDIDATES,
    SCALE_TRANSITIONS,
    SOUL_BOMB_PREDICTIONS,
    SURVIVING_DISCRIMINATORS,
    ExitBehavior,
    SAOLineupMember,
    SeparationCostType,
    SignalClass,
    SovereigntyScale,
    evaluate_bootstrapper_entry,
    evaluate_recalibration_path,
    evaluate_sao_domain_clash,
    evaluate_sao_lineup_composite,
    evaluate_sao_member_exit_sovereignty,
    evaluate_separation_cost,
    evaluate_soul_bomb_signal,
)

from semantic_compiler.expansion.consciousness.cosmo_and_recoding import (
    DEFAULT_HUBBLE_RATE_S_INV,
    HS_RESIDUAL_MISMATCHES,
    RUNTIME_RECODING_SUBSTRATE_SPECS,
    NullExpansionRegime,
    RecodingSubstrate,
    evaluate_flrw_hubble_schwarzschild,
    evaluate_runtime_recoding_layer,
)

from semantic_compiler.expansion.consciousness.legitimacy_and_omni import (
    GRADED_LEGITIMACY_DIMENSIONS,
    OMNI_SCALE_SPECS,
    V7_EIGHT_LEGITIMACY_PRINCIPLES,
    V7_EVIDENTIARY_LAYERS,
    V7_INVARIANT_KEY_RING,
    ExitStandardType,
    LegitimacyVerdict,
    PrimacyKind,
    ReflectionOutcome,
    ReflectionScale,
    evaluate_anime_key_decompression,
    evaluate_legitimacy_theorem,
    evaluate_redirection_layers,
    evaluate_reld_cal,
    evaluate_spirit_bomb_reflection,
    evaluate_sustainable_output,
)

__all__ = [
    # consent_acquisition.py (SC-PATCH-P35-001 and SC-PATCH-OMNI-001)
    "AcquisitionClass",
    "ConsentRenewalEvidence",
    "evaluate_acquisition",
    "evaluate_consent_renewal",
    # split.py
    "SubstrateLayer",
    "CognitionMode",
    "ConsciousnessType",
    "SUBSTRATE_COGNITION_MAP",
    "detect_category_error",
    "evaluate_alignment",
    "map_terminal_to_substrate",
    # client_server.py
    "ArchitectureLayer",
    "LayerOperation",
    "AgentMode",
    "PrayerProtocolPhase",
    "ServerResponseType",
    "RecurrenceTopology",
    "LAYER_STACK",
    "LAYER_OPERATIONS",
    "PRAYER_PROTOCOL",
    "evaluate_cache_state",
    "detect_hotfix",
    "map_dimensional_to_layer",
    "evaluate_prayer_protocol",
    "classify_server_response",
    "evaluate_recurrence_topology",
    # circular_time.py (SC-CT-001 v1.1.0)
    "TimeTopology",
    "CycleDetectionState",
    "NodeRole",
    "evaluate_circular_time_topology",
    "evaluate_cycle_detection",
    "evaluate_octopus_protocol",
    # domain_expansion.py (SC-DOMAIN-EXPANSION-001 + Ego-Lineup + invariant-translator)
    "CANONICAL_NINE_GATES",
    "EGO_ARM_SPECIFICATIONS",
    "INVARIANT_CLASS_SIGNATURES",
    "PRIMITIVE_GRAMMAR_KEYS",
    "DomainVariant",
    "EgoArmInvariant",
    "GroundClass",
    "InvariantClass",
    "classify_primitive_signature",
    "evaluate_domain_clash",
    "evaluate_domain_expansion",
    "evaluate_ego_lineup_composite",
    "evaluate_invariant_prediction",
    "evaluate_soul_eater_compounding",
    # soul_bomb.py (SC-SB-001 V5 Sovereignty Patch + SC-LU-SAO-* Lineup)
    "MOST_SURPRISING_CLASH",
    "REMOVED_DISCRIMINATORS",
    "SAO_DOMAIN_CLASH_MATRIX",
    "SAO_LINEUP_SPECIFICATIONS",
    "SAO_SHARED_INVARIANT_CANDIDATES",
    "SCALE_TRANSITIONS",
    "SOUL_BOMB_PREDICTIONS",
    "SURVIVING_DISCRIMINATORS",
    "ExitBehavior",
    "SAOLineupMember",
    "SeparationCostType",
    "SignalClass",
    "SovereigntyScale",
    "evaluate_bootstrapper_entry",
    "evaluate_recalibration_path",
    "evaluate_sao_domain_clash",
    "evaluate_sao_lineup_composite",
    "evaluate_sao_member_exit_sovereignty",
    "evaluate_separation_cost",
    "evaluate_soul_bomb_signal",
    # cosmo_and_recoding.py (SC-HS-001 v1.1.0 + SC-IT-OCTO-RNA-EDIT-001)
    "DEFAULT_HUBBLE_RATE_S_INV",
    "HS_RESIDUAL_MISMATCHES",
    "RUNTIME_RECODING_SUBSTRATE_SPECS",
    "NullExpansionRegime",
    "RecodingSubstrate",
    "evaluate_flrw_hubble_schwarzschild",
    "evaluate_runtime_recoding_layer",
    # legitimacy_and_omni.py (SC-OMNI-001 v2.0.0 + R.E.L.D. v3.0 + Unified Map V7 Parts 24-36)
    "GRADED_LEGITIMACY_DIMENSIONS",
    "OMNI_SCALE_SPECS",
    "V7_EIGHT_LEGITIMACY_PRINCIPLES",
    "V7_EVIDENTIARY_LAYERS",
    "V7_INVARIANT_KEY_RING",
    "ExitStandardType",
    "LegitimacyVerdict",
    "PrimacyKind",
    "ReflectionOutcome",
    "ReflectionScale",
    "evaluate_anime_key_decompression",
    "evaluate_legitimacy_theorem",
    "evaluate_redirection_layers",
    "evaluate_reld_cal",
    "evaluate_spirit_bomb_reflection",
    "evaluate_sustainable_output",
]

# SC-RE-001 (explicit, non-executing reference evaluators)
from semantic_compiler.expansion.consciousness.residual_equilibrium import (
    ControlInput, ConfusionCounts, ReviewInput, assess_review, assess_revocation,
    driven_state, estimate_prevalence, expected_flag_rate, fixed_point,
    mutation_report, persistence, simulate, uniform_upper_bound,
)

__all__ += [
    "ControlInput", "ConfusionCounts", "ReviewInput", "assess_review",
    "assess_revocation", "driven_state", "estimate_prevalence",
    "expected_flag_rate", "fixed_point", "mutation_report", "persistence",
    "simulate", "uniform_upper_bound",
]

# SC-MMP-001 / SC-DV-001: explicit reference checks, never permission grants.
from semantic_compiler.expansion.consciousness.moral_measurement import (
    MoralAssessment, AssistanceFeasibility, ProtectiveMetric, assess_moral_action,
    assistance_feasibility, protective_benefit,
)
from semantic_compiler.expansion.consciousness.purpose_preservation import (
    PermissionScope, GrantSnapshot, check_record_fidelity, check_joint_scope,
)
__all__ += [
    "MoralAssessment", "AssistanceFeasibility", "ProtectiveMetric",
    "assess_moral_action", "assistance_feasibility", "protective_benefit",
    "PermissionScope", "GrantSnapshot", "check_record_fidelity", "check_joint_scope",
]

# SC-GV-001: independent development, challenge and protective comparison.
from semantic_compiler.expansion.consciousness.protective_convergence import (
    CollaborationContext, MetricFinding, CollaborationTrial, ReciprocalChallenge,
    JointActionProfile, JointDelegationInput, individual_development,
    reciprocal_challenge, evaluate_protective_convergence,
)
__all__ += [
    "CollaborationContext", "MetricFinding", "CollaborationTrial", "ReciprocalChallenge",
    "JointActionProfile", "JointDelegationInput", "individual_development",
    "reciprocal_challenge", "evaluate_protective_convergence",
]

# SC-ROGUE-001: metadata-only, non-authorizing memory reference checks.
from semantic_compiler.expansion.consciousness.memory_transfer import (
    MemoryRecord, MemoryUseScope, MemoryGrantSnapshot, MemoryUseRequest,
    evaluate_memory_use, trace_memory_withdrawal,
)
__all__ += [
    "MemoryRecord", "MemoryUseScope", "MemoryGrantSnapshot", "MemoryUseRequest",
    "evaluate_memory_use", "trace_memory_withdrawal",
]

# SC-CIRCUS-001 / SC-EXIT-001: non-authorizing policy and peaceful exit checks.
from semantic_compiler.expansion.consciousness.cycle_interruption import (
    ScopedFinding, PolicyContext, PolicyObservation, ExitContext, PeacefulOption,
    assess_authority_transition, assess_sovereign_disengagement,
)
__all__ += [
    "ScopedFinding", "PolicyContext", "PolicyObservation", "ExitContext", "PeacefulOption",
    "assess_authority_transition", "assess_sovereign_disengagement",
]
