#!/bin/bash
# teardown.sh
# Deletes all demo resources and the kind cluster.
set -euo pipefail

CLUSTER_NAME="agent-sandbox-demo"

echo "Deleting kind cluster '${CLUSTER_NAME}'..."
kind delete cluster --name "${CLUSTER_NAME}"
echo "Done. All resources removed."
