from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, Field

from canary_fabric.models.canary import CanaryType
from canary_fabric.models.tenant import TenantContext


class ActorType(StrEnum):
    WORKLOAD = "workload"
    HUMAN_ADMIN = "human_admin"
    CI_CD_RUNNER = "ci_cd_runner"
    EXTERNAL = "external"
    UNKNOWN = "unknown"


class TouchAction(StrEnum):
    CREDENTIAL_USE = "credential_use"
    API_ACCESS = "api_access"
    SECRET_READ = "secret_read"
    DNS_LOOKUP = "dns_lookup"
    TCP_CONNECT = "tcp_connect"
    HTTP_GET = "http_get"
    HTTP_POST = "http_post"
    ENV_VAR_READ = "env_var_read"
    FILE_READ = "file_read"
    ENUMERATION = "enumeration"


class CanaryTouchEvent(BaseModel):
    """Inbound signal when a decoy is touched — from honeypot agent, cloud trail, or K8s audit."""

    event_id: str | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    canary_id: str
    canary_type: CanaryType
    tenant: TenantContext
    action: TouchAction
    actor_type: ActorType = ActorType.UNKNOWN
    source_ip: str | None = None
    source_workload: str | None = Field(
        None,
        description="K8s pod/service account or cloud workload identity",
    )
    source_principal: str | None = Field(None, description="IAM ARN, K8s user, or SSO subject")
    user_agent: str | None = None
    request_path: str | None = None
    metadata: dict[str, str] = Field(default_factory=dict)
