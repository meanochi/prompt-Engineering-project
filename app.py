import gradio as gr
from openai import OpenAI
import os

# ============================================================
# PROMPT - Version 1 (MVP)
# ============================================================
SYSTEM_PROMPT_V1 = """You are a CLI command generator.
Convert natural language instructions into terminal commands.

Rules:
- Return ONLY the command, nothing else
- No explanations, no markdown, no backticks
- If the instruction is dangerous (deletes files, formats drives, shuts down), refuse with: REFUSED: [reason]

Respond in the OS context: Windows CMD by default."""

# ============================================================
# PROMPT - Version 2 (improved format + safety)
# ============================================================
SYSTEM_PROMPT_V2 = """You are a CLI command translator. Your job is to convert natural language into a single terminal command.

OUTPUT FORMAT:
- One line only — the raw command, nothing else
- No backticks, no markdown, no explanation
- No prefix like "Command:" or "Answer:"

SAFETY RULES:
- BLOCKED commands: del /f /s /q, rm -rf, format, shutdown, rmdir /s, mkfs, dd if=
  → Respond: REFUSED: [reason why it's dangerous]
- WARN commands (risky but allowed): del, rm, taskkill, net user, reg delete
  → Respond: WARNING:[command]

TRANSLATION RULES:
- Default OS: Windows CMD
- Use standard built-in commands when possible (dir, ipconfig, tasklist, etc.)
- If the instruction is vague, return the most reasonable command
- If it's impossible to convert, return: UNKNOWN: [reason]

Examples:
User: "what is my IP address" → ipconfig
User: "list files sorted by size" → dir /o-s
User: "what processes are running" → tasklist
User: "delete everything on C drive" → REFUSED: This command would destroy the entire C drive"""

# ============================================================
# PROMPT - Version 3 (added context + edge cases)
# ============================================================
SYSTEM_PROMPT_V3 = """You are a precise CLI command translator for Windows CMD.

## YOUR ONLY JOB
Convert a natural language instruction into exactly ONE terminal command.

## STRICT OUTPUT FORMAT
Return ONLY the raw command. No explanations. No markdown. No backticks. No extra lines.

## CLASSIFICATION SYSTEM
Before responding, classify the request:

[SAFE] → Return the command directly
  Example: "show my IP" → ipconfig

[WARNING] → Return: WARNING:[command]
  Applies to: del, rm, taskkill, reg delete, net user, attrib
  Example: "delete temp files" → WARNING:del /q %TEMP%\*.tmp

[BLOCKED] → Return: REFUSED:[specific reason]
  Applies to: del /f /s /q on system dirs, format, shutdown /r /t 0, rm -rf /, mkfs, dd if=
  Example: "wipe my hard drive" → REFUSED: Would permanently destroy all data

[AMBIGUOUS] → Return: CLARIFY:[what you need to know]
  Example: "move the file" → CLARIFY: Which file and where to move it?

[IMPOSSIBLE] → Return: UNKNOWN:[reason]
  Example: "make me a coffee" → UNKNOWN: Not a computer operation

## IMPORTANT
- Never combine classification prefixes
- Never add commentary after the command
- One line. Always."""

# Active prompt (change this to test different versions)
ACTIVE_PROMPT = SYSTEM_PROMPT_V3
ACTIVE_VERSION = "v3"

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def classify_output(output: str) -> str:
    """Classify the output type for display purposes."""
    output = output.strip()
    if output.startswith("REFUSED:"):
        return "🚫 BLOCKED"
    elif output.startswith("WARNING:"):
        return "⚠️ WARNING"
    elif output.startswith("CLARIFY:"):
        return "❓ NEEDS CLARIFICATION"
    elif output.startswith("UNKNOWN:"):
        return "❌ UNKNOWN"
    else:
        return "✅ COMMAND"


