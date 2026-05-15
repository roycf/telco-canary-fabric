# Tenant-aware canaries

## Why tenant context matters

In a shared telco cloud, a generic alert (“fake credential used”) forces the SOC to search the entire estate. Tenant-aware canaries embed **customer, region, slice, namespace, and service domain** in every definition and alert.

## TenantContext fields

| Field | Example | Purpose |
|-------|---------|---------|
| `customer_id` | `ent-plant-012` | Enterprise customer / private 5G tenant |
| `region` | `eu-west-2` | Geographic isolation |
| `network_slice_id` | `1-010203` | 5G slice (S-NSSAI or operator ref) |
| `kubernetes_namespace` | `enterprise-plant-prod` | K8s boundary |
| `service_domain` | `core-control` | core-control, core-user, edge-upf, platform-ops |

## Defining a tenant template

Create `config/tenant-templates/<customer>-<site>.yaml`:

```yaml
tenant:
  customer_id: ent-example-001
  region: eu-west-2
  kubernetes_namespace: ent-example-prod
  service_domain: core-control

canaries:
  - canary_id: canary-unique-id
    canary_type: fake-k8s-secret
    layer: kubernetes
    name: descriptive-name
    resource_uri: "kubernetes://ent-example-prod/secrets/decoy-name"
```

Restart the API or register via `POST /api/v1/canaries`.

## Alert example

When `canary-ent-012-fake-cloud-key-01` is touched:

- **Title:** Canary touched: fake-cloud-key — ent-plant-012 / eu-west-2 / enterprise-plant-prod
- **Response hints:** isolate_pod, disable_service_account, rotate_credentials, escalate_telco_ops

## Operational playbook

1. Confirm canary is not in any legitimate NF ConfigMap or Helm chart
2. Identify `source_workload` and `actor_type`
3. If `workload` — isolate namespace pod, disable SA, check node
4. If `human_admin` — session revoke, MFA review
5. If `ci_cd_runner` — pause pipeline token
6. Notify customer if tenant boundary indicates enterprise impact
