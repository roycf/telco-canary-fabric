# Contributing

Thank you for contributing to Telco Canary Fabric.

## Development setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
pytest -q
ruff check canary_fabric tests
```

## Safety guidelines

- Never place decoys in live AMF/SMF/UPF signalling paths
- All Kubernetes decoys must include label `canary-fabric/decoy: "true"`
- Tenant templates must include full `TenantContext`
- Do not commit real credentials or production endpoints

## Pull requests

1. Fork and branch from `main`
2. Add tests for new behaviour
3. Ensure CI passes (pytest + ruff + manifest validation)
4. Describe tenant/safety impact in the PR body
