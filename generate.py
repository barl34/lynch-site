import re
from pathlib import Path
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

OUT = Path("site")
MAX_TOKENS = 50000  
prompt = Path("prompt.txt").read_text(encoding="utf-8")

# Show Claude files from earlier runs so new pages match them
shared = ["assets/css/style.css", "assets/js/main.js", "index.html"]
existing = ""
for name in shared:
    p = OUT / name
    if p.exists():
        existing += f'<file path="{name}">\n{p.read_text(encoding="utf-8")}\n</file>\n'
if existing:
    prompt += (
        "\n\nALREADY APPROVED FILES from an earlier run. Do not output them "
        "again unless they are listed under FILES TO GENERATE. Reuse their "
        "class names, header, and footer exactly:\n" + existing
    )

# Confirm before spending anything
worst = MAX_TOKENS * 10 / 1e6
print(f"Prompt is about {len(prompt) // 4} tokens. Worst-case cost: ${worst:.2f}")
if input("Run it? (y/n) ").strip().lower() != "y":
    raise SystemExit("Cancelled, nothing spent.")

with client.messages.stream(
    model="claude-sonnet-5-5",
    max_tokens=MAX_TOKENS,
    thinking={"type": "between_tools"},
    messages=[{"role": "user", "content": prompt}],
) as stream:
    msg = stream.get_final_message()

# Print the cost and save the raw reply FIRST, so a later bug can't waste a paid run
cost = msg.usage.input_tokens * 2 / 1e6 + msg.usage.output_tokens * 10 / 1e6

print(f"Tokens in/out: {msg.usage.input_tokens} / {msg.usage.output_tokens}  (~${cost:.3f})")
print("Stop reason:", msg.stop_reason)
if msg.stop_reason == "max_tokens":
    print("WARNING: output was cut off, so the last file may be incomplete.")

text = "".join(block.text for block in msg.content if block.type == "text")
Path("raw_response.txt").write_text(text, encoding="utf-8")

files = re.findall(r'<file path="([^"]+)">\n?(.*?)\n?</file>', text, re.DOTALL)

if not files:
    print("No files found. Start of response:\n", text[:500])

for path, content in files:
    if path.startswith("/") or ".." in path:
        print("Skipped suspicious path:", path)
        continue
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1].rsplit("```", 1)[0]
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    print("Saved", target)