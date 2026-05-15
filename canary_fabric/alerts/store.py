from canary_fabric.models import SecurityAlert


class AlertStore:
    def __init__(self) -> None:
        self._alerts: list[SecurityAlert] = []

    def save(self, alert: SecurityAlert) -> SecurityAlert:
        self._alerts.append(alert)
        return alert

    def list_recent(self, limit: int = 100) -> list[SecurityAlert]:
        return list(reversed(self._alerts[-limit:]))

    def get(self, alert_id: str) -> SecurityAlert | None:
        for a in reversed(self._alerts):
            if a.alert_id == alert_id:
                return a
        return None


alert_store = AlertStore()
