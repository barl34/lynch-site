import sys
import re
import difflib
from pathlib import Path
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

SITE = Path("site")
MAX_TOKENS = 16000

if len(sys.argv) < 3:
    raise SystemExit('Usage: python edit.py biography.html "what to change"')

page, instruction = sys.argv[1], sys.argv[2]
css = "assets/css/style.css"

prompt = f"""You are editing a small hand-coded static website.
Make ONLY the change requested. Keep everything else identical, including
class names, header, nav, and footer. No frameworks or external requests.

REQUEST: {instruction}

Output every file you changed, in full, wrapped like this and nothing else:
<file path="{page}">
...
</file>
If the change also needs CSS, output {css} in full the same way.

CURRENT FILES:
<file path="{page}">
{(SITE / page).read_text(encoding="utf-8")}
</file>
<file path="{css}">
{(SITE / css).read_text(encoding="utf-8")}
</file>
"""

with client.messages.stream(
    model="claude-sonnet-5-5",
    max_tokens=MAX_TOKENS,
    thinking={"type": "between_tools"},
    messages=[{"role": "user", "content": prompt}],
) as stream:
    msg = stream.get_final_message()

cost = msg.usage.input_tokens * 2 / 1e6 + msg.usage.output_tokens * 10 / 1e6
print(f"Tokens in/out: {msg.usage.input_tokens} / {msg.usage.output_tokens} (~${cost:.3f})")
if msg.stop_reason == "max_tokens":
    raise SystemExit("Output was cut off, nothing written. Try a smaller change.")

text = "".join(b.text for b in msg.content if b.type == "text")
files = re.findall(r'<file path="([^"]+)">\n?(.*?)\n?</file>', text, re.DOTALL)

allowed = {page, css}
changes = []
for path, new in files:
    if path not in allowed:
        print("Ignored unexpected file:", path)
        continue
    new = new.strip() + "\n"
    old = (SITE / path).read_text(encoding="utf-8")
    diff = list(difflib.unified_diff(
        old.splitlines(), new.splitlines(), f"old/{path}", f"new/{path}", lineterm=""))
    if diff:
        print("\n".join(diff))
        changes.append((path, new))

if not changes:
    raise SystemExit("No changes proposed.")

if input("\nApply these changes? (y/n) ").strip().lower() == "y":
    for path, new in changes:
        (SITE / path).write_text(new, encoding="utf-8")
        print("Wrote", path)
else:
    print("Discarded.")