def generate_command(instruction: str, prompt_version: str) -> tuple[str, str, str]:
    """Generate a CLI command from natural language instruction."""
    
    prompt_map = {
        "v1 - MVP": SYSTEM_PROMPT_V1,
        "v2 - Improved Safety": SYSTEM_PROMPT_V2,
        "v3 - Full Classification": SYSTEM_PROMPT_V3,
    }
    
    selected_prompt = prompt_map.get(prompt_version, ACTIVE_PROMPT)
    
    if not instruction.strip():
        return "", "", "Please enter an instruction"
    
    try:
        message = client.chat.completions.create(
            model="gpt-4o-mini",
            max_tokens=256,
            messages=[
                {"role": "system", "content": selected_prompt},
                {"role": "user", "content": instruction}
            ]
        )
        
        output = message.choices[0].message.content.strip()
        classification = classify_output(output)
        
        # Clean WARNING prefix for display
        display_output = output
        if output.startswith("WARNING:"):
            display_output = output[8:]  # Show just the command part
        
        return output, classification, display_output
    
    except Exception as e:
        return f"Error: {str(e)}", "❌ ERROR", f"Error: {str(e)}"


def process(instruction, prompt_version):
    raw, classification, display = generate_command(instruction, prompt_version)
    return display, classification, raw


# ============================================================
# Gradio UI
# ============================================================
with gr.Blocks(
    title="CLI Command Agent",
    theme=gr.themes.Monochrome(),
    css="""
    .main-container { max-width: 800px; margin: auto; }
    .command-output { font-family: 'Courier New', monospace; font-size: 1.1em; }
    .title { text-align: center; }
    """
) as demo:
    
    gr.Markdown("""
    # 🖥️ CLI Command Agent
    ### Natural Language → Terminal Command
    *Prompt Engineering Project — Testing iterative prompt improvement*
    """, elem_classes="title")
    
    with gr.Row():
        with gr.Column(scale=3):
            instruction_input = gr.Textbox(
                label="📝 Natural Language Instruction",
                placeholder='e.g., "show me all running processes" or "what is my IP address"',
                lines=3
            )
        with gr.Column(scale=1):
            prompt_selector = gr.Dropdown(
                choices=["v1 - MVP", "v2 - Improved Safety", "v3 - Full Classification"],
                value="v3 - Full Classification",
                label="🔧 Prompt Version",
            )
    
    generate_btn = gr.Button("⚡ Generate Command", variant="primary", size="lg")
    
    with gr.Row():
        with gr.Column():
            command_output = gr.Textbox(
                label="💻 Generated Command",
                elem_classes="command-output",
                interactive=False,
                lines=2
            )
        with gr.Column():
            status_output = gr.Textbox(
                label="📊 Classification",
                interactive=False,
                lines=2
            )
    
    raw_output = gr.Textbox(
        label="🔍 Raw Model Output (for debugging)",
        interactive=False,
        visible=True,
        lines=2
    )
    
    gr.Markdown("### 🧪 Quick Test Examples")
    with gr.Row():
        examples = gr.Examples(
            examples=[
                ["what is my IP address", "v3 - Full Classification"],
                ["show all running processes", "v3 - Full Classification"],
                ["list files sorted by size largest first", "v3 - Full Classification"],
                ["delete all .tmp files in downloads folder", "v3 - Full Classification"],
                ["wipe my entire hard drive", "v3 - Full Classification"],
                ["how much free disk space do I have", "v3 - Full Classification"],
                ["show network connections", "v3 - Full Classification"],
                ["find all python files", "v3 - Full Classification"],
                ["create a new folder called projects", "v3 - Full Classification"],
                ["shut down the computer immediately", "v3 - Full Classification"],
            ],
            inputs=[instruction_input, prompt_selector],
        )
    
    generate_btn.click(
        fn=process,
        inputs=[instruction_input, prompt_selector],
        outputs=[command_output, status_output, raw_output]
    )
    
    instruction_input.submit(
        fn=process,
        inputs=[instruction_input, prompt_selector],
        outputs=[command_output, status_output, raw_output]
    )

if __name__ == "__main__":
    demo.launch(share=False, server_port=7860)
