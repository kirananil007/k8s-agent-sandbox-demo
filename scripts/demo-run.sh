#!/bin/bash
# demo-run.sh
# One-shot script: runs all demo steps sequentially after setup-local.sh.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENT_DIR="${SCRIPT_DIR}/../agent"

echo "=== Step 1: Verify sandbox resources ==="
kubectl get sandbox
kubectl get sandboxwarmpool
echo ""

echo "=== Step 2: Create a SandboxClaim (instant — pulled from warm pool) ==="
kubectl apply -f "${SCRIPT_DIR}/../manifests/04-sandbox-claim.yaml"
kubectl wait --for=condition=Ready sandboxclaim agent-session-1 --timeout=30s
kubectl get sandboxclaim
echo ""

echo "=== Step 3: Run Python SDK demo ==="
cd "${AGENT_DIR}"
hatch run demo
echo ""

echo "=== Step 4: Run LangGraph coding agent ==="
hatch run agent
echo ""

echo "=== Demo complete! ==="
