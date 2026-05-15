"""In-memory canary registry — replace with persistent store in production."""

from canary_fabric.models import CanaryDefinition


class CanaryRegistry:
    def __init__(self) -> None:
        self._canaries: dict[str, CanaryDefinition] = {}

    def register(self, canary: CanaryDefinition) -> CanaryDefinition:
        self._canaries[canary.canary_id] = canary
        return canary

    def get(self, canary_id: str) -> CanaryDefinition | None:
        return self._canaries.get(canary_id)

    def list_all(self, active_only: bool = True) -> list[CanaryDefinition]:
        items = list(self._canaries.values())
        if active_only:
            items = [c for c in items if c.active]
        return items

    def unregister(self, canary_id: str) -> bool:
        if canary_id in self._canaries:
            del self._canaries[canary_id]
            return True
        return False


registry = CanaryRegistry()
