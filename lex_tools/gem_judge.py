"""Ask Gemini (with Google Search grounding) to judge a prompt file. python -m lex_tools.gem_judge jobs/x.md out.md"""
import sys
from . import ai
txt = ai.ask_with_search(open(sys.argv[1]).read(), temperature=0.2) or "FAILED"
open(sys.argv[2], "w").write(txt); print(txt)
