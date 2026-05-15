from pathlib import Path

from canary_fabric.registry import registry
from canary_fabric.tenant.loader import seed_canaries_from_config


def test_seed_canaries_from_config():
    registry._canaries.clear()
    config_dir = Path(__file__).resolve().parents[1] / "config"
    count = seed_canaries_from_config(config_dir)
    assert count >= 6
    assert registry.get("canary-ent-012-fake-cloud-key-01") is not None
