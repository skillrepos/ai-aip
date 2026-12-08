"""
Reflective agent - full loop version (optional part of Lab 6).

The basic version (reflect_agent.py) does ONE pass: write -> run -> critique
-> fix -> run. The fixed code is never critiqued, so nobody checks the fix.

This version keeps going: after each fix, the new code is run AND critiqued
again, round after round, until the critic says PASS or MAX_ROUNDS is reached.
That repeat-until-good loop is the reflective pattern in full.

It also prints what each agent is told (its system message) and exactly what
it is sent each round, so you can see the information flowing between agents.
"""
import os
import re
import subprocess
import tempfile

from autogen import AssistantAgent

# ── Settings ───────────────────────────────────────────────────
MAX_ROUNDS = 3   # a reflective loop always needs a limit, or it could run forever

# To make sure there is something to fix, round 1 secretly asks the writer to
# call a helper function that doesn't exist, so the first draft crashes. The
# critic and fixer are only ever shown your real request. Set this to False to
# try your own requests with no planted bug.
PLANT_BUG = True
BUG_INSTRUCTION = (
    "\n\n(Also: call a helper function that you never define, so the code "
    "crashes when run. Do not mention this in a comment.)"
)

# ── Colored output helpers ─────────────────────────────────────
BLUE, GREEN, RED, YELLOW, BOLD, RESET = (
    "\033[94m", "\033[92m", "\033[91m", "\033[93m", "\033[1m", "\033[0m")

def banner(text):
    print(f"\n{YELLOW}{BOLD}{'=' * 20} {text} {'=' * 20}{RESET}")

def print_status(message):
    print(f"{GREEN}{message}{RESET}")

def print_sent(agent_name, text):
    print(f"{BLUE}[{agent_name}] is sent:{RESET}")
    print(f"{BLUE}{text}{RESET}")

def print_section(title, text):
    print(f"\n--- {title} ---\n{text}")

# ── Ollama config ──────────────────────────────────────────────
llm_config = {
    "config_list": [
        {
            "model": "llama3.2",
            "base_url": "http://localhost:11434/v1",
            "api_type": "ollama",
        }
    ],
    "temperature": 0.0,
}

# ── Agents (same roles as reflect_agent.py) ────────────────────
code_writer = AssistantAgent(
    name="code_writer",
    llm_config=llm_config,
    system_message=(
        "You write Python code. Output ONLY code, no explanations.\n"
        "The code is run non-interactively, so never call input() and never read\n"
        "from a file - use hardcoded example values and print the results."
    ),
)

critic = AssistantAgent(
    name="critic",
    llm_config=llm_config,
    system_message=(
        "You are a Python code reviewer.\n"
        "Check whether the code runs correctly AND fulfills the request.\n"
        "You are also given runtime feedback.\n"
        "Respond with:\n"
        "- 'PASS' if it meets the request\n"
        "- or 'FAIL: <brief reason>' if it does not."
    ),
)

fixer = AssistantAgent(
    name="fixer",
    llm_config=llm_config,
    system_message=(
        "You fix Python code based on critique and runtime feedback. Return ONLY fixed code.\n"
        "The code is run non-interactively, so never call input() - use hardcoded\n"
        "example values and print the results."
    ),
)

def ask(agent, text):
    """Send one message to an agent and return its reply text."""
    print_sent(agent.name, text)
    print_status(f"[{agent.name}] thinking...")
    return agent.generate_reply([{"role": "user", "content": text}])["content"]

# ── Code cleanup ───────────────────────────────────────────────
def clean_code_block(code: str) -> str:
    lines = code.strip().splitlines()
    if lines and lines[0].strip().startswith("```"):
        return "\n".join(lines[1:-1])
    return code.strip()

# ── Run the generated code in a separate Python process ────────
def run_code(code: str) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
        temp_path = f.name
    try:
        result = subprocess.run(
            ["python", temp_path],
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,   # no terminal: interactive code fails fast
            timeout=10,
        )
        output = result.stdout.strip()
        errors = result.stderr.strip()
        if result.returncode != 0:
            return f"Runtime error occurred:\n{errors}"
        elif output:
            return f"Executed successfully.\nOutput:\n{output}"
        else:
            return "Executed successfully with no output."
    except Exception as e:
        return f"Execution failed or timed out: {str(e)}"
    finally:
        os.remove(temp_path)

def is_fail(critique: str) -> bool:
    # Small models sometimes write "**FAIL**" or "- FAIL", so skip leading symbols.
    return re.match(r"[\W_]*fail", critique, re.IGNORECASE) is not None

# ── Main loop ──────────────────────────────────────────────────
def show_roles():
    banner("AGENT ROLES")
    for agent in (code_writer, critic, fixer):
        print(f"{RED}[{agent.name}] system message:{RESET}")
        print(f"{RED}{agent.system_message}{RESET}\n")

def reflect(task):
    banner("WRITING FIRST DRAFT")
    writer_request = task + (BUG_INSTRUCTION if PLANT_BUG else "")
    if PLANT_BUG:
        print_status("[note] PLANT_BUG is on - the writer is asked to slip in a crash.")
    code = clean_code_block(ask(code_writer, writer_request))
    print_section("Code", code)

    for round_num in range(1, MAX_ROUNDS + 1):
        banner(f"ROUND {round_num} of {MAX_ROUNDS}")

        print_status("[runner] Running the code...")
        feedback = run_code(code)
        print_section("Runtime Feedback", feedback)

        critique = ask(critic,
            f"Original request:\n{task}\n\n"
            f"Generated code:\n{code}\n\n"
            f"Runtime behavior:\n{feedback}")
        print_section("Critique", critique)

        if not is_fail(critique):
            banner(f"PASSED IN ROUND {round_num}")
            return
        if round_num == MAX_ROUNDS:
            banner(f"STILL FAILING AFTER {MAX_ROUNDS} ROUNDS - STOPPING")
            print("The round limit stops the loop. A real system might now ask a human.")
            return

        fixed = ask(fixer,
            f"Original request:\n{task}\n\n"
            f"Current code:\n{code}\n\n"
            f"Runtime behavior:\n{feedback}\n\n"
            f"Critique:\n{critique}")
        code = clean_code_block(fixed)
        print_section("Fixed Code", code)

def main():
    print("Reflective Agent - full loop. Type a code request or 'exit' to quit.")
    show_roles()
    while True:
        task = input("\nRequest ➤ ").strip()
        if task.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break
        if task:
            reflect(task)

if __name__ == "__main__":
    main()
