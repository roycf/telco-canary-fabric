from enum import StrEnum

from pydantic import BaseModel, Field

from canary_fabric.models.tenant import TenantContext


class CanaryLayer(StrEnum):
    CLOUD = "cloud"
    KUBERNETES = "kubernetes"
    CORE_5G_PASSIVE = "5g_core_passive"
    EDGE_ADJACENT = "edge_adjacent"
    DEVOPS = "devops"


class CanaryType(StrEnum):
    FAKE_CLOUD_KEY = "fake-cloud-key"
    FAKE_IAM_ROLE = "fake-iam-role"
    FAKE_STORAGE_BUCKET = "fake-storage-bucket"
    FAKE_DB_CONNECTION = "fake-db-connection"
    FAKE_K8S_SECRET = "fake-k8s-secret"
    FAKE_SERVICE_ACCOUNT = "fake-service-account"
    FAKE_INTERNAL_SERVICE = "fake-internal-service"
    FAKE_REGISTRY_TOKEN = "fake-registry-token"
    FAKE_NRF_ADMIN_API = "fake-nrf-admin-api"
    FAKE_MANAGEMENT_DOC = "fake-management-doc"
    FAKE_N6_ENDPOINT = "fake-n6-endpoint"
    FAKE_DIAGNOSTIC_URL = "fake-diagnostic-url"


class CanaryDefinition(BaseModel):
    """Registered decoy asset — legitimate 5G NFs must never interact with this."""

    canary_id: str
    canary_type: CanaryType
    layer: CanaryLayer
    name: str
    description: str | None = None
    tenant: TenantContext
    resource_uri: str | None = Field(
        None,
        description="Cloud ARN, K8s object path, or internal URL identifying the decoy",
    )
    tags: dict[str, str] = Field(default_factory=dict)
    active: bool = True
