# Architecture: k8s-agent-sandbox-demo

## Overview

This demo shows how to run AI agents in isolated Kubernetes Sandboxes using the
[kubernetes-sigs/agent-sandbox](https://github.com/kubernetes-sigs/agent-sandbox) project.

## Component Map

```
┌─────────────────────────────────────────────────────────────┐
│                     Your Mac (local)                        │
│                                                             │
│  ┌─────────────────┐        ┌──────────────────────────┐   │
│  │  Python Agent   │        │   kind Cluster           │   │
│  │  (coding_agent) │        │                          │   │
│  │                 │        │  ┌──────────────────┐    │   │
│  │  LangGraph      │        │  │  Agent Sandbox   │    │   │
│  │  + Claude API   │        │  │  Controller      │    │   │
│  │                 │        │  └──────────────────┘    │   │
│  │  k8s-agent-     │──────▶ │                          │   │
│  │  sandbox SDK    │  SDK   │  ┌──────────────────┐    │   │
│  │  (tunnel mode)  │  calls │  │  Sandbox CRD     │    │   │
│  └─────────────────┘        │  │  (Pod + stable   │    │   │
│                             │  │   hostname)      │    │   │
│                             │  └──────────────────┘    │   │
│                             │                          │   │
│                             │  ┌──────────────────┐    │   │
│                             │  │  SandboxWarmPool │    │   │
│                             │  │  (3 pre-warmed   │    │   │
│                             │  │   pods ready)    │    │   │
│                             │  └──────────────────┘    │   │
│                             └──────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Key Concepts

### Sandbox CRD
A `Sandbox` is a long-running, stateful, singleton container with:
- **Stable hostname** — unlike Pods, the name/identity persists across restarts
- **Persistent storage** — survives pod restarts
- **Lifecycle management** — can be paused, resumed, and scaled to zero

### SandboxTemplate
A reusable blueprint for creating Sandboxes. Decouples configuration from
instantiation — like a Deployment template but for singletons.

### SandboxWarmPool
Maintains a pool of pre-provisioned Sandbox pods to eliminate cold-start latency.
When an agent requests a new sandbox via `SandboxClaim`, it gets one instantly
from the pool instead of waiting ~1s for a new Pod to schedule.

### SandboxClaim
A user-facing request for a Sandbox from a template. The controller fulfills
the claim from the WarmPool if available.

## Demo Flow

```
scripts/setup-local.sh
  └─▶ kind create cluster
  └─▶ kubectl apply manifest.yaml  (installs controller + CRDs)
  └─▶ kubectl apply extensions.yaml
  └─▶ kubectl apply manifests/     (Sandbox, Template, WarmPool)

agent/main.py
  └─▶ SandboxClient (tunnel mode)
  └─▶ client.create_sandbox("python-agent-template")
  └─▶ sandbox.commands.run(cmd)    (executes inside isolated Pod)
  └─▶ sandbox terminates (context manager)

agent/coding_agent.py
  └─▶ LangGraph graph:
        [agent node] Claude generates Python code
              │
        [execute node] Code runs in Kubernetes Sandbox
              │
             END → print output
```

## Why This Matters

Traditional Kubernetes primitives (Deployment, StatefulSet) assume replicated,
stateless-ish services. AI agents are the opposite: **singleton, stateful,
bursty, long-lived**. Agent Sandbox provides the right abstraction layer so
platform teams can manage thousands of agent sessions without an operational
nightmare.
