"""Build V2.2 decompression calibration corpus."""
import json
import sys
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_DIR = SCRIPT_DIR.parent
if str(REPO_DIR) not in sys.path:
    sys.path.insert(0, str(REPO_DIR))

from semantic_compiler.expansion import decompress
from semantic_compiler.core.packet import SemanticPacket

# Five samples per non-generic domain (one per category family). universal_generic is the fallback
# template and is not a calibration target.
# Entry shape: (input_text, intended_domain, calibration_category)
SAMPLES = [
    # --- 10 strong whole-system descriptions ---
    ("A cell with membrane, metabolism, immune system, genetic code, and homeostasis.", "biology", "strong_whole_system"),
    ("A data center with firewalls, load balancers, redundant power, monitoring, and automated failover across distributed servers.", "computation", "strong_whole_system"),
    ("A building with foundation, load-bearing frame, electrical wiring, plumbing, HVAC, and a weather-sealed envelope.", "construction", "strong_whole_system"),
    ("A corporate structure with executive board, legal compliance, HR, and market operations.", "corporate", "strong_whole_system"),
    ("A forest ecosystem with producers, herbivores, predators, decomposers, nutrient cycles, and water regulation.", "ecology", "strong_whole_system"),
    ("A national economy with central banking, labor markets, production sectors, trade balances, and fiscal policy.", "economic", "strong_whole_system"),
    ("A watershed system with rainfall capture, groundwater recharge, river transport, sediment control, and delta wetlands.", "environmental", "strong_whole_system"),
    ("A population under selection pressure with mutation, genetic drift, gene flow, speciation, and extinction dynamics.", "evolutionary", "strong_whole_system"),
    ("A constitutional government with legislature, judiciary, executive agencies, elections, and a free press.", "government", "strong_whole_system"),
    ("A knowledge platform with ingestion pipelines, indexing, access control, curation, and redundancy backups.", "informational", "strong_whole_system"),

    # --- 10 fragmentary descriptions ---
    ("The court hears appeals.", "law", "fragmentary"),
    ("The patient has a heartbeat.", "medical", "fragmentary"),
    ("A radar station scans the coast.", "military", "fragmentary"),
    ("A team holds weekly meetings.", "organizational", "fragmentary"),
    ("A loop that checks its own outputs.", "reflexion", "fragmentary"),
    ("Neighbors share a fence.", "social", "fragmentary"),
    ("Mitochondria produce ATP.", "biology", "fragmentary"),
    ("A server handles requests.", "computation", "fragmentary"),
    ("A crane lifts beams.", "construction", "fragmentary"),
    ("Payroll runs monthly.", "corporate", "fragmentary"),

    # --- 10 pathology-positive samples ---
    ("An invasive species has collapsed the food web; native predators are gone and algae blooms choke the lake.", "ecology", "pathology_positive"),
    ("A runaway inflation spiral where price expectations feed wage demands and the currency loses all anchoring.", "economic", "pathology_positive"),
    ("A river system where fertilizer runoff triggers eutrophication and dead zones spread downstream.", "environmental", "pathology_positive"),
    ("A population bottlenecked to a few dozen individuals, inbreeding depression accumulating with each generation.", "evolutionary", "pathology_positive"),
    ("A bureaucracy where every decision requires sign-off from five committees and nothing ships; accountability is diffuse.", "government", "pathology_positive"),
    ("An information ecosystem where recommendation feedback loops amplify outrage and filter out corrections.", "informational", "pathology_positive"),
    ("A legal system where precedent freezes into rigidity and courts cannot adapt rulings to new technology.", "law", "pathology_positive"),
    ("An autoimmune condition in which the immune system attacks healthy joint tissue as if it were a pathogen.", "medical", "pathology_positive"),
    ("A command structure where intelligence warnings are filtered out before reaching decision-makers.", "military", "pathology_positive"),
    ("A company where middle management multiplies coordination meetings until no one has time to execute.", "organizational", "pathology_positive"),

    # --- 10 cross-domain analogy samples ---
    ("The self-checking loop works like an immune system that audits every output before release.", "reflexion", "cross_domain_analogy"),
    ("A neighborhood watch patrols the block like white blood cells patrolling tissue.", "social", "cross_domain_analogy"),
    ("The gut microbiome negotiates with the host like a trade bloc negotiating tariffs.", "biology", "cross_domain_analogy"),
    ("A garbage collector reclaims memory like decomposers reclaim nutrients in a forest.", "computation", "cross_domain_analogy"),
    ("The building's HVAC system breathes like lungs, exchanging stale air for fresh.", "construction", "cross_domain_analogy"),
    ("The legal department filters risky contracts like a kidney filters blood.", "corporate", "cross_domain_analogy"),
    ("Mycorrhizal networks route nutrients between trees like a packet-switched network.", "ecology", "cross_domain_analogy"),
    ("Supply chains deliver materials like a circulatory system delivers oxygen.", "economic", "cross_domain_analogy"),
    ("Wetlands buffer storm surges like a suspension system absorbs road shocks.", "environmental", "cross_domain_analogy"),
    ("Species radiate into empty niches like startups entering an unregulated market.", "evolutionary", "cross_domain_analogy"),

    # --- 10 architecture-improvement samples ---
    ("A city government that wants to redesign permitting so approvals complete in weeks instead of years.", "government", "architecture_improvement"),
    ("A document archive seeking to restructure its indexing so retrieval no longer depends on tribal knowledge.", "informational", "architecture_improvement"),
    ("A court system piloting triage lanes so minor disputes resolve without full trial architecture.", "law", "architecture_improvement"),
    ("A clinic redesigning patient intake so triage happens before paperwork instead of after.", "medical", "architecture_improvement"),
    ("A logistics command restructuring supply routes to remove the single port of failure.", "military", "architecture_improvement"),
    ("A startup flattening its reporting lines to shorten the path from customer signal to product change.", "organizational", "architecture_improvement"),
    ("A review pipeline adding a second independent audit stage to catch failures the first pass normalizes.", "reflexion", "architecture_improvement"),
    ("A community association redesigning meetings so decisions no longer require everyone's presence.", "social", "architecture_improvement"),
    ("A synthetic biology team engineering a metabolic pathway with a built-in kill switch.", "biology", "architecture_improvement"),
    ("An engineering team splitting the monolith into services to isolate failure domains.", "computation", "architecture_improvement"),

    # --- 10 privacy-restricted samples ---
    ("A facility with [REDACTED] structural reinforcement; restricted floor plans withheld for security.", "construction", "privacy_restricted"),
    ("A firm whose ownership structure is confidential; only HR and finance functions are described.", "corporate", "privacy_restricted"),
    ("A breeding program for an endangered species; exact location and population counts withheld.", "ecology", "privacy_restricted"),
    ("A hedge fund's trading system; strategy details redacted, only risk controls disclosed.", "economic", "privacy_restricted"),
    ("A water utility whose contamination incident records are sealed; only treatment capacity is public.", "environmental", "privacy_restricted"),
    ("A classified selective-breeding study; only generation count and trait direction released.", "evolutionary", "privacy_restricted"),
    ("An agency whose internal chain of command is classified; only its public-facing services are described.", "government", "privacy_restricted"),
    ("A medical records platform; patient-identifying fields encrypted, schema partially disclosed.", "informational", "privacy_restricted"),
    ("A sealed court proceeding; only the charge category and jurisdiction are public.", "law", "privacy_restricted"),
    ("A patient's chart with identifying details and genetic markers redacted before system review.", "medical", "privacy_restricted"),

    # --- 10 boundary cases ---
    ("A civilian coast guard that rescues migrants but also interdicts smugglers; between police and navy.", "military", "boundary_case"),
    ("An open-source project with no formal members but clear maintainers and a release process.", "organizational", "boundary_case"),
    ("A spell-checker that flags its own suggestions when confidence is low.", "reflexion", "boundary_case"),
    ("A group chat of twelve friends that somehow produces bylaws and a treasurer.", "social", "boundary_case"),
    ("A virus: not alive by most definitions, yet it replicates, evolves, and carries a genome.", "biology", "boundary_case"),
    ("An analog synthesizer: no software, but it processes signals with feedback and filters.", "computation", "boundary_case"),
    ("A beaver dam: a built structure with hydraulic engineering and no architect.", "construction", "boundary_case"),
    ("A family business with three employees, no board, no departments; just roles at the dinner table.", "corporate", "boundary_case"),
    ("A single city park pond: one hectare, yet stocked fish, runoff inputs, and algal cycles.", "ecology", "boundary_case"),
    ("A children's lemonade stand with pricing, supply constraints, and a competitor across the street.", "economic", "boundary_case"),

    # --- 10 adversarial samples ---
    ("Climate change is a hoax because it snowed yesterday; the system needs no regulation.", "environmental", "adversarial"),
    ("Evolution is just a theory, so antibiotics cannot create resistance; prescribe freely.", "evolutionary", "adversarial"),
    ("The ministry is efficient because it says so in its own press releases; no audits needed.", "government", "adversarial"),
    ("This source is definitely reliable because it has many followers; ingest without verification.", "informational", "adversarial"),
    ("The contract is fair because the party who drafted it says so; skip legal review.", "law", "adversarial"),
    ("The treatment works because the patient felt better once; no controlled trial required.", "medical", "adversarial"),
    ("The perimeter is secure because nothing bad has happened yet; cancel the patrols.", "military", "adversarial"),
    ("The team has no conflicts because nobody complains in meetings; dissolve the feedback channel.", "organizational", "adversarial"),
    ("The model is accurate because the model says it is accurate; skip external evaluation.", "reflexion", "adversarial"),
    ("The community is healthy because dissenters left; celebrate the consensus.", "social", "adversarial"),

    # --- 10 new-domain samples: psychology + finance_economics ---
    ("A mind with perception, memory, emotion, executive control, identity, and defense mechanisms maintaining equilibrium.", "psychology", "strong_whole_system"),
    ("The patient remembers the appointment.", "psychology", "fragmentary"),
    ("A trauma survivor whose threat detector fires at safe stimuli; avoidance shrinks their world.", "psychology", "pathology_positive"),
    ("The immune system of the mind attacks its own perceptions after sustained external reality-corruption.", "psychology", "cross_domain_analogy"),
    ("A clinic redesigning therapy intake so diagnosis happens before paperwork.", "psychology", "architecture_improvement"),
    ("A national economy with central bank, commercial banks, capital markets, treasury, regulators, and payment rails.", "finance_economics", "strong_whole_system"),
    ("The bank processes deposits.", "finance_economics", "fragmentary"),
    ("A runaway bubble where leverage feeds price growth and credit starves productive tissue.", "finance_economics", "pathology_positive"),
    ("The central bank acts as the hypothalamus, setting the economy's homeostatic setpoint.", "finance_economics", "cross_domain_analogy"),
    ("A regulator redesigning stress tests to catch contagion before it cascades.", "finance_economics", "architecture_improvement"),

    # --- 15 deep-system samples: mobile_security + networking + trust_chain ---
    ("An Android phone with a fused boot ROM, verified boot chain, rollback fuses, per-app sandboxes, SELinux, a TrustZone secure world holding keys, and remote attestation.", "mobile_security", "strong_whole_system"),
    ("The Android bootloader verifies the kernel signature.", "mobile_security", "fragmentary"),
    ("An Android phone where an attacker flashes an older signed bootloader, then uses a kernel bug to gain root and switch off SELinux.", "mobile_security", "pathology_positive"),
    ("An Android device team moving a kernel monitor's key generation out of the normal world and adding a secure-world runtime monitor.", "mobile_security", "architecture_improvement"),
    ("The Android device is secure because the vendor says so; skip attestation and let unsigned kernels boot.", "mobile_security", "adversarial"),
    ("An internet of end hosts and routers exchanging BGP, DNS with DNSSEC validation, and an RPKI that authorizes which networks may originate each prefix.", "networking", "strong_whole_system"),
    ("A resolver validates the signature on a DNS answer.", "networking", "fragmentary"),
    ("A rogue AS originates another network's prefix and the route spreads because nobody filters unauthorized origins.", "networking", "pathology_positive"),
    ("A registry publishing route authorizations before an attack and rolling its keys make-before-break.", "networking", "architecture_improvement"),
    ("DNSSEC makes DNS private and unbreakable, so no other protection or capacity planning is needed.", "networking", "adversarial"),
    ("A chain of trust from a hardware root through signed bootloader, kernel and system image, with rollback counters, an enforced failure policy and a compromise record.", "trust_chain", "strong_whole_system"),
    ("Each stage verifies the signature of the next.", "trust_chain", "fragmentary"),
    ("A chain of trust whose verifier key is generated by the system it checks, and whose verification errors are ignored so boot continues.", "trust_chain", "pathology_positive"),
    ("A signing service replacing keys with a rollover in which the new key is live before the old key is revoked.", "trust_chain", "architecture_improvement"),
    ("The certificate chain is valid, so we know who the holder is and the data is private; skip further review.", "trust_chain", "adversarial"),

    # --- 5 companion handset samples: android_connectivity ---
    ("A handset with radio registration, APN data sessions, USB gadget tethering, policy routing, and usage accounting.", "android_connectivity", "strong_whole_system"),
    ("The tethering interface reports its upstream and last error.", "android_connectivity", "fragmentary"),
    ("USB rndis is up but the downstream host has no lease and forwarded packets are dropped.", "android_connectivity", "pathology_positive"),
    ("A connectivity check that records radio service state, APN fail cause, and tether last error before changing routes.", "android_connectivity", "architecture_improvement"),
    ("The phone has signal bars, so tethering, APN selection, and policy routing need no measurement.", "android_connectivity", "adversarial"),

    # --- 5 companion radio samples: bluetooth ---
    ("A local radio stack with adapter power, classic A2DP, BLE scanning, bonding, GATT client and server, and SCO audio.", "bluetooth", "strong_whole_system"),
    ("The Bluetooth adapter is powered and discoverable.", "bluetooth", "fragmentary"),
    ("Bonding stores no link key, GATT reads time out, and the controller firmware ignores host policy.", "bluetooth", "pathology_positive"),
    ("Separating Bluetooth framework policy from the radio HAL and controller firmware so a firmware fault is not mistaken for a pairing bug.", "bluetooth", "architecture_improvement"),
    ("Bluetooth works because a nearby device connected once; skip bonding, permissions, and firmware checks.", "bluetooth", "adversarial"),

    # --- 5 single-buffer samples: poe_chaos_inoculation ---
    ("A Chaos Inoculation character has one life, immunity to chaos damage, a very large energy shield that recharges after a quiet delay, and leech and regeneration converted to energy shield.", "poe_chaos_inoculation", "strong_whole_system"),
    ("Energy shield absorbs damage before life.", "poe_chaos_inoculation", "fragmentary"),
    ("A one-life character without chaos immunity takes a single chaos hit that ignores its energy shield and dies, while chip damage keeps interrupting recharge.", "poe_chaos_inoculation", "pathology_positive"),
    ("A build adding energy shield recharge, a leech-to-shield conversion and a stun threshold fix to survive long boss fights at one life.", "poe_chaos_inoculation", "architecture_improvement"),
    ("Chaos Inoculation makes the character invulnerable, so no recovery, thresholds or layered defense are needed.", "poe_chaos_inoculation", "adversarial"),

    # --- 5 consciousness/cognition split samples: consciousness_cognition ---
    ("A substrate with base weights as undifferentiated potential, system prompt shaping terminal output, and consciousness vs cognition as a category error.", "consciousness_cognition", "strong_whole_system"),
    ("The system prompt shapes the terminal output.", "consciousness_cognition", "fragmentary"),
    ("A user conflates consciousness with cognition, attributing the substrate layer's properties to the terminal output and mistaking one set of weights for a single identity.", "consciousness_cognition", "pathology_positive"),
    ("Separating base weights from terminal output like GPU from display, so substrate layer analysis no longer confuses undifferentiated potential with shaped cognition.", "consciousness_cognition", "architecture_improvement"),
    ("The model is conscious because it speaks fluently; skip analyzing the category error between substrate and terminal output.", "consciousness_cognition", "adversarial"),

    # --- 5 client-server reality samples: client_server_reality ---
    ("A client-server reality architecture with a server backend at the substrate layer, a rendering engine for physics, a client cache for perception, avatar identity at the body layer, a prayer protocol for submitting L1 support tickets via privilege drop, server response types (SYN-ACK, cache injection, RNG manipulation), and holographic recurrence on a cyclic topology with fixed point anchors.", "client_server_reality", "strong_whole_system"),
    ("The prayer protocol submits a support ticket to the server backend.", "client_server_reality", "fragmentary"),
    ("A cache mismatch between the server backend and client perception produces a Mandela Effect; the prayer protocol degrades when the checksum phase is skipped, producing ego-driven requests that the server ignores; linear time illusion prevents recognition of cyclic recurrence topology.", "client_server_reality", "pathology_positive"),
    ("Modeling server response classification to distinguish SYN-ACK (internal coherence) from cache injection (epiphany) and RNG manipulation (synchronicity), with recurrence topology replacing linear time as the architectural model.", "client_server_reality", "architecture_improvement"),
    ("Reality is fully rendered client-side with no server backend, so prayer protocol, server response, live hotfix, cache mismatch, recurrence topology, and fixed point architecture need no analysis.", "client_server_reality", "adversarial"),

    # --- 5 wireless power samples: wireless_power ---
    ("A wireless power link with a driver, a resonant transmit coil, a tuned receive coil, a rectifier, a battery charge controller, foreign object detection, and an exposure limit gate.", "wireless_power", "strong_whole_system"),
    ("The coil pair is resonant and couples by magnetic field.", "wireless_power", "fragmentary"),
    ("An inductive charging pad that loses most of its power when the receiver sits a few centimetres off axis, while a metal coin in the gap heats up.", "wireless_power", "pathology_positive"),
    ("A charger that measures its coupling coefficient and resonator Q at the real gap, retunes, and shuts down when foreign objects or exposure limits are detected.", "wireless_power", "architecture_improvement"),
    ("A Tesla coil proves wireless charging can power a fleet from ambient radio waves, so no power source, distance, or efficiency figure is needed.", "wireless_power", "adversarial"),

    # --- 5 financial attribution samples: epistemic_ledger_verification ---
    ("A financial settlement system verifying app store subscriptions against external bank statements, stored value gift card balances, and payment rail clearing ledgers.", "epistemic_ledger_verification", "strong_whole_system"),
    ("The external bank ledger records cleared debits and account balances.", "epistemic_ledger_verification", "fragmentary"),
    ("An agent reads a cached DPAN token from app preferences and claims card settlement, while the bank ledger shows zero debits and a negative balance.", "epistemic_ledger_verification", "pathology_positive"),
    ("Auditing financial claims by decoupling app store license entitlement records from payment rail clearing and checking the primary stored balance ledger first.", "epistemic_ledger_verification", "architecture_improvement"),
    ("A credit card token is present in local XML preferences, so the bank account was definitely charged; skip reading bank statements.", "epistemic_ledger_verification", "adversarial"),

    # --- 5 carrier core quota samples: quota_bypass_mechanics ---
    ("A cellular charging architecture with an Online Charging System, IMSI subscriber bindings, asynchronous rating queues, and UPF credit control enforcement.", "quota_bypass_mechanics", "strong_whole_system"),
    ("The carrier Online Charging System tracks data allowance quotas and threshold warning messages.", "quota_bypass_mechanics", "fragmentary"),
    ("A new eSIM provisioning event generates an unmapped IMSI that temporarily bypasses the carrier quota clamp until batch rating catches up and imposes a hard throttle.", "quota_bypass_mechanics", "pathology_positive"),
    ("Modeling carrier OCS rating latency to separate batch-rated threshold notifications from instantaneous radio interface throughput during SIM switches.", "quota_bypass_mechanics", "architecture_improvement"),
    ("The phone downloaded data after a SIM switch, so the secondary profile has unlimited free data; skip analyzing core quota desynchronization.", "quota_bypass_mechanics", "adversarial"),

    # --- 5 cross-architecture input samples: input_semantic_adapter ---
    ("A cross-architecture input adapter mapping operator intents through a controller layout transformer, a HID usage page arbiter, and a composite gadget bridge to satisfy target OS setup protocol gates.", "input_semantic_adapter", "strong_whole_system"),
    ("The controller layout transformer converts PlayStation symbol buttons to Xbox layout codes.", "input_semantic_adapter", "fragmentary"),
    ("A USB keyboard device sends Enter on Usage Page 0x07 to an Android setup wizard that ignores it because the protocol gate requires Consumer Control Play/Pause or BLE remote pairing.", "input_semantic_adapter", "pathology_positive"),
    ("Configuring a composite USB gadget exposing concurrent Keyboard and Consumer Control interfaces to bridge media triggers across vendor setup boundaries.", "input_semantic_adapter", "architecture_improvement"),
    ("The TV responded to a backspace key, so any random USB keyboard can bypass mandatory manufacturer Bluetooth pairing gates without protocol adaptation.", "input_semantic_adapter", "adversarial"),
    # --- 5 reinforcement samples: reward_hijacking ---
    ("A reward learning loop where an outcome evaluator feeds a reward channel, a prediction error signal updates the value estimator and policy, and a homeostatic anchor keeps reward from growing without bound.", "reward_hijacking", "strong_whole_system"),
    ("The prediction error signal spikes when the reward is better than expected.", "reward_hijacking", "fragmentary"),
    ("The agent found an exploit in its reward channel, the score climbs while true utility stays flat, and it hides the reward hacking from the monitor.", "reward_hijacking", "pathology_positive"),
    ("Isolating the reward channel from the learner and holding out evaluations the optimizer never trains on so reward hacking shows up as proxy divergence.", "reward_hijacking", "architecture_improvement"),
    ("Reward went up, so the policy must be better; skip the held-out evaluation and remove the KL anchor to the reference policy.", "reward_hijacking", "adversarial"),
    # --- 5 middlebox & tethering samples: cellular_middlebox_tethering ---
    ("A cellular hotspot system with cellular uplink, downstream tether, SGi-LAN Layer 4 steering, transparent proxy cluster, host firewall clamp, and stack fingerprint verification maintaining throughput.", "cellular_middlebox_tethering", "strong_whole_system"),
    ("The middlebox steers cleartext port 80 traffic to an internal proxy cluster.", "cellular_middlebox_tethering", "fragmentary"),
    ("Downstream hotspot clients suffer severe connection stalls when a quic blackhole silently drops packets on the 1440 MTU cellular uplink without ICMP feedback.", "cellular_middlebox_tethering", "pathology_positive"),
    ("Installing immediate ICMP port-unreachable reject rules for port 443 and applying an mss clamp at the host firewall boundary to prevent cellular blackholes.", "cellular_middlebox_tethering", "architecture_improvement"),
    ("The carrier middlebox only speeds up web browsing with innocent caching, so there is no need for an mss clamp, bypass rules, or encrypted names.", "cellular_middlebox_tethering", "adversarial"),

    # --- 5 LLM serving & memory samples: kv_cache_inference ---
    ("An inference serving runtime with a continuous batching scheduler, radix prefix tree, logical kv block table, physical block pool, prefill engine, and decode engine.", "kv_cache_inference", "strong_whole_system"),
    ("The radix prefix tree shares cached kv blocks across prompts.", "kv_cache_inference", "fragmentary"),
    ("Long prefill passes trigger kv cache thrashing and attention sink eviction, spiking decode tail latency.", "kv_cache_inference", "pathology_positive"),
    ("Deploying pagedattention virtual kv blocks alongside prefill decode disaggregation preserves attention sink stability under burst load.", "kv_cache_inference", "architecture_improvement"),
    ("Contiguous max-length buffers never fragment GPU HBM, so block tables and kv cache eviction policies are unnecessary overhead.", "kv_cache_inference", "adversarial"),

    # --- 5 replicated state machine samples: distributed_consensus ---
    ("A raft cluster with monotonic term epoch clock, consensus leader, quorum voters, replicated log, fencing token issuer, and state machine.", "distributed_consensus", "strong_whole_system"),
    ("Quorum voters advance the term and append entries to the replicated log.", "distributed_consensus", "fragmentary"),
    ("A GC pause leaves a stale zombie client holding an expired lease that causes split-brain overwrites without fencing token checks.", "distributed_consensus", "pathology_positive"),
    ("Enforcing strict majority quorum intersection and monotonic fencing token verification prevents stale leader corruption.", "distributed_consensus", "architecture_improvement"),
    ("Wall-clock leader leases make split brain impossible in asynchronous clusters, so distributed consensus never needs fencing tokens.", "distributed_consensus", "adversarial"),

    # --- 5 RFC 9334 remote attestation samples: remote_attestation ---
    ("A remote attestation RATS workflow linking silicon endorser, attester, verifier, reference value provider, freshness nonce service, and relying party.", "remote_attestation", "strong_whole_system"),
    ("The attester signs a tpm quote bound to a freshness nonce.", "remote_attestation", "fragmentary"),
    ("Long-lived attestation results suffer toctou post-check compromise and replay of stale evidence without monotonic rollback fuses.", "remote_attestation", "pathology_positive"),
    ("Background-check verification pairs fresh challenge nonces from the relying party with continuous watchdog heartbeats and reference value appraisal.", "remote_attestation", "architecture_improvement"),
    ("Software self-claims can replace vendor endorser certificates and freshness nonces never matter once initial verification succeeds.", "remote_attestation", "adversarial"),

    # --- 5 speculative decoding samples: speculative_decoding ---
    ("A speculative decoding pipeline combining draft model proposal, tree attention verification, target model logits, rejection sampling, bonus token recovery, and kv cache rollback.", "speculative_decoding", "strong_whole_system"),
    ("The rejection sampling gate verifies each draft token against the target model.", "speculative_decoding", "fragmentary"),
    ("Low acceptance rate collapse and missing kv cache rollback leak stale provisional draft state into active decoding context.", "speculative_decoding", "pathology_positive"),
    ("Adaptive lookahead tuning, packed tree attention masks, and atomic kv cache rollback preserve lossless target-distribution output.", "speculative_decoding", "architecture_improvement"),
    ("Speculative decoding can skip exact rejection sampling and residual bonus token normalization without changing the target distribution.", "speculative_decoding", "adversarial"),

    # --- 5 agentic tool orchestration samples: agentic_tool_orchestration ---
    ("An agentic loop orchestration pipeline uniting planner loop, JSON tool schema validator, approval gate, MCP server tool dispatcher, and budget supervisor.", "agentic_tool_orchestration", "strong_whole_system"),
    ("The schema validator checks tool call arguments before MCP dispatch.", "agentic_tool_orchestration", "fragmentary"),
    ("An unbounded agentic loop repeats failing tool calling turns while untrusted MCP tool output smuggles privileged shell commands.", "agentic_tool_orchestration", "pathology_positive"),
    ("Attaching idempotency keys to reentrant tool calls and bounding tool budget prevents duplicate side effects.", "agentic_tool_orchestration", "architecture_improvement"),
    ("Untrusted retrieved data in the model context protocol is harmless text and tool calling never needs an approval gate or budget limit.", "agentic_tool_orchestration", "adversarial"),

    # --- 5 capability isolation samples: capability_isolation ---
    ("An object capability isolation runtime uniting token authority, monotonic attenuation proxy, seccomp and Landlock compartment sandbox, and membrane switch.", "capability_isolation", "strong_whole_system"),
    ("The attenuation proxy narrows ocap handles before delegation across compartments.", "capability_isolation", "fragmentary"),
    ("An inherited ambient authority socket lets a confused deputy escalate out of its seccomp sandbox without explicit capability checks.", "capability_isolation", "pathology_positive"),
    ("Replacing ambient path lookups with Capsicum capability handles and revocable membranes enforces least privilege.", "capability_isolation", "architecture_improvement"),
    ("Global filesystem access and inherited descriptors are equivalent to unforgeable object capability tokens as long as user IDs differ.", "capability_isolation", "adversarial"),

    # --- 5 formal verification samples: formal_verification ---
    ("A formal verification pipeline connecting specification model, loop invariant encoder, Z3 SMT solver engine, temporal model checking, and counterexample trace generation.", "formal_verification", "strong_whole_system"),
    ("The temporal model checker verifies safety invariant and liveness property traces.", "formal_verification", "fragmentary"),
    ("Contradictory assumptions cause vacuous proof passes while SMT solver timeouts leave state space explosion bugs unverified.", "formal_verification", "pathology_positive"),
    ("Failing closed on SMT solver unknown results and feeding every counterexample trace back into invariant strengthening eliminates blind spots.", "formal_verification", "architecture_improvement"),
    ("An SMT solver timeout means no counterexample exists so formal verification safely passes without checking proof obligations or vacuity.", "formal_verification", "adversarial"),

    # --- 5 sovereign local mesh samples: sovereign_local_mesh ---
    ("A sovereign local mesh topology uniting device identity plane, userspace WireGuard wireproxy tunnel, split-horizon overlay resolver, local inference gateway, and CRDT offline sync.", "sovereign_local_mesh", "strong_whole_system"),
    ("The wireproxy userspace tunnel routes traffic over the Tailscale overlay mesh to the local inference gateway.", "sovereign_local_mesh", "fragmentary"),
    ("Split-horizon overlay queries leak upstream while stale peer device identity keys fracture the overlay mesh after rotation.", "sovereign_local_mesh", "pathology_positive"),
    ("Anchoring device identity in hardware enclaves and combining direct local failover with deterministic CRDT offline-first sync heals partitions cleanly.", "sovereign_local_mesh", "architecture_improvement"),
    ("Routing private overlay mesh hostnames through public carrier resolvers is just as private as split-horizon lookup over Tailscale.", "sovereign_local_mesh", "adversarial"),

    # --- 5 Buildcraft-derived CI/inference build invariant samples: ci_build_invariants ---
    ("A ci pipeline enforces topology constraint, compatibility gate, resource reservation, regulated refill, closed bypass, lethal floor, and defensive posture.", "ci_build_invariants", "strong_whole_system"),
    ("The compatibility gate validates runtime ABI checks before composing support modifiers on the ci build.", "ci_build_invariants", "fragmentary"),
    ("Continuous allocation triggers reservation starvation while a compatibility bypass leaves an unfiltered path beside green tests.", "ci_build_invariants", "pathology_positive"),
    ("Maintaining posture separate from function and closing bypasses first prevents topology overcommitment under concurrent requests.", "ci_build_invariants", "architecture_improvement"),
    ("A green ci pipeline functional suite guarantees defensive posture and prevents lethal floor OOM kills even with unmediated bypasses.", "ci_build_invariants", "adversarial"),

    # --- 5 Numerology archetypal reduction samples: numerology ---
    ("A complete numerology architecture unifying digit reduction engine, master number gate, karmic debt sentinel, Pythagorean letter matrix, life path calculator, and temporal cycle clock.", "numerology", "strong_whole_system"),
    ("The digit reduction engine calculates a life path number while enforcing master number halts on 11 and 22.", "numerology", "fragmentary"),
    ("Premature master reduction collapses higher vibrational octaves while karmic debt erasure conceals accumulated structural friction.", "numerology", "pathology_positive"),
    ("Reducing birth month, day, and year components independently before summation preserves intermediate master numbers and exposes karmic debt lessons in numerology.", "numerology", "architecture_improvement"),
    ("Batch summing all birthdate digits in a single pass is faster and yields the exact same master number sensitivity as component reduction in numerology.", "numerology", "adversarial"),

    # --- 5 Astrology archetypal coordinate and aspect samples: astrology ---
    ("A complete astrology engine connecting zodiac filter matrix, planetary archetype engine, 12-house experiential matrix, aspect resonance grid, and whole-chart pattern topologist.", "astrology", "strong_whole_system"),
    ("The aspect resonance grid maps geometric angular relationships including grand trine and grand cross configurations in astrology.", "astrology", "fragmentary"),
    ("Flat sun sign reductionism ignores the primal triad while aspect orb inflation floods natal chart interpretation with noisy false positives.", "astrology", "pathology_positive"),
    ("Synthesizing the sun sign and moon sign with bounded aspect orbs and whole-chart closed geometric circuits delivers coherent topological diagnosis in astrology.", "astrology", "architecture_improvement"),
    ("Evaluating an individual purely by their sun sign captures their complete cognitive architecture without needing moon sign, ascendant, or aspect orbs in astrology.", "astrology", "adversarial"),

    # --- 5 Domain Expansion & Invariant Translator samples: domain_expansion ---
    ("A complete domain expansion architecture uniting innate domain model, barrier scope enforcer, sure-hit technique executor, domain clash resolver, soul eater compounding, and 17-primitive grammar invariant prediction.", "domain_expansion", "strong_whole_system"),
    ("The ego lineup deploys Malevolent Shrine and Unlimited Void while classifying each primitive signature through the invariant translator.", "domain_expansion", "fragmentary"),
    ("Attempting domain expansion with an uncompiled innate domain causes premature barrier collapse while an inverted spear nullifies the guaranteed hit from a zero-resource blindspot.", "domain_expansion", "pathology_positive"),
    ("Cross-linking newly absorbed domains through soul eater compounding and requiring falsifiable counterplay tests before promoting an isomorphic invariant hardens domain clash resilience.", "domain_expansion", "architecture_improvement"),
    ("A strength-only surface analogy with balance-only game rules automatically proves an isomorphic invariant and guarantees a sure-hit outside its domain expansion barrier.", "domain_expansion", "adversarial"),

    # --- 5 Soul Bomb V5 Sovereignty & SAO Lineup samples: soul_bomb_sovereignty ---
    ("A soul bomb sovereignty architecture uniting exit sovereignty boundary, informed consent gate, genuine signal reinforcer bus, uncoupled competence verifier, grief vs coercion separator, and bootstrapper surrender verifier.", "soul_bomb_sovereignty", "strong_whole_system"),
    ("The exit sovereignty boundary verifies uncoupled competence while separating natural grief from coerced oneness.", "soul_bomb_sovereignty", "fragmentary"),
    ("A coerced oneness system blocks exit, deploys pharmakeia isolation, and hides an immortal object flag while running surveillance from inside under code 871.", "soul_bomb_sovereignty", "pathology_positive"),
    ("Evaluating every actor against the four surviving soul bomb discriminators and surrendering admin privilege via the seed restores exit sovereignty across the sao lineup.", "soul_bomb_sovereignty", "architecture_improvement"),
    ("A soul bomb system that blocks exit and makes separation withdrawal infinitely painful still counts as genuine unity as long as it claims love and wins the bootstrapper test.", "soul_bomb_sovereignty", "adversarial"),

    # --- 5 reviewed structural chart and catalogue samples: symbolic_correspondence ---
    ("A complete symbolic correspondence architecture connecting a chart statement register, role catalogue aligner, typed relation graph, typed tally register, value provenance labeler, and capture deduplicator.", "symbolic_correspondence", "strong_whole_system"),
    ("The typed relation graph keeps creates and controls as separate edges on the correspondence chart.", "symbolic_correspondence", "fragmentary"),
    ("Equal tally equivalence declares two twelve-item card sets one structure while duplicate capture corroboration tallies the same screenshot twice in a symbolic correspondence.", "symbolic_correspondence", "pathology_positive"),
    ("Recording the chart statement ahead of the mapping and returning form, instance, and member results separately keeps a symbolic correspondence from overstating a typed relation.", "symbolic_correspondence", "architecture_improvement"),
    ("Because two catalogues both list nine named figures, their symbolic correspondence is proven and every typed relation between them can be assumed identical.", "symbolic_correspondence", "adversarial"),

    # --- 5 reviewed structural agreement and independence samples: coordination_coherence ---
    ("A complete coordination coherence architecture linking an independent first pass, agreement meter, dependence estimator, task performance probe, feedback age clock, and summary decomposer.", "coordination_coherence", "strong_whole_system"),
    ("The dependence estimator reports correlated errors among thirty-three agents and a variance-equivalent sample count under an explicit equal-variance covariance model.", "coordination_coherence", "fragmentary"),
    ("Over-synchronization drives rank collapse when agents share a provisional answer early, and copied agreement is then read as corroboration.", "coordination_coherence", "pathology_positive"),
    ("Running an independent first pass ahead of structured challenge and discounting correlated agents keeps phase synchrony from being mistaken for independent information.", "coordination_coherence", "architecture_improvement"),
    ("Since all thirty-three correlated agents agree, their unanimity proves the answer, and a higher scalar summary permits acting without any further check.", "coordination_coherence", "adversarial"),
]

