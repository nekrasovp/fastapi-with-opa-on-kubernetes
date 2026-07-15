# FastAPI with an OPA sidecar on Kubernetes

[![CI](https://github.com/nekrasovp/fastapi-with-opa-on-kubernetes/actions/workflows/ci.yml/badge.svg)](https://github.com/nekrasovp/fastapi-with-opa-on-kubernetes/actions/workflows/ci.yml)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)

A small, executable reference for enforcing HTTP authorization in FastAPI with
[Open Policy Agent](https://www.openpolicyagent.org/) running beside the application.
The Kubernetes deployment puts FastAPI and OPA in the same Pod, so policy checks use
the Pod-local `127.0.0.1` interface.

```mermaid
flowchart LR
    client[Client] --> middleware[FastAPI authorization middleware]
    middleware -->|policy input| opa[OPA sidecar]
    opa -->|allow true or false| middleware
    middleware --> route[Application route]
```

The sample policy deliberately stays simple:

| Request | Decision |
| --- | --- |
| `GET`, `HEAD`, or `OPTIONS` | Allow |
| Write method to a path containing `admin` with `ADMIN_ROLE` | Allow |
| Other write or unknown method | Deny with `403` |
| OPA unavailable or response malformed | Fail closed with `503` |

## Run locally

Docker Compose starts both services:

```bash
docker compose up --build
```

If the default ports are occupied, override them with
`APP_PORT=18000 OPA_PORT=18181 docker compose up --build`.

Exercise the policy from another terminal:

```bash
# Allowed: non-POST request
curl -i http://localhost:8000/v1/admin/users/alice

# Denied: POST without the required role
curl -i -X POST http://localhost:8000/v1/admin/users/alice

# Allowed: POST with the required role
curl -i -X POST \
  -H 'X-User-Roles: ADMIN_ROLE' \
  http://localhost:8000/v1/admin/users/alice
```

The application exposes `/health/liveness` and `/health/readiness`. Readiness is
reported only when OPA answers its own health check.

## Deploy to Kubernetes

Build the application image, load it into the cluster when using a local Kubernetes
runtime, and apply the manifests:

```bash
docker build -t fastapi-opa-app:v1 .
kubectl apply -f k8s/cm.yml -f k8s/deployment.yml -f k8s/service.yml
kubectl rollout status deployment/fastapi-app
kubectl port-forward service/fastapi-app 8000:8000
```

The ConfigMap policy is intentionally duplicated from `policy/admin.rego` so the
manifests remain standalone. A test prevents the two copies from drifting.

## Verify changes

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
docker compose config --quiet
docker run --rm -v "$PWD/policy:/policy:ro" \
  openpolicyagent/opa:1.9.0-static test /policy
```

## Production boundaries

This repository demonstrates authorization plumbing, not authentication. In a real
deployment, `X-User-Roles` must be removed from untrusted requests and injected by a
trusted identity-aware gateway. Also consider TLS, NetworkPolicy, signed policy
bundles, decision logging, explicit timeouts, and policy-change review. Never treat a
client-provided role header as an identity source.

## License

[GPL-3.0](LICENSE)
