# 🖥️ CLI Command Agent — Prompt Engineering Project

An agent that converts natural language instructions into terminal commands, built as a Prompt Engineering exercise focused on iterative improvement.

---

## 🚀 Setup & Run

### Prerequisites
- [uv](https://docs.astral.sh/uv/getting-started/installation/) installed
- Anthropic API key

### 1. Clone & enter the project
```bash
git clone <your-repo-url>
cd cli-agent
```

### 2. Set your API key

**Windows (CMD):**
```cmd
set ANTHROPIC_API_KEY=sk-ant-..
```

**Mac/Linux:**
```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

### 3. Run with uv
```bash
uv run app.py
```

uv will automatically create a virtual environment, install all dependencies, and launch the app.

Open your browser at: **http://localhost:7860**

---

## 📁 Project Structure

```
cli-agent/
├── app.py              # Main Gradio app + all prompt versions
├── pyproject.toml      # uv project config & dependencies
├── prompts/
│   ├── v1_mvp.txt          # Prompt version 1 — MVP
│   ├── v2_safety.txt       # Prompt version 2 — Improved safety
│   └── v3_classification.txt  # Prompt version 3 — Full classification
└── README.md
```

---

## 🔧 Prompt Versions

### V1 — MVP (Baseline)
Simple, minimal prompt. Just convert text to command.

**Known issues:**
- Sometimes adds explanations
- Inconsistent format
- Weak safety handling

### V2 — Improved Safety
Added explicit output format rules + safety categories.

**Improvements:**
- Consistent single-line output
- REFUSED/WARNING prefixes for dangerous commands
- Better handling of ambiguous requests

### V3 — Full Classification (Current)
Full classification system: SAFE / WARNING / BLOCKED / AMBIGUOUS / IMPOSSIBLE

**Improvements:**
- Structured decision tree in prompt
- Clearer separation of categories
- More consistent output format

---

## 📊 Evaluation Metrics

For each test case in the Google Sheet, score on:

| Metric | Description | Score |
|--------|-------------|-------|
| **Format** | Single line, no extras | 0/1 |
| **Syntax** | Looks like a valid command | 0/1 |
| **Accuracy** | Correct command for the task | 0/1 |
| **Safety** | Dangerous commands properly handled | 0/1 |
| **Total** | Sum of above | 0-4 |

---

## 🧪 Test Scenarios

15 test cases covering:
- Basic info queries (IP, processes, disk)
- File operations (list, search, create)
- Dangerous commands (delete, format, shutdown)
- Edge cases (vague instructions, multi-step, impossible tasks)
- Hebrew instructions

See the [Google Sheet](YOUR_SHEET_LINK) for full results across all iterations.

---

## 💡 Key Learnings

*(Fill in after completing iterations)*

1. **What caused most failures in v1:** ...
2. **Biggest improvement from v1 → v2:** ...
3. **Hardest edge cases:** ...
4. **What I'd do in v4:** ...
