# Telco Canary Fabric

**Tenant-aware canary deception for cloud-native 5G platforms**

Telco Canary Fabric is a reference implementation of assume-breach detection for Mavenir-style, cloud-native 5G cores. It deploys realistic decoy credentials, APIs, Kubernetes objects, and cloud references **beside** the production packet path—not inside AMF, SMF, UPF, or subscriber signalling—so that any interaction with a canary becomes a high-confidence compromise signal.

## Architecture at a glance

```text
Enterprise customers / private 5G users
        |
        v
5G service layer (slices, IoT, FWA, campus)
        |
        v
5G core NFs (AMF, SMF, UPF, AUSF, UDM, NRF, PCF, NSSF)
        |
        v
Telco cloud platform (K8s, mesh, CI/CD, secrets, IAM)
        |
        v
Cloud / infrastructure (VPC, storage, registries, observability)
        |
        v
Canary deception layer  <-- this project
        |
        v
Security operations (SIEM, SOC, SOAR, tenant-aware alerting)
```

## Design principles

| Principle | Implementation |
|-----------|----------------|
| **Off the critical path** | No inline UPF or control-plane hooks; passive decoys and tripwire services only |
| **Tenant-aware** | Every canary tagged with customer, region, slice, namespace, and domain |
| **High-confidence alerts** | Touching a resource that legitimate NFs must never use |
| **Layered coverage** | Cloud IAM, K8s secrets/SAs, 5G management decoys, edge-adjacent traps |
| **SOC-ready** | Structured alerts with workload identity, source IP, and response hints |

## Repository layout

```text
canary-fabric/     Python control plane (API, detector, SIEM export)
config/            Canary type definitions and tenant templates
deploy/            Kubernetes, Helm, and Terraform examples
docs/              Architecture, deployment, and integration guides
examples/          Sample alerts and webhook payloads
tests/             Unit and integration tests
```

## Quick start

### Prerequisites

- Python 3.11+
- Kubernetes 1.26+ (for decoy manifests)
- Optional: Helm 3.x, Terraform 1.5+

### Install and run the control plane

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS
pip install -e ".[dev]"
uvicorn canary_fabric.api.app:app --reload --port 8080
```

Open `http://localhost:8080/docs` for the OpenAPI UI.

### Deploy sample Kubernetes decoys

```bash
kubectl apply -f deploy/kubernetes/namespaces/canary-system.yaml
kubectl apply -f deploy/kubernetes/decoys/
kubectl apply -f deploy/kubernetes/5g-core-passive/
```

### Record a canary touch (detection event)

```bash
curl -X POST http://localhost:8080/api/v1/events \
  -H "Content-Type: application/json" \
  -d @examples/sample-touch-event.json
```

## Documentation

- [Architecture](docs/architecture.md) — layers, boundaries, and 5G safety rules
- [Deployment](docs/deployment.md) — production rollout checklist
- [Tenant-aware canaries](docs/tenant-aware-canaries.md) — tagging and alert context
- [SIEM integration](docs/integration-siem.md) — Splunk, Sentinel, Elastic, webhooks

## Canary types (summary)

| Layer | Example decoys |
|-------|----------------|
| Cloud / IAM | Fake access keys, IAM roles, S3 buckets, DB connection strings |
| Kubernetes | Fake secrets, service accounts, internal service names, registry tokens |
| 5G core (passive) | Fake NRF admin API, management doc references, non-prod namespace decoys |
| UPF / edge (adjacent) | Fake N6 endpoints, diagnostic URLs, routing docs—not inline on UPF |

## Business value

In a shared enterprise 5G cloud, breaches often start in the platform layer (credential hunting, lateral movement) before mobile protocols are attacked. Canary Fabric complements IAM, CNAPP, runtime security, and SIEM with **deterministic** tripwires mapped to tenant context so the SOC knows whether an incident is isolated to one customer namespace or systemic.

## License

MIT — see [LICENSE](LICENSE).

## References

- [Mavenir private networks / cloud-native 5G](https://www.mavenir.com/portfolio/mavedge/private-networks/)
- [Tracebit — assume-breach canary deception](https://tracebit.com/)
