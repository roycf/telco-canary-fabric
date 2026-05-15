# Architecture

## Positioning in a cloud-native 5G platform

Telco Canary Fabric implements a **detection layer** that sits beside a Mavenir-style, Kubernetes-based 5G core. It does not run inside AMF, SMF, UPF, or other latency-critical forwarding paths. Instead it surrounds the platform with realistic decoys at the cloud, orchestration, DevOps, and management boundaries.

## Layer model

| Layer | Real assets | Canary placement | Risk if mis-deployed |
|-------|-------------|------------------|----------------------|
| Cloud / IAM | VPCs, IAM, secrets stores, registries | Fake keys, roles, buckets, DB strings | Low — outside NF pods |
| Kubernetes | Pods, secrets, SAs, services | Fake secrets, SAs, service names | Low if not mounted by real NFs |
| 5G core (passive) | AMF, SMF, UPF, NRF, UDM… | Fake admin APIs, doc refs, isolated decoy NRF | **High** if inline on signalling |
| UPF / edge (adjacent) | N6, diagnostics, routing | Fake N6/diag endpoints **around** UPF | **High** if inline on user plane |
| SOC | SIEM, SOAR, IR | Alerts with tenant context | N/A |

## Control plane components

```text
┌─────────────────────────────────────────────────────────────┐
│  Telco Canary Fabric (this repo)                            │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐ │
│  │ API / Registry│→│ Detector     │→│ Alert + SIEM export │ │
│  └──────────────┘  └──────────────┘  └────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
         ▲                    ▲
         │ register           │ touch events
         │                    │
┌────────┴────────┐   ┌───────┴────────┐
│ Config / tenant │   │ Tripwires:    │
│ templates       │   │ K8s decoys,   │
│                 │   │ honeypot Svc  │
└─────────────────┘   └────────────────┘
```

1. **Registry** — maps `canary_id` → definition with full `TenantContext`
2. **Detector** — any touch → `SecurityAlert` with ~99% confidence
3. **SIEM exporter** — webhook payload for Splunk, Sentinel, Elastic, SOAR

## 5G safety rules

1. **No inline UPF** — decoys are adjacent (fake N6, diag URLs, metadata), not in the forwarding path
2. **Passive core decoys** — NRF-like services run in dedicated namespaces (e.g. `canary-5g`), not registered in production NRF
3. **Legitimate NF allow-lists** — AMF/SMF/UPF should only call known peers; touching a canary violates that invariant
4. **Tenant tagging** — every alert names customer, region, slice, namespace

## Multi-tenant operation

For platforms serving many enterprise customers, each slice/namespace/region combination receives a **distinct canary set** from `config/tenant-templates/`. Alerts read like:

> Customer `ent-plant-012`, region `eu-west-2`, namespace `enterprise-plant-prod`, canary type `fake-cloud-key`, workload `debug-sidecar`, source IP `10.42.18.77`

This lets the SOC determine isolation vs. systemic compromise without re-investigating the entire fleet.

## Complementary controls

Canary Fabric does **not** replace IAM, segmentation, CNAPP, runtime security, WAF, EDR, or SIEM. It adds **assume-breach** tripwires for post-compromise discovery and lateral movement.
