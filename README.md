AI Commit

AI Commit is a language-agnostic CLI tool that automatically generates high-quality Git commit messages by analyzing your repository context and staged changes — powered by a free local AI model.

No API keys. No cloud. No vendor lock-in.

✨ Features

🧠 Uses project README + code changes for context

📝 Generates detailed commit messages (subject + body)

📂 Detects added, modified, and deleted files

🔒 Works with any language or framework

⚡ Runs locally using Ollama (100% free)

👀 Asks for confirmation before committing

🚀 How It Works
ai-commit


Behind the scenes:

Stages all changes (git add .)

Analyzes project README

Summarizes file additions, modifications, deletions

Generates a professional commit message using local AI

Commits after user confirmation

🛠 Requirements

Git

Python 3

Ollama (local AI runtime)

Install a model:

ollama pull llama3

📦 Installation

Clone the repo:

git clone https://github.com/<your-username>/ai-commit.git
cd ai-commit


Make it executable:

chmod +x ai-commit.py


(Optional) Install globally:

cp ai-commit.py ~/bin/ai-commit

🧪 Usage

From any Git repository:

ai-commit


Example output:

feat(auth,media): expand controller layer and enforce access control

- Added new controllers for extended event and media workflows
- Updated authentication and user handling logic
- Strengthened role-based access validation

🔒 Why Local AI?

No API keys

No rate limits

No cost

Full control over your code

📌 Future Improvements

Commit scopes auto-detection

Multiple commit suggestions

Flags (--dry-run, --no-add)

Git hook integration

📄 License

MIT License