# Deployment guide

## Prerequisites

- Kubernetes 1.26+ with audit logging enabled (recommended)
- Network policies allowing SOC/control-plane access only to canary webhook
- Python 3.11+ for the control plane (or container image from `deploy/kubernetes/canary-controller/`)

## Rollout checklist

### 1. Control plane

```bash
pip install -e .
uvicorn canary_fabric.api.app:app --host 0.0.0.0 --port 8080
```

For production, deploy the controller Deployment in `deploy/kubernetes/canary-controller/` and set `CANARY_FABRIC_SIEM_WEBHOOK_URL`.

### 2. Namespaces

```bash
kubectl apply -f deploy/kubernetes/namespaces/canary-system.yaml
```

Creates `canary-system` (control plane) and `canary-5g` (passive 5G decoys).

### 3. Kubernetes decoys

```bash
kubectl apply -f deploy/kubernetes/decoys/
```

Review each Secret — values are **intentionally fake** and labeled `canary-fabric/decoy: "true"`.

### 4. Passive 5G decoys

```bash
kubectl apply -f deploy/kubernetes/5g-core-passive/
```

Verify decoy Services are **not** referenced in production Helm values for AMF/SMF/UPF.

### 5. Tenant templates

Copy `config/tenant-templates/*.yaml` per customer, adjust `tenant` and `canaries`, restart the API or POST to `/api/v1/canaries`.

### 6. SIEM

Configure webhook per [integration-siem.md](integration-siem.md). Test with `examples/sample-touch-event.json`.

## Helm (optional)

```bash
helm install canary-fabric deploy/helm/canary-fabric \
  --namespace canary-system \
  --create-namespace
```

## Terraform examples

`deploy/terraform/examples/` shows fake IAM role and S3 bucket **naming patterns** for cloud-layer decoys. Do not point real NFs at these resources.

## Validation

- `GET /health` → `ok`
- `GET /api/v1/canaries` → seeded templates visible
- `POST /api/v1/events` with sample JSON → `201` + alert
- Touch decoy Secret from a test pod → audit + event (integrate with your hook)
