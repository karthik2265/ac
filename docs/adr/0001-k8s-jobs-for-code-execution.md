# ADR 0001: Use Kubernetes Jobs for Code Execution

**Status:** Accepted

## Context

Each submission requires running untrusted q/kdb+ code in an isolated environment with a hard timeout. The platform targets Kubernetes (kind locally, k8s in production).

The obvious first choice was the Python Docker SDK — spawn a container per submission, capture stdout, kill it after the timeout. This works well locally but breaks in k8s: application pods do not have access to a Docker daemon, so Docker-in-Docker (DinD) would be required, which introduces a privileged container and significant operational complexity.

## Decision

Use the Kubernetes Jobs API (Python `kubernetes` client) for all code execution, in every environment. Locally, the BE runs against a kind cluster. In production, it runs against the real cluster. The execution backend is not abstracted — there is one code path.

Each submission creates a k8s Job with:
- A custom image (`FROM kxsys/kdb` + `runner.q`)
- `USER_CODE` and `TEST_CASES_JSON` passed as environment variables
- An `activeDeadlineSeconds` matching the configured timeout
- Automatic cleanup after completion

## Alternatives Considered

- **Docker SDK (local) + k8s Jobs (prod):** Two divergent code paths, highest risk of environment-specific bugs.
- **Docker-in-Docker:** Requires a privileged sidecar, security risk, operational burden.
- **Persistent q process pool:** Fastest execution, but isolation between submissions is hard to guarantee.

## Consequences

- Local development requires kind to be running (`kind create cluster`).
- The FastAPI BE needs a kubeconfig or in-cluster service account.
- Adding resource limits (CPU, memory) per Job is straightforward and inherits k8s primitives.
- Switching to a different language runtime later means adding a new container image, not changing the execution engine.
