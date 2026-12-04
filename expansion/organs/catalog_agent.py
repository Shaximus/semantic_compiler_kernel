"""Organs for LLM agent services that call tools (template: agentic_tool_orchestration)."""
from semantic_compiler.expansion.organs.model import Organ, OrganFamily

AGENT_SERVICE = OrganFamily(
    family_id="agent_service",
    name="LLM agent / tool-orchestration service",
    description=(
        "A service in which a model plans and invokes tools that can read, write or execute. "
        "The organs are the controls that keep tool authority bounded, observable and recoverable."
    ),
    strong_terms=(
        "llm agent", "ai agent", "agentic", "tool call", "tool calling", "tool use", "function calling",
        "subagent", "coding agent", "autonomous agent", "agent loop",
    ),
    # "mcp" alone also describes plain tool providers, so it is weak evidence.
    route_terms=("agent", "planner", "tool router", "tool dispatcher", "shell commands", "orchestrator", "mcp"),
    templates=("agentic_tool_orchestration",),
    organs=(
        Organ(
            "tool_sandbox", "Execution sandbox / blast-radius boundary", "P0", "quarantine", "metastasis",
            ("sandbox*", "container*", "isolated environment", "jail", "seccomp", "landlock", "gvisor",
             "firecracker", "microvm", "bubblewrap", "chroot", "virtual machine"),
            "run tool execution in an isolated environment with no ambient credentials, a read-only root and an "
            "explicit network and filesystem allowlist, so a bad call cannot reach the host",
            guards=("unapproved_privilege_escalation",),
        ),
        Organ(
            "permission_gate", "Permission and approval gate", "P0", "immune_system", "metastasis",
            ("permission*", "approval*", "approve*", "human approval", "confirmation", "allowlist",
             "allow list", "least privilege", "rbac", "scoped token*", "policy gate", "authoriz*",
             "human in the loop"),
            "put a policy check in front of every irreversible or privileged tool call: least-privilege scopes "
            "per tool, and explicit human or policy approval for destructive actions",
            guards=("unapproved_privilege_escalation",),
            requires=("audit_log",),
        ),
        Organ(
            "schema_validation", "Tool-argument schema validation", "P0", "immune_system", "acute",
            ("schema validat*", "json schema", "schema validator", "argument validat*", "typed argument*",
             "strict schema", "tool contract*", "pydantic", "jsonschema"),
            "validate every tool call against a strict typed schema before dispatch and reject, rather than "
            "repair, calls that do not match",
            guards=("schema_hallucination_mismatch",),
        ),
        Organ(
            "injection_defense", "Prompt-injection defence for untrusted content", "P0", "immune_system", "pathogen",
            ("prompt injection", "injection defense*", "injection defence*", "untrusted", "taint*",
             "spotlighting", "instruction hierarchy", "content isolation", "sanitiz*"),
            "treat tool output, retrieved documents and web content as untrusted data: mark provenance, never let "
            "it carry instructions, and require approval before it can trigger a privileged action",
            guards=("indirect_prompt_injection",),
        ),
        Organ(
            "budget_supervisor", "Budget, rate and retry supervisor", "P0", "homeostasis", "cancer",
            ("rate limit", "token budget", "budget*", "timeout*", "max turns", "turn limit", "depth limit",
             "quota*", "circuit breaker*", "backoff", "spend cap", "cost cap", "retry limit", "watchdog"),
            "cap turns, tokens, wall-clock time, tool depth and parallelism, add exponential backoff, and stop with "
            "a circuit breaker instead of retrying a failing call without bound",
            guards=("infinite_retry_loop",),
        ),
        Organ(
            "audit_log", "Append-only audit trail", "P1", "diagnosis", "chronic",
            ("audit log", "audit trail", "append only", "tracing", "trace log", "observability", "telemetry",
             "structured log*", "action log", "event log"),
            "record every plan step, tool call, argument, result and approval in an append-only log so any action "
            "can be attributed and replayed",
        ),
        Organ(
            "rollback_recovery", "Rollback, checkpoint and idempotency", "P1", "remission", "sepsis",
            ("rollback", "roll back", "undo", "checkpoint*", "snapshot*", "transaction*", "revert*",
             "idempotency", "idempotent", "restore point"),
            "make side effects reversible or idempotent: checkpoint before mutation, key calls by idempotency "
            "token, and keep a tested path back to the last good state",
            guards=("reentrant_side_effect_storm",),
            requires=("audit_log",),
        ),
        Organ(
            "output_verifier", "Independent output verification", "P1", "immune_system", "acute",
            ("verifier", "verification", "check output", "self check", "critic", "evaluator", "review step",
             "validates output", "validate output"),
            "check results with something other than the model that produced them (tests, schema, a second "
            "reviewer) before acting on or returning them",
        ),
        Organ(
            "secrets_isolation", "Credential and secret isolation", "P1", "quarantine", "metastasis",
            ("secrets manager", "vault", "credential broker", "scoped credential*", "short lived credential*",
             "secret redaction", "credential isolation"),
            "keep credentials out of prompts and tool sandboxes: broker short-lived, scoped credentials per call "
            "and redact secrets from logs and context",
            requires=("tool_sandbox",),
        ),
        Organ(
            "kill_switch", "Emergency stop and human oversight", "P1", "acute", "acute",
            ("kill switch", "emergency stop", "stop button", "abort*", "interrupt*", "human oversight",
             "human in the loop", "cancel*"),
            "provide an out-of-band way for a human to halt the agent and revoke its credentials immediately, "
            "and test that it works under load",
        ),
        Organ(
            "state_memory", "Durable state and memory store", "P2", "remission", "chronic",
            ("scratchpad", "persistent state", "session state", "memory store", "vector store", "state store"),
            "persist plan and observation state outside the context window with integrity checks, so a restart "
            "resumes instead of repeating side effects",
        ),
    ),
)
