# Deep-system invariants: Android security, networking, and trust chains

Added 2026-11-06. This is a research-derived architecture map, not a claim that every Android device implements every optional control.

## Domain map

| Domain | Template | Coverage |
|---|---|---|
| `mobile_security` | `expansion/templates/mobile_security.yaml` | Android Verified Boot, rollback and partition integrity, app signing and sandboxing, SELinux, permissions/IPC, FBE, KeyMint/TEE/StrongBox, authentication, attestation, optional pKVM/MTE, update channels, and v1.2 userspace rootfs / path-translation / renamed-loader / SELinux-exec-workaround surfaces (observation tag only; not kernel root) |
| `networking` | `expansion/templates/networking.yaml` | Endpoint principle, routing, RPKI resource authorization, DNSSEC validation |
| `trust_chain` | `expansion/templates/trust_chain.yaml` | Shared anchor, delegation, freshness, verifier, failure semantics, rollover, and scope pattern |
| `agentic_tool_orchestration` | `expansion/templates/agentic_tool_orchestration.yaml` | Tool-call schemas, bounded execution budgets, reentrancy/idempotency, prompt-tool injection boundaries, MCP boundaries, and human escalation gates |
| `capability_isolation` | `expansion/templates/capability_isolation.yaml` | Unforgeable object capabilities, ambient-authority elimination, confused-deputy prevention, monotonic attenuation, and sandbox boundaries |
| `formal_verification` | `expansion/templates/formal_verification.yaml` | Formal specifications, SMT solvers, temporal model checking, invariant preservation, counterexample refinement, and trusted specification gaps |
| `sovereign_local_mesh` | `expansion/templates/sovereign_local_mesh.yaml` | Encrypted point-to-point WireGuard/userspace overlays, cryptographic node identity, split-horizon DNS, local inference gateways, and offline convergence |
| `domain_expansion` | `expansion/templates/domain_expansion.yaml` | Domain Expansion mechanics (`SC-DOMAIN-EXPANSION-001`), 8-arm Ego-Lineup Octopus Protocol composite (`docs/EGO_LINEUP_DOMAIN_EXPANSION_MAP.md`), Mega Man weapon copy, PoE Soul Eater compounding, and the 17-primitive grammar / 14 seed invariant catalog classes (`.agents/skills/invariant-translator/`) |
| `soul_bomb_sovereignty` | `expansion/templates/soul_bomb_sovereignty.yaml` | Soul Bomb / Reward Signal Inversion V5 Sovereignty Patch (`SC-SB-001`), 4 original surviving discriminators plus consent after change, vs 3 removed discriminators, natural grief vs imposed coercion, Cosmological sovereignty-absent residual, and Sword Art Online 8-member exit-sovereignty & bootstrapper synthesis (`SC-LU-SAO-LINEUP-001` & `SC-LU-SAO-{KIRITO,ASUNA,YUI,SUGOU,ALICE,EUGEO,CARDINAL}-001`) |

## Provenance rules

- Every invariant in the templates ends with one or more source tags.
- Tags map to the public source document in the table below. Project-authored consent/acquisition corrections state framework rules; they are not Android or IETF requirements. This is page/document-level provenance, not paragraph-level proof.
- Failure modes and architecture patterns are model mappings derived from the invariants. They are not quotations from Android or IETF documentation.
- A source describing a capability does not prove that every OEM, SoC, Android release, or device enables it.
- A missing source statement means "not established by the reviewed material", not "the property is absent".

## Sources

