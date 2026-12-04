"""Data model for the organ catalog.

An *organ* is a functional component that a system of a given family needs in order to be
complete (a sandbox for an agent that runs tools, an eviction policy for a KV cache). The
catalog follows the completion-layer pattern of ``expansion.gem_decode.archetypes``: a family
requires a set of layers, each layer has evidence terms, and each layer is PRESENT or MISSING
against what the text declares. Unlike ``expansion.decompress``, which copies a template's own
components back to itself, an organ is judged against the supplied text.

Medical ontology use (``expansion.ontology.medical_ontology``):

* ``medical_map`` is the role the organ plays (a sandbox is ``quarantine``).
* ``risk_concept`` is the pathology that grows when the organ is absent (no sandbox means
  ``metastasis``: a failure spreads to everything the process can reach).
* ``guards`` names failure modes of the family's domain templates that the organ prevents. A
  test pins that every guarded failure mode exists and carries the same ``risk_concept``.
"""
from __future__ import annotations

from dataclasses import dataclass

PRIORITIES = ("P0", "P1", "P2")
PRIORITY_WEIGHT = {"P0": 3, "P1": 2, "P2": 1}


@dataclass(frozen=True)
class Organ:
    organ_id: str
    name: str
    priority: str                        # P0 critical, P1 important, P2 useful
    medical_map: str                     # ontology concept for the organ's role
    risk_concept: str                    # ontology concept that grows when it is absent
    evidence_any: tuple[str, ...]        # terms; a trailing * matches any word continuation
    remediation: str
    guards: tuple[str, ...] = ()         # template failure-mode names this organ prevents
    requires: tuple[str, ...] = ()       # organ_ids that must also exist for this organ to work
    applies_if: tuple[str, ...] = ()     # empty means always applicable; else any term must appear


@dataclass(frozen=True)
class OrganFamily:
    family_id: str
    name: str
    description: str
    strong_terms: tuple[str, ...]        # route evidence worth 2 points each
    route_terms: tuple[str, ...]         # route evidence worth 1 point each
    organs: tuple[Organ, ...]
    templates: tuple[str, ...] = ()      # domain templates whose failure modes the organs guard
