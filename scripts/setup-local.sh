#!/bin/bash
# setup-local.sh
# Bootstraps a local kind cluster with the Agent Sandbox controller installed.
# Run once before starting the demo.
set -euo pipefail

# ---- Config ----
CLUSTER_NAME="agent-sandbox-demo"
# Update VERSION to the latest tag from:
# https://github.com/kubernetes-sigs/agent-sandbox/releases
VERSION="v0.2.1"

echo "=================================================="
echo " Kubernetes Agent Sandbox — Local Setup"
echo "=================================================="

# 1. Check prerequisites
for cmd in kind kubectl docker python3 hatch; do
  if ! command -v "$cmd" &>/dev/null; then
    echo "ERROR: '$cmd' not found. Install it first."
    echo "  kind:    brew install kind"
    echo "  kubectl: brew install kubectl"
    echo "  docker:  https://www.docker.com/products/docker-desktop/"
    echo "  hatch:   brew install hatch"
    exit 1
  fi
done
echo "[1/8] Prerequisites OK"

# 2. Create kind cluster (skip if already exists)
if kind get clusters 2>/dev/null | grep -q "^${CLUSTER_NAME}$"; then
  echo "[2/8] Cluster '${CLUSTER_NAME}' already exists — skipping create"
else
  kind create cluster --name "${CLUSTER_NAME}"
  echo "[2/8] Cluster '${CLUSTER_NAME}' created"
fi
kubectl config use-context "kind-${CLUSTER_NAME}"

# 3. Install core Agent Sandbox CRDs + controller
echo "[3/8] Installing Agent Sandbox controller (${VERSION})..."
kubectl apply -f "https://github.com/kubernetes-sigs/agent-sandbox/releases/download/${VERSION}/manifest.yaml"

# 4. Install extensions (SandboxTemplate, SandboxClaim, SandboxWarmPool)
echo "[4/8] Installing extensions..."
kubectl apply -f "https://github.com/kubernetes-sigs/agent-sandbox/releases/download/${VERSION}/extensions.yaml"

# 5. Wait for controller to be ready
echo "[5/8] Waiting for controller to be ready..."
kubectl wait --for=condition=Available deployment/agent-sandbox-controller \
  -n agent-sandbox-system --timeout=120s

# 6. Build sandbox-router image and load into kind
echo "[6/8] Building sandbox-router Docker image..."
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
docker build -t sandbox-router:local "${SCRIPT_DIR}/../sandbox-router/"
echo "[6/8] Loading sandbox-router image into kind cluster..."
kind load docker-image sandbox-router:local --name "${CLUSTER_NAME}"

# 7. Deploy sandbox-router
echo "[7/8] Deploying sandbox-router..."
kubectl apply -f "${SCRIPT_DIR}/../sandbox-router/sandbox_router.yaml"
kubectl wait --for=condition=Available deployment/sandbox-router-deployment \
  --timeout=60s

# 8. Apply demo manifests
echo "[8/8] Applying demo manifests..."
kubectl apply -f "${SCRIPT_DIR}/../manifests/"

echo ""
echo "=================================================="
echo " Setup complete!"
echo "=================================================="
echo ""
echo "Verify with:"
echo "  kubectl get crds | grep agents.x-k8s.io"
echo "  kubectl get sandbox"
echo "  kubectl get sandboxwarmpool"
echo "  kubectl get svc sandbox-router-svc"
echo ""
echo "Next steps:"
echo "  cd agent/"
echo "  hatch env create"
echo "  cp .env.example .env  # then add your ANTHROPIC_API_KEY"
echo "  hatch run demo"
