"""
Demo: A LangGraph coding agent that uses a Kubernetes Sandbox as a
secure, isolated code execution environment.

Flow:
  1. User gives a task in plain English
  2. Claude (claude-sonnet-4-6) writes Python code to solve it
  3. The code is sent to a Kubernetes Sandbox for execution
  4. Output is returned and printed

Prerequisites:
  - kind cluster running with agent-sandbox controller installed
  - SandboxTemplate 'python-agent-template' applied (manifests/02-sandbox-template.yaml)
  - ANTHROPIC_API_KEY set in .env

Run:
  hatch run agent
"""

import os
from dotenv import load_dotenv
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from k8s_agent_sandbox import SandboxClient

load_dotenv()

llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0)


class AgentState(TypedDict):
    messages: list
    task: str
    generated_code: str
    execution_output: str


def agent_node(state: AgentState) -> AgentState:
    """Ask Claude to write Python code that solves the given task."""
    print(f"\n[agent] Generating code for task: {state['task']}")

    prompt = (
        "You are a coding agent. Write clean Python 3 code to solve the task below.\n"
        "Respond with ONLY the executable Python code — no markdown fences, no explanations.\n\n"
        f"Task: {state['task']}"
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    code = response.content.strip()

    print(f"[agent] Generated code:\n{'-'*40}\n{code}\n{'-'*40}")

    return {
        **state,
        "generated_code": code,
        "messages": state["messages"] + [
            HumanMessage(content=state["task"]),
            AIMessage(content=code),
        ],
    }


def execute_node(state: AgentState) -> AgentState:
    """Execute the generated code inside an isolated Kubernetes Sandbox."""
    print("[sandbox] Creating isolated execution environment...")

    with SandboxClient(
        template_name="python-agent-template",
        namespace="default",
    ) as sandbox:
        print("[sandbox] Running code...")

        write_cmd = f"cat > /tmp/solution.py << 'PYEOF'\n{state['generated_code']}\nPYEOF"
        sandbox.run(write_cmd)
        result = sandbox.run("python3 /tmp/solution.py")

        output = result.stdout.strip()
        print(f"[sandbox] Output:\n{output}")

    return {
        **state,
        "execution_output": output,
        "messages": state["messages"] + [
            ToolMessage(
                content=f"Execution result:\n{output}",
                tool_call_id="sandbox_exec",
            )
        ],
    }


workflow = StateGraph(AgentState)
workflow.add_node("agent", agent_node)
workflow.add_node("execute", execute_node)
workflow.set_entry_point("agent")
workflow.add_edge("agent", "execute")
workflow.add_edge("execute", END)

graph = workflow.compile()


def run_coding_agent(task: str):
    print(f"\n{'='*60}")
    print("Kubernetes Agent Sandbox — Coding Agent Demo")
    print(f"{'='*60}")
    print(f"Task: {task}")

    result = graph.invoke({
        "messages": [],
        "task": task,
        "generated_code": "",
        "execution_output": "",
    })

    print(f"\n{'='*60}")
    print("Final result from sandbox execution:")
    print(result["execution_output"])
    print(f"{'='*60}\n")


if __name__ == "__main__":
    run_coding_agent(
        "Calculate the first 20 Fibonacci numbers and print each one "
        "with its index, formatted as: 'F(n) = value'"
    )
