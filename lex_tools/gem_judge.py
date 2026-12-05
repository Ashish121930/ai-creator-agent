"""Ask Gemini (with Google Search grounding) to judge a prompt file. python -m lex_tools.gem_judge jobs/x.md out.md"""
import sys
from . import ai
txt, srcs = ai.ask_with_search(open(sys.argv[1]).read(), temperature=0.2)
if not txt:
    print("search-grounded call failed, using plain Gemini")
    txt = ai.ask(open(sys.argv[1]).read(), temperature=0.2)
txt = (txt or "FAILED") + "\n\nSOURCES:\n" + "\n".join(f"- {s.get('title')}: {s.get('url')}" for s in (srcs or []))
open(sys.argv[2], "w").write(txt); print(txt)