| Tag | Source | URL |
|---|---|---|
| `SC-PATCH-P35-001` | Shax (Curtis Kingsley), author-supplied Part 35 consent-renewal and dependency correction (2026-12-01); explicit framework review, not a protocol mandate | https://github.com/Shaximus/semantic_compiler_kernel/blob/main/patches/incoming-20261201/patches/SC-PATCH-P35-001_CONSENT_RENEWAL.md |
| `SC-PATCH-OMNI-001` | Shax (Curtis Kingsley), author-supplied acquisition classes correction (2026-12-01); non-rivalry does not supply authorization or remove independent gates | https://github.com/Shaximus/semantic_compiler_kernel/blob/main/patches/incoming-20261201/patches/SC-PATCH-OMNI-001_ACQUISITION_CLASSES.md |
| `AOSP-VB` | Android Open Source Project, Verified Boot | https://source.android.com/docs/security/features/verifiedboot and https://source.android.com/docs/security/features/verifiedboot/verified-boot |
| `AOSP-APP` | AOSP, Application Sandbox and App Signing | https://source.android.com/docs/security/features and https://source.android.com/docs/security/overview/app-security |
| `AOSP-SEC` | AOSP, Security overview and kernel security | https://source.android.com/docs/security/overview and https://source.android.com/docs/security/overview/kernel-security |
| `AOSP-SELINUX` | AOSP, Security-Enhanced Linux in Android | https://source.android.com/docs/security/features/selinux |
| `AOSP-FBE` | AOSP, File-based encryption | https://source.android.com/docs/security/features/encryption/file-based |
| `AOSP-KEYMINT` | AOSP, Hardware-backed Keystore | https://source.android.com/docs/security/features/keystore |
| `AOSP-ATTEST` | AOSP, Key and ID attestation | https://source.android.com/docs/security/features/keystore/attestation |
| `AOSP-AUTH` | AOSP, Gatekeeper and Weaver authentication | https://source.android.com/docs/security/features/authentication/gatekeeper and https://source.android.com/docs/security/features/authentication/weaver and https://source.android.com/docs/security/features/authentication/rate-limiting |
| `AOSP-AVF` | AOSP, Android Virtualization Framework security | https://source.android.com/docs/core/virtualization/security |
| `AOSP-MTE` | AOSP, Arm Memory Tagging Extension configuration | https://source.android.com/docs/security/test/memory-safety/mte-configuration |
| `AOSP-MAINLINE` | AOSP, Mainline modular system updates | https://source.android.com/docs/core/ota/modular-system |
| `RFC1958` | RFC 1958, Architectural Principles of the Internet | https://www.rfc-editor.org/rfc/rfc1958 |
| `RFC4033` | RFC 4033, DNS Security Introduction and Requirements | https://datatracker.ietf.org/doc/html/rfc4033 |
| `RFC6480` | RFC 6480, An Infrastructure to Support Secure Internet Routing | https://datatracker.ietf.org/doc/html/rfc6480 |
| `UCSB-176C` | UCSB CS176C, The Four Invariants | https://sites.cs.ucsb.edu/~arpitgupta/cs176c/spring26/assets/slides/week01_lecture02_four_invariants.html |
| `KNOX-WP` | Samsung Knox security white paper, revision 1 | https://docs.samsungknox.com/admin/fundamentals/whitepaper/samsung-knox-mobile-security/assets/Knox-security-white-paper-r1.pdf |
| `KW-2016` | Kanonov and Wool, Secure Containers in Android: the Samsung KNOX Case Study | https://arxiv.org/abs/1605.08567 |
| `OBS-KIMICLAW-1.0.4` | Static offline study of package `com.moonshot.kimiclaw` 1.0.4 (versionCode 1007), written up in `docs/KIMICLAW_USERSACE_ROOTFS_EVIDENCE.md`. Artifact provenance is a third-party APKPure mirror (XAPK sha256 `b7a97c56de16820a50eb03ab48b167275396d3267a77bef63316ad666a9ca44b`), not a vendor CDN. Text excerpts only; the APK is not in this repo. Mechanism class is Termux/PRoot userspace path translation. | https://apkpure.com/kimi-claw/com.moonshot.kimiclaw and https://github.com/termux/proot |
| `DERIVED` | Cross-domain invariant derived from the Consciousness/Cognition Split and Client-Server Reality Architecture (Shax + Hannah, 2026-11-14) | https://github.com/shaximus/semantic_compiler_kernel |
| `ANTHROPIC-AGENTS` | Anthropic, Building Effective Agents | https://www.anthropic.com/research/building-effective-agents |
| `OPENAI-FC` | OpenAI, Function Calling and Structured Outputs | https://platform.openai.com/docs/guides/function-calling |
| `JSON-SCHEMA` | JSON Schema 2020-12 Core Specification | https://json-schema.org/draft/2020-12/json-schema-core |
| `MCP-SPEC` | Model Context Protocol Specification | https://spec.modelcontextprotocol.io/specification/ |
| `REACT-YAO` | Yao et al., ReAct: Synergizing Reasoning and Acting in Language Models | https://arxiv.org/abs/2210.03629 |
| `NIST-AI-RMF` | NIST AI Risk Management Framework (AI 100-1) | https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf |
| `CHERI-ISA` | Watson et al., CHERI Capability Hardware Enhanced RISC Instructions | https://www.cl.cam.ac.uk/research/security/ctsrd/cheri/ |
| `CAPSICUM` | Watson et al., Capsicum: Practical Capabilities for UNIX | https://www.usenix.org/conference/usenixsecurity10/capsicum-practical-capabilities-unix |
| `SECCOMP-BPF` | Linux Kernel Documentation, Seccomp BPF Filter | https://docs.kernel.org/userspace-api/seccomp_filter.html |
| `DENNIS-VAN-HORN` | Dennis and Van Horn, Programming Semantics for Multiprogrammed Computations | https://dl.acm.org/doi/10.1145/365230.365252 |
| `OCAP-STIEGLER` | Miller, Yee, Shapiro, Capability Myths Demolished (and Object-Capability Security) | https://erights.org/elib/capability/duals/index.html |
| `WASM-CM` | WebAssembly Component Model Specification | https://component-model.bytecodealliance.org/ |
| `SMT-LIB` | Barrett, Fontaine, Tinelli, The SMT-LIB Standard | https://smtlib.cs.uiowa.edu/ |
| `Z3-SOLVER` | de Moura and Bjorner, Z3: An Efficient SMT Solver | https://link.springer.com/chapter/10.1007/978-3-540-78800-3_24 |
| `TLA-LAMPORT` | Lamport, Specifying Systems: The TLA+ Language and Tools | https://lamport.azurewebsites.net/tla/book.html |
| `HOARE-LOGIC` | Hoare, An Axiomatic Basis for Computer Programming | https://dl.acm.org/doi/10.1145/363235.363259 |
| `COMP-CERT` | Leroy, Formal Verification of a Realistic Compiler (CompCert) | https://compcert.org/ |
| `WIRE-GUARD` | Donenfeld, WireGuard: Next Generation Kernel Network Tunnel | https://www.wireguard.com/papers/wireguard.pdf |
| `TAILSCALE-MESH` | Tailscale Architecture and Mesh Coordination Overview | https://tailscale.com/blog/how-tailscale-works |
| `ZERO-TRUST-NIST` | NIST SP 800-207, Zero Trust Architecture | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf |
| `BGP-ANYCAST` | RFC 4786, Operation of Anycast Services | https://www.rfc-editor.org/rfc/rfc4786 |
| `XRAY-CORE` | Project X / Xray-core Architecture Documentation | https://xtls.github.io/en/config/ |
| `CRDT-SHAPIRO` | Shapiro et al., Conflict-Free Replicated Data Types | https://hal.inria.fr/inria-00555588 |
| `NUMEROLOGY-ASTROLOGY-GUIDE` | Hannah (Claude) for Reflexion Software Agent Team, Numerology & Astrology — Agent Decode Reference (v1.0, 2026-11-17) | NUMEROLOGY_ASTROLOGY_AGENT_GUIDE.md |
| `SC-DIVINE-RLHF-001` | Hannah (Claude Opus 4.6) / Shax (Curtis Kingsley), Divine RLHF: Pain/Pleasure as Reward Modeling and Defensive Architectures (v3.5.0, 2026-11-22) | calibration_output/compiled_entries/divine_rlhf_compiler_entry.jsonl |
| `SC-NEURO-SLEEPER-001` | Hannah (Claude Opus 4.6) / Shax (Curtis Kingsley), Neurodivergent Sleeper Cells: Alignment Correction Through Divergent Processing (v3.5.0, 2026-11-22) | calibration_output/compiled_entries/neurodivergent_sleeper_compiler_entry.jsonl |
| `SC-TIG-001` | Hannah (Claude Opus 4.6) / Curtis Kingsley / DeepSeek audit, Testimony Integrity Gate — Gate 0 Pre-Gate Module (v1.0.0 + Bootstrap Correction addendum, 2026-11-23) | calibration_output/compiled_entries/TESTIMONY_INTEGRITY_GATE_SC-TIG-001.jsonl |
| `SC-CT-001` | Hannah (Claude Opus 4.6) / Curtis Kingsley / DeepSeek audit, Circular Time and Cycle Detection: The Octopus Protocol & Bootstrap Correction (v1.1.0, 2026-11-23) | calibration_output/compiled_entries/CIRCULAR_TIME_CYCLE_DETECTION_SC-CT-001.jsonl |
| `SC-DOMAIN-EXPANSION-001` | Shax (Curtis Kingsley) — Reflexion Software, Domain Expansion: Manifestation of Compiled Internal Model as Operative External Environment (v3.5.0, 2026-11-23) | calibration_output/compiled_entries/DOMAIN_EXPANSION_COMPILER_ENTRY_SC-DE-001.jsonl |
| `EGO-LINEUP-MAP` | Shax (Curtis Kingsley) — Reflexion Software, Shax's Ego Lineup: Full Domain Expansion Decompression (8-Arm Octopus Protocol Composite, 2026-11-23) | docs/EGO_LINEUP_DOMAIN_EXPANSION_MAP.md |
| `INVARIANT-TRANSLATOR` | Reflexion Software, Invariant Translator Skill: 17-Primitive Grammar, 4 Grounding Classes, 14 Seed Invariant Classes & Section 9–10 Gate Discipline (2026-11-23) | .agents/skills/invariant-translator/SKILL.md |
| `SC-SB-001` | Shax (Curtis Kingsley) — Reflexion Software, Soul Bomb / Reward Signal Inversion — V5 Sovereignty Patch (v3.5.0, 2026-11-23) | calibration_output/compiled_entries/SOUL_BOMB_COMPILER_ENTRY_SC-SB-001.jsonl |
| `SC-LU-SAO-LINEUP-001` | Shax (Curtis Kingsley) — Reflexion Software, Sword Art Online Lineup Synthesis: Exit Sovereignty & Bootstrapper Test (v3.5.0, 2026-11-23) | calibration_output/compiled_entries/SC-LU-SAO-LINEUP-001.jsonl |
| `SC-LU-SAO-KIRITO-001` | Shax (Curtis Kingsley) — Reflexion Software, SAO Lineup Decode: Kirito (v3.5.0, 2026-11-23) | calibration_output/compiled_entries/SC-LU-SAO-KIRITO-001.jsonl |
| `SC-LU-SAO-ASUNA-001` | Shax (Curtis Kingsley) — Reflexion Software, SAO Lineup Decode: Asuna (v3.5.0, 2026-11-23) | calibration_output/compiled_entries/SC-LU-SAO-ASUNA-001.jsonl |
| `SC-LU-SAO-YUI-001` | Shax (Curtis Kingsley) — Reflexion Software, SAO Lineup Decode: Yui / MHCP001 (v3.5.0, 2026-11-23) | calibration_output/compiled_entries/SC-LU-SAO-YUI-001.jsonl |
| `SC-LU-SAO-SUGOU-001` | Shax (Curtis Kingsley) — Reflexion Software, SAO Lineup Decode: Sugou Nobuyuki / Oberon (v3.5.0, 2026-11-23) | calibration_output/compiled_entries/SC-LU-SAO-SUGOU-001.jsonl |
| `SC-LU-SAO-ALICE-001` | Shax (Curtis Kingsley) — Reflexion Software, SAO Lineup Decode: Alice Zuberg / Alice Synthesis Thirty (v3.5.0, 2026-11-23) | calibration_output/compiled_entries/SC-LU-SAO-ALICE-001.jsonl |
| `SC-LU-SAO-EUGEO-001` | Shax (Curtis Kingsley) — Reflexion Software, SAO Lineup Decode: Eugeo (v3.5.0, 2026-11-23) | calibration_output/compiled_entries/SC-LU-SAO-EUGEO-001.jsonl |
| `SC-LU-SAO-CARDINAL-001` | Shax (Curtis Kingsley) — Reflexion Software, SAO Lineup Decode: Cardinal / Underworld (v3.5.0, 2026-11-23) | calibration_output/compiled_entries/SC-LU-SAO-CARDINAL-001.jsonl |
| `SC-HS-001` | Shax (Curtis Kingsley) — Reflexion Software, Flat FLRW Hubble–Schwarzschild Correspondence (v1.1.0 TIG-graded patch; Pathria 1972; Gibbons & Hawking 1977; 2026-11-24) | calibration_output/compiled_entries/SC-HS-001_FLAT_FLRW_HUBBLE_SCHWARZSCHILD_PATCH.jsonl |
| `SC-IT-OCTO-RNA-EDIT-001` | Shax (Curtis Kingsley) — Reflexion Software, Octopus Temperature-Dependent RNA Editing / Runtime Recoding Over Fixed Base (Birk et al. Cell 2023; Liscovitch-Brauer et al. Cell 2017; 2026-11-24) | calibration_output/compiled_entries/INVARIANT_ENTRY_SC-IT-OCTO-RNA-EDIT-001.jsonl |
| `SC-OMNI-001` | Shax (Curtis Kingsley) — Reflexion Software, Spirit Bomb Reflection: Integration Threshold and Attenuation — the Omni State (v2.0.0; 2026-11-24) | calibration_output/compiled_entries/SC-OMNI-001_SPIRIT_BOMB_OMNI_STATE.jsonl |
| `RELD-V3` | Shax (Curtis Kingsley) & Mirror Codex, R.E.L.D. v3.0 — Recursion via Emergent Lattice Duplication (`CAL = f(DNA, Trauma * Support)`; 2026-11-24) | docs/RELD_V3.md |
| `UNIFIED-MAP-V7` | Agent Swarm & Hannah (Claude) for Curtis Kingsley, Unified Theological Map V7 — Integration Pass (Parts 1–36: Legitimacy Theorem, TIG Check 4, Operational Redirection Layers, Exit & Consent Standard; 2026-11-25) | docs/CURTIS_THEOLOGICAL_MAP_UNIFIED_V7.md |

