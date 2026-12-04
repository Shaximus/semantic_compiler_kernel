"""Baseline organs for an ordinary networked service. Used when no specific family matches."""
from semantic_compiler.expansion.organs.model import Organ, OrganFamily

GENERIC_SERVICE = OrganFamily(
    family_id="generic_service",
    name="Generic networked service",
    description=(
        "The controls almost any application with users and persistent state needs. Fallback family when the "
        "text matches no more specific one."
    ),
    strong_terms=(),
    route_terms=(),
    templates=(),
    organs=(
        Organ(
            "input_validation", "Input validation", "P0", "immune_system", "pathogen",
            ("input validation", "validat*", "sanitiz*", "schema", "allowlist"),
            "validate and bound every external input at the trust boundary before it reaches business logic",
        ),
        Organ(
            "authn_authz", "Authentication and authorization", "P0", "immune_system", "metastasis",
            ("authentication", "authorization", "authn", "authz", "oauth", "login", "rbac", "access control",
             "jwt", "session*"),
            "authenticate callers and authorize each action against least-privilege roles, deny by default",
        ),
        Organ(
            "error_handling", "Error handling and timeouts", "P0", "homeostasis", "acute",
            ("error handling", "exception*", "retry", "retries", "fallback*", "graceful*", "timeout*"),
            "handle failures explicitly with timeouts, bounded retries and a degraded mode instead of unhandled "
            "exceptions",
        ),
        Organ(
            "persistence_migrations", "Persistence, migrations and backup", "P1", "homeostasis", "chronic",
            ("migration*", "backup*", "point in time recovery", "versioned schema", "alembic", "flyway"),
            "version the data schema with tested migrations and take restorable backups",
        ),
        Organ(
            "observability", "Logging, metrics and alerting", "P1", "diagnosis", "chronic",
            ("logging", "logs", "metrics", "tracing", "monitoring", "alert*", "observability"),
            "emit structured logs, metrics and traces and alert on symptoms users feel",
        ),
        Organ(
            "resource_limits", "Resource limits and backpressure", "P1", "homeostasis", "cancer",
            ("rate limit", "quota*", "backpressure", "circuit breaker*", "autoscal*", "concurrency limit*"),
            "bound request rate, memory and concurrency so one client or one bug cannot exhaust the service",
        ),
        Organ(
            "config_secrets", "Configuration and secret management", "P1", "quarantine", "metastasis",
            ("secrets manager", "vault", "environment variable*", "config management", "secret rotation"),
            "keep secrets out of source and images, load them from a manager and rotate them",
        ),
        Organ(
            "automated_tests", "Automated tests and CI", "P1", "vaccination", "chronic",
            ("unit test*", "integration test*", "test suite", "continuous integration", "regression test*", "ci"),
            "cover core behaviour with automated tests that run on every change",
        ),
        Organ(
            "safe_deployment", "Safe deployment and rollback", "P1", "remission", "acute",
            ("rollback", "blue green", "canary", "feature flag*", "rollout", "roll back"),
            "ship behind a staged rollout with a tested rollback path",
            requires=("observability",),
        ),
    ),
)
