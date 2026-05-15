from pathlib import Path

import yaml

from canary_fabric.models import CanaryDefinition, CanaryLayer, CanaryType, TenantContext
from canary_fabric.registry import registry


def load_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_tenant_templates(config_dir: Path) -> list[dict]:
    templates_dir = config_dir / "tenant-templates"
    if not templates_dir.is_dir():
        return []
    templates: list[dict] = []
    for path in sorted(templates_dir.glob("*.yaml")):
        templates.append(load_yaml(path))
    return templates


def seed_canaries_from_config(config_dir: Path) -> int:
    """Load canary-types.yaml and tenant templates into the registry."""
    types_path = config_dir / "canary-types.yaml"
    if types_path.is_file():
        load_yaml(types_path)  # validates file exists; types doc is reference metadata

    count = 0
    for template in load_tenant_templates(config_dir):
        tenant_data = template.get("tenant", {})
        tenant = TenantContext(**tenant_data)
        for decoy in template.get("canaries", []):
            canary = CanaryDefinition(
                canary_id=decoy["canary_id"],
                canary_type=CanaryType(decoy["canary_type"]),
                layer=CanaryLayer(decoy["layer"]),
                name=decoy["name"],
                description=decoy.get("description"),
                tenant=tenant,
                resource_uri=decoy.get("resource_uri"),
                tags=decoy.get("tags", {}),
                active=decoy.get("active", True),
            )
            registry.register(canary)
            count += 1
    return count
