from pydantic import BaseModel, Field


class TenantContext(BaseModel):
    """Maps a canary touch to enterprise / slice / namespace context for SOC triage."""

    customer_id: str = Field(..., description="Enterprise customer or private-network tenant ID")
    customer_name: str | None = None
    region: str = Field(..., examples=["eu-west-2", "us-east-1"])
    network_slice_id: str | None = Field(
        None,
        description="5G slice identifier (S-NSSAI or operator slice ref)",
    )
    private_network_id: str | None = None
    kubernetes_cluster: str | None = None
    kubernetes_namespace: str | None = None
    service_domain: str | None = Field(
        None,
        description="Logical domain: core-control, core-user, edge-upf, platform-ops",
    )