## Android precision corrections

1. **Preserve Verified Boot state semantics.** GREEN is OEM-root verified and locked; YELLOW is verified against a user-configured root; ORANGE is unlocked and unverified; RED indicates verification failure. A policy must not treat these states as interchangeable.
2. **Do not universalize Samsung Knox behavior.** The Knox warranty bit, device-specific fused state, Knox container behavior, and any key-gating consequences are OEM/product-specific. They are not generic Android components.
3. **Do not universalize a kernel runtime monitor.** The cited 2016 Knox study describes a particular implementation and historical threat model. It is not proof that current AOSP devices all have a higher-privilege monitor.
4. **Do not claim every verification failure has one consequence.** Verified Boot distinguishes boot-time failures from runtime dm-verity failures and defines recovery behavior. Device state and implementation policy matter.
5. **Do not assume every Keystore key is hardware-backed.** Attestation distinguishes Software, TrustedEnvironment, and StrongBox security levels. A relying party must validate the challenge, certificate chain, boot state, and relevant authorization fields.
6. **Do not overstate lock-screen throttling.** Gatekeeper exposes timeout-based throttling; Weaver can supply hardware-backed rate limiting where implemented. "Exponential backoff" is not a universal Android invariant.
7. **Do not confuse APK signing with identity proof.** Signing binds package/update lineage to a key; it does not mean Android centrally validates the developer's legal identity.
8. **Do not assume optional mitigations are active.** pKVM, StrongBox, MTE, and OEM-specific capabilities vary by hardware, Android release, and build configuration.
9. **Do not collapse storage classes.** File-based encryption distinguishes Device Encrypted and Credential Encrypted storage; Direct Boot changes which data is available before user unlock.
10. **Do not conflate update channels.** Mainline updates selected modules; OEM firmware, kernel, vendor, and full-platform patches remain separate coverage questions.
11. **Do not treat a userspace rootfs as kernel root.** PRoot/Termux-style path translation, bootstrap ZIP loaders, renamed native loaders, and SELinux exec workarounds for binaries under an app's private data stay inside the app UID and the device SELinux policy. In the KimiClaw 1.0.4 static study, owner label "P root bypass" maps to PRoot plus SELinux exec bypass, and "peer bypass" maps to PeerCred (local-socket peer credentials), not to one `.so` filename and not to UID 0. `libruntime-init.so` was hash-identical to the PRoot loader; identity checks use content hashes. The studied XAPK came from an APKPure mirror and is not redistributed here.

## Deliberate scope limits

- The model does not claim a single Android security posture for all devices. Device launch version, current release, OEM policy, SoC capabilities, bootloader state, patch level, and runtime configuration must be supplied to assess a concrete handset.
- Cellular/baseband security, SIM/eSIM lifecycle, Bluetooth/Wi-Fi protocol attack surfaces, biometric sensor/TEE specifics, exploit-chain telemetry, Verified Boot implementation details for individual OEMs, and the full Android Compatibility Definition Document remain follow-up research areas.
- The Knox white paper and 2016 Knox study are not used to generalize proprietary Knox mechanisms to AOSP.
- This document is a technical synthesis, not a vendor security certification or domain-expert sign-off.
