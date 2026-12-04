"""Registry of organ families."""
from semantic_compiler.expansion.organs.catalog_agent import AGENT_SERVICE
from semantic_compiler.expansion.organs.catalog_generic import GENERIC_SERVICE
from semantic_compiler.expansion.organs.catalog_inference import LOCAL_INFERENCE
from semantic_compiler.expansion.organs.model import OrganFamily

FAMILIES: dict[str, OrganFamily] = {
    f.family_id: f for f in (AGENT_SERVICE, LOCAL_INFERENCE, GENERIC_SERVICE)
}