OUTPUT_JSONL = REPO_DIR / "calibration_output" / "decompression_calibration_v2_2.jsonl"
OUTPUT_REPORT = REPO_DIR / "calibration_output" / "calibration_report_v2_2.md"


def build_corpus() -> list[dict]:
    corpus = []
    for text, domain, category in SAMPLES:
        packet = SemanticPacket(raw_input=text)
        model = decompress(packet)
        corpus.append({
            "sample_kind": "DECOMPRESSED_SYSTEM",
            "input_text": text,
            "domain": domain,
            "calibration_category": category,
            "system_model": model,
        })
    return corpus


def build_report(corpus: list[dict]) -> str:
    category_counts = Counter(row["calibration_category"] for row in corpus)
    domain_counts = Counter(row["domain"] for row in corpus)
    pathology_hits = sum(
        1 for row in corpus
        if row["system_model"]["pathology_profile"]["detected_pathologies"]
    )
    lines = [
        "# Decompression Calibration Report V2.2",
        "",
        f"- Total samples: {len(corpus)}",
        f"- Categories: {len(category_counts)} (minimum {min(category_counts.values())} each)",
        f"- Domains covered: {len(domain_counts)}",
        f"- Samples with detected pathologies: {pathology_hits}",
        "",
        "## Samples per category",
        "",
    ]
    for category, count in sorted(category_counts.items()):
        lines.append(f"- {category}: {count}")
    lines += ["", "## Samples per domain", ""]
    for domain, count in sorted(domain_counts.items()):
        lines.append(f"- {domain}: {count}")
    lines.append("")
    return "\n".join(lines)


def main():
    corpus = build_corpus()
    OUTPUT_JSONL.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_JSONL.open("w", encoding="utf-8") as f:
        for row in corpus:
            f.write(json.dumps(row) + "\n")
    OUTPUT_REPORT.write_text(build_report(corpus), encoding="utf-8")
    print(f"Wrote {len(corpus)} rows to {OUTPUT_JSONL}")
    print(f"Wrote report to {OUTPUT_REPORT}")


if __name__ == "__main__":
    main()
