import re
from pathlib import Path
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

OUT = Path("site")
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

with client.messages.stream(
    model="claude-sonnet-5-5",
    max_tokens=32000,
    messages=[{"role": "user", "content": prompt}],
) as stream:
    msg = stream.get_final_message()

text = msg.content[0].text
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

print("Stop reason:", msg.stop_reason)  # "max_tokens" = cut off
print("Tokens in/out:", msg.usage.input_tokens, msg.usage.output_tokens)