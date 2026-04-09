# k8s-agent-sandbox-demo

A hands-on demo of the [Kubernetes Agent Sandbox](https://github.com/kubernetes-sigs/agent-sandbox) project — a new SIG Apps primitive for running AI agents in isolated, stateful, singleton containers on Kubernetes.

Runs entirely on your local Mac using [kind](https://kind.sigs.k8s.io/) (Kubernetes in Docker). No cloud account needed.

![Demo](agent/demo.gif)

**Companion blog posts:**
- [Medium: Running AI Agents on Kubernetes — A Deep Dive](#) *(coming soon)*
- [LinkedIn post](#) *(coming soon)*

---

## What This Demo Shows

| Demo | File | What it demonstrates |
|---|---|---|
| Basic Sandbox | `manifests/01-sandbox-basic.yaml` | Minimal `Sandbox` CRD — stable identity, lifecycle |
| SandboxTemplate | `manifests/02-sandbox-template.yaml` | Reusable template for multiple sandboxes |
| WarmPool | `manifests/03-sandbox-warm-pool.yaml` | Pre-warmed pods — zero cold-start latency |
| SandboxClaim | `manifests/04-sandbox-claim.yaml` | Claim a sandbox from the warm pool instantly |
| Network Isolation | `manifests/05-network-policy.yaml` | Lock down sandbox egress/ingress |
| Python SDK | `agent/main.py` | Run commands inside a sandbox via the Python SDK |
| LangGraph Agent | `agent/coding_agent.py` | Claude + LangGraph agent that executes code in a sandbox |

---

## Prerequisites

```bash
brew install kind kubectl hatch
# Docker Desktop: https://www.docker.com/products/docker-desktop/
# Python 3.11+
```

---

## Quick Start

### 1. Bootstrap the cluster

```bash
# Check https://github.com/kubernetes-sigs/agent-sandbox/releases for latest VERSION
# Then edit VERSION in scripts/setup-local.sh

./scripts/setup-local.sh
```

This will:
- Create a `kind` cluster named `agent-sandbox-demo`
- Install the Agent Sandbox controller and CRDs
- Apply all demo manifests

### 2. Verify

```bash
kubectl get crds | grep agents.x-k8s.io
kubectl get sandbox
kubectl get sandboxwarmpool
```

### 3. Run the Python SDK demo

```bash
cd agent/
hatch env create
cp .env.example .env
# Edit .env: add your ANTHROPIC_API_KEY

hatch run demo
```

### 4. Run the LangGraph coding agent

```bash
# (from the agent/ dir)
hatch run agent
```

### 5. Run the full demo sequence

```bash
./scripts/demo-run.sh
```

### 6. Teardown

```bash
./scripts/teardown.sh
```

---

## Architecture

See [docs/architecture.md](docs/architecture.md) for a detailed component diagram and flow walkthrough.

```
Python Agent (LangGraph + Claude)
        │
        │ k8s-agent-sandbox SDK (local tunnel mode)
        ▼
  kind Cluster
   ├── Agent Sandbox Controller
   ├── Sandbox CRD  ←── stable hostname + persistent storage
   ├── SandboxWarmPool  ←── 3 pre-warmed pods, zero cold start
   └── SandboxClaim  ←── instant sandbox provisioning
```

---

## Key Concepts

**Why not just use a Pod?**
AI agents are singleton, stateful, and bursty — the opposite of what Deployments/StatefulSets are designed for. `Sandbox` gives you:
- Stable identity (hostname persists across restarts)
- Lifecycle management (pause/resume/scale-to-zero)
- Warm pool for instant provisioning

**Local tunnel mode** — the SDK uses `kubectl port-forward` automatically. No ingress controller or load balancer needed for local dev.

---

## Resources

- [Kubernetes Blog Post](https://kubernetes.io/blog/2026/03/20/running-agents-on-kubernetes-with-agent-sandbox/)
- [Agent Sandbox Docs](https://agent-sandbox.sigs.k8s.io/docs/)
- [GitHub: kubernetes-sigs/agent-sandbox](https://github.com/kubernetes-sigs/agent-sandbox)
- [Python SDK](https://agent-sandbox.sigs.k8s.io/docs/python-client/)
- [Slack: #agent-sandbox](https://kubernetes.slack.com/messages/agent-sandbox)

---

## License

MIT
