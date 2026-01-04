#!/usr/bin/env python3

import subprocess
import sys
import os
import requests

# -----------------------------
# Run git add .
# -----------------------------
def stage_all_changes():
    try:
        subprocess.run(["git", "add", "."], check=True)
    except subprocess.CalledProcessError:
        print("❌ Failed to stage files")
        sys.exit(1)

# -----------------------------
# Read README
# -----------------------------
def read_readme():
    if os.path.exists("README.md"):
        with open("README.md", "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    return ""

# -----------------------------
# Get staged diff
# -----------------------------
def get_staged_diff():
    try:
        return subprocess.check_output(
            ["git", "diff", "--cached"],
            text=True
        )
    except subprocess.CalledProcessError:
        print("❌ Not a git repository")
        sys.exit(1)

# -----------------------------
# Detect added / modified / deleted files
# -----------------------------
def get_file_changes():
    output = subprocess.check_output(
        ["git", "diff", "--cached", "--name-status"],
        text=True
    )

    added, modified, deleted = [], [], []

    for line in output.splitlines():
        status, file = line.split("\t", 1)
        if status == "A":
            added.append(file)
        elif status == "M":
            modified.append(file)
        elif status == "D":
            deleted.append(file)

    return added, modified, deleted

# -----------------------------
# Build change summary
# -----------------------------
def build_change_summary(added, modified, deleted):
    parts = []

    if added:
        parts.append(f"New files added ({len(added)}):")
        parts.extend(f"- {f}" for f in added[:10])

    if modified:
        parts.append(f"\nFiles modified ({len(modified)}):")
        parts.extend(f"- {f}" for f in modified[:10])

    if deleted:
        parts.append(f"\nFiles deleted ({len(deleted)}):")
        parts.extend(f"- {f}" for f in deleted[:10])

    return "\n".join(parts)

# -----------------------------
# Build AI prompt
# -----------------------------
def build_ai_input(readme, change_summary):
    return f"""
You are a git commit message generator.

OUTPUT RULES:
- Output a FULL git commit message
- First line: short summary (max 72 chars)
- Second line: blank
- Then 3–6 bullet points
- Explicitly mention:
  - added files
  - modified files
  - deleted files (if any)
- Do NOT mention file names
- NO explanations, NO markdown, NO quotes

FORMAT EXAMPLE:
feat(auth,media): expand controller layer and access control

- Added new components to support extended media workflows
- Updated authentication and event handling logic
- Strengthened role-based access enforcement

PROJECT CONTEXT (README):
{readme[:1200]}

CHANGE DETAILS:
{change_summary}

TASK:
Summarize ALL changes into ONE detailed commit message.
Output ONLY the commit message.
"""

# -----------------------------
# Generate commit message via Ollama
# -----------------------------
def generate_commit_message(ai_input):
    url = "http://localhost:11434/api/generate"

    payload = {
        "model": "llama3",
        "prompt": ai_input,
        "stream": False,
        "options": {
            "temperature": 0.6
        }
    }

    try:
        response = requests.post(url, json=payload)
    except requests.exceptions.ConnectionError:
        print("❌ Ollama is not running")
        sys.exit(1)

    if response.status_code != 200:
        print("❌ AI request failed")
        sys.exit(1)

    return response.json()["response"].strip()

# -----------------------------
# Commit (supports multi-line message)
# -----------------------------
def commit_changes(message):
    lines = message.split("\n")
    subject = lines[0]
    body = "\n".join(lines[2:]) if len(lines) > 2 else ""

    cmd = ["git", "commit", "-m", subject]
    if body:
        cmd += ["-m", body]

    subprocess.run(cmd, check=True)

# -----------------------------
# MAIN
# -----------------------------
def main():
    stage_all_changes()

    diff = get_staged_diff()
    if not diff.strip():
        print("❌ No changes to commit")
        sys.exit(0)

    added, modified, deleted = get_file_changes()
    readme = read_readme()
    change_summary = build_change_summary(added, modified, deleted)

    small_change = is_small_change(diff, added, modified, deleted)

    if small_change:
        ai_input = build_small_change_prompt(readme, diff)
    else:
        ai_input = build_ai_input(readme, change_summary)


    while True:
        commit_message = generate_commit_message(ai_input)

        print("\n📝 Suggested commit message:\n")
        print(commit_message)
        print()

        choice = input("Commit with this message? (y/n): ").strip().lower()

        if choice == "y":
            commit_changes(commit_message)
            print("✅ Commit successful!")
            break
        elif choice == "n":
            print("🔁 Regenerating commit message...")
        else:
            print("Please enter 'y' or 'n'")

def build_small_change_prompt(readme, diff):
    return f"""
You write git commit messages.

RULES:
- Output ONLY ONE short commit message
- ONE line only
- Be precise, not generic
- Mention the specific fix or change
- No explanations

FORMAT:
<type>: <specific change>

PROJECT CONTEXT:
{readme[:800]}

CHANGES:
{diff[:1500]}

OUTPUT ONLY THE COMMIT MESSAGE:
"""

def is_small_change(diff, added, modified, deleted):
    total_files = len(added) + len(modified) + len(deleted)

    added_lines = 0
    removed_lines = 0

    for line in diff.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            added_lines += 1
        elif line.startswith("-") and not line.startswith("---"):
            removed_lines += 1

    total_lines = added_lines + removed_lines

    # You can tweak these numbers later
    return total_files <= 2 and total_lines <= 20


if __name__ == "__main__":
    main()
