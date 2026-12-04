"""Organs for local LLM inference servers.

Templates: ``kv_cache_inference``, ``speculative_decoding`` and ``ci_build_invariants`` (the Buildcraft
compute ontology). The speculative-decoding organs mirror the completion layers in
``expansion.gem_decode.archetypes`` (acceptance calibration, cadence governor, resource sustain) and
apply only when the text claims speculation.
"""
from semantic_compiler.expansion.organs.model import Organ, OrganFamily

_SPECULATION = (
    "speculative decoding", "speculative", "draft model", "draft token*", "mtp", "multi token prediction",
    "medusa", "eagle", "lookahead decoding",
)

LOCAL_INFERENCE = OrganFamily(
    family_id="local_inference",
    name="Local LLM inference server",
    description=(
        "A GPU-resident serving stack with a KV cache, batching and optionally speculation. The organs keep "
        "a finite VRAM pool from being overcommitted, thrashed or silently corrupted."
    ),
    strong_terms=(
        "inference server", "kv cache", "paged attention", "pagedattention", "vllm", "sglang", "llama.cpp",
        "speculative decoding", "continuous batching", "tensorrt", "ollama", "gguf", "inference engine",
    ),
    route_terms=("inference", "vram", "gpu", "batching", "draft model", "quantization", "decode", "prefill"),
    templates=("kv_cache_inference", "speculative_decoding", "ci_build_invariants"),
    organs=(
        Organ(
            "admission_control", "Admission control and backpressure", "P0", "immune_system", "acute",
            ("admission control", "admission guard", "load shedding", "backpressure", "max concurrency",
             "queue limit*", "request limit*", "concurrency limit*"),
            "bound concurrent sequences and queue depth against the KV pool, shed or queue the excess, and "
            "refuse requests that cannot fit instead of admitting them and thrashing",
            guards=("kv_cache_thrashing",),
        ),
        Organ(
            "kv_block_management", "Paged KV block management", "P0", "homeostasis", "sepsis",
            ("paged kv", "pagedattention", "paged attention", "block table", "block pool", "kv block*",
             "paged cache"),
            "allocate the KV cache in fixed-size blocks behind a logical table so fragmentation cannot turn a "
            "local shortage into an out-of-memory cascade",
            guards=("memory_fragmentation_oom",),
        ),
        Organ(
            "eviction_policy", "Eviction and offload policy", "P0", "treatment", "acute",
            ("eviction", "evict*", "lru", "offload*", "preempt*", "swap*"),
            "define what is evicted or offloaded when the pool is full (recompute, swap or preempt) and measure "
            "its hit rate, so pressure degrades throughput instead of causing thrash",
            guards=("kv_cache_thrashing",),
        ),
        Organ(
            "vram_budget", "VRAM reservation and headroom", "P0", "homeostasis", "acute",
            ("vram budget", "memory budget", "gpu memory utilization", "memory fraction", "mem fraction",
             "reserve vram", "reserved vram", "kv cache budget", "oom guard", "headroom"),
            "reserve VRAM for weights, activations and the KV pool up front and keep headroom, so growth hits a "
            "configured limit and not an out-of-memory kill",
            guards=("overflow_to_lethal",),
        ),
        Organ(
            "sink_preservation", "Attention-sink preservation", "P1", "treatment", "autoimmune",
            ("attention sink*", "sink token*", "streamingllm", "preserve sink*", "preserved sink*"),
            "pin the initial sink tokens against eviction, since dropping them corrupts attention for the whole "
            "sequence",
            guards=("attention_sink_eviction",),
        ),
        Organ(
            "prefill_decode_isolation", "Prefill/decode isolation", "P1", "quarantine", "inflammation",
            ("disaggregat*", "chunked prefill", "prefill decode", "separate prefill", "prefill and decode"),
            "separate or chunk long prefills so they cannot stall latency-sensitive decode steps",
            guards=("prefill_decode_interference",),
        ),
        Organ(
            "compatibility_gate", "Compatibility and version gate", "P1", "quarantine", "pathogen",
            ("compatibility check*", "compatibility matrix", "abi", "driver version", "cuda version",
             "version pin*", "pinned version*", "version check*"),
            "check runtime, driver, CUDA and model-format compatibility before load and refuse to start on a "
            "mismatch rather than failing mid-serve",
            guards=("compatibility_bypass",),
        ),
        Organ(
            "observability_metrics", "Latency, throughput and cache metrics", "P1", "diagnosis", "chronic",
            ("metrics", "prometheus", "latency", "tokens per second", "throughput", "tracing", "profil*",
             "telemetry", "grafana"),
            "export queue depth, KV occupancy, hit rate, time-to-first-token and tokens per second, so "
            "degradation is seen before users report it",
        ),
        Organ(
            "oom_recovery", "Fault recovery and graceful degradation", "P1", "remission", "acute",
            ("watchdog", "health check*", "graceful degradation", "fallback*", "oom recovery", "auto restart",
             "restart policy"),
            "detect a wedged or out-of-memory worker, shed load, restart it and resume, with a smaller-batch or "
            "smaller-model fallback",
        ),
        Organ(
            "model_integrity", "Model weight integrity", "P2", "quarantine", "pathogen",
            ("checksum*", "sha256", "hash check*", "signature*", "safetensors", "signed weights",
             "weights integrity", "pinned weights"),
            "verify weight files by hash or signature at load and load only from a pinned source",
        ),
        Organ(
            "prefix_reuse", "Prefix cache reuse", "P2", "vaccination", "chronic",
            ("prefix cache", "prefix caching", "radix*", "prefix reuse", "radixattention"),
            "share KV blocks across common prefixes so repeated system prompts are not recomputed",
        ),
        # Speculative decoding (conditional). Mirrors the Buildcraft completion layers: qualification
        # accuracy -> acceptance calibration, cooldown breakpoint -> cadence governor, execution-cost
        # sustain -> KV rollback and verification cost.
        Organ(
            "rejection_sampler", "Rejection sampler / draft verification", "P0", "diagnosis", "autoimmune",
            ("rejection sampl*", "accept reject", "verifier", "verification", "tree attention verif*"),
            "verify every drafted token against the target distribution with rejection sampling so speculation "
            "cannot change the output distribution",
            guards=("distribution_drift_violation",),
            applies_if=_SPECULATION,
        ),
        Organ(
            "kv_rollback", "KV rollback after rejection", "P0", "homeostasis", "sepsis",
            ("kv rollback", "cache rollback", "rollback kv", "truncate kv", "discard rejected", "kv cache rollback"),
            "truncate or roll back KV entries for rejected draft tokens so ghost state cannot leak into later "
            "steps",
            guards=("kv_cache_ghost_state",),
            applies_if=_SPECULATION,
        ),
        Organ(
            "acceptance_calibration", "Acceptance-rate monitoring and calibration", "P1", "diagnosis", "chronic",
            ("acceptance rate", "acceptance calibration", "draft accuracy", "acceptance length", "accepted token*"),
            "measure draft acceptance per workload and retune or disable speculation when it collapses, since "
            "rejected branches cost more than they save",
            guards=("acceptance_rate_collapse",),
            applies_if=_SPECULATION,
        ),
        Organ(
            "adaptive_speculation", "Adaptive speculation length (cadence governor)", "P1", "vaccination", "acute",
            ("adaptive k", "adaptive speculation", "dynamic k", "speculation length", "cadence governor",
             "tree width", "adaptive draft", "speculation depth", "draft length"),
            "adapt speculation length and tree width to measured acceptance and free memory so wide trees do "
            "not thrash the cache",
            guards=("tree_width_memory_thrash",),
            applies_if=_SPECULATION,
        ),
    ),
)
