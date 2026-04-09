"""
Demo: Run commands inside a Kubernetes Sandbox using the k8s-agent-sandbox SDK.
Uses local port-forward mode automatically when no gateway_name is provided.

Prerequisites:
  - kind cluster running with agent-sandbox controller installed
  - SandboxTemplate 'python-agent-template' applied (manifests/02-sandbox-template.yaml)

Run:
  hatch run demo
"""

import os
from dotenv import load_dotenv
from k8s_agent_sandbox import SandboxClient

load_dotenv()


def run_demo():
    print("=== Kubernetes Agent Sandbox — Basic SDK Demo ===\n")

    # No gateway_name = local tunnel mode (kubectl port-forward managed automatically)
    with SandboxClient(
        template_name="python-agent-template",
        namespace="default",
    ) as sandbox:
        print(f"Sandbox ready\n{'-' * 50}")

        demos = [
            ("Python version check",       "python3 --version"),
            ("Stable hostname identity",   "hostname"),
            ("Install a package on the fly",
             "pip install requests -q && python3 -c \"import requests; print('requests:', requests.__version__)\""),
            ("Run arbitrary Python code",
             "python3 -c \"print('Sum of squares 1-100:', sum(i**2 for i in range(1, 101)))\""),
            ("File system write + read",
             "bash -c \"echo 'Hello from inside the sandbox!' > /tmp/test.txt && cat /tmp/test.txt\""),
        ]

        for label, cmd in demos:
            print(f"[{label}]")
            result = sandbox.run(cmd)
            print(f"  {result.stdout.strip()}\n")

        print("-" * 50)

    print("\nSandbox terminated cleanly. All resources released.")


if __name__ == "__main__":
    run_demo()
