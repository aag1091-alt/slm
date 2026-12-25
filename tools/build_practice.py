"""Build the local server and discovery pages from published fixtures only."""
from pathlib import Path
import json

def build_practice(page):
    catalog = Path("mcp/models.json").read_text("utf8")
    models = json.loads(catalog)
    def read(name):
        return json.loads(Path(f"challenge/{name}.json").read_text("utf8"))
    questions, quick, key = map(read, ("questions","quick","scoring"))
    assert len(questions)==108 and len(quick)==12 and questions.keys()==key.keys()
    assert all(questions[k]==v for k,v in quick.items())
    assert all(f"{k.split('-')[0]}-{seed}-{step}" in questions for k in quick
               for seed in (0,7,42) for step in ("diagnose","respond","verify"))
    source = Path("tools/server.py.in").read_text("utf8")
    source = source.replace("# USAGE_CODE", Path("tools/usage.py.in").read_text("utf8"))
    fixtures = json.dumps([questions,list(quick),key],indent=2)
    assert ("'" * 3) not in fixtures + catalog
    generated = source.replace("FIXTURES",fixtures).replace("CATALOG_JSON",catalog.strip())
    compile(generated,"netconfig.py","exec")
    Path("mcp/netconfig.py").write_text(generated,"utf8",newline="\n")
    Path('duel').mkdir(exist_ok=True)
    page('/duel/', 'Human vs AI | Weekly network troubleshooting competition',
         'Take four network incidents on the same shift as NetConfig 4B. Compare 12 decisions and challenge a friend for free.',
         Path('tools/duel.html').read_text('utf8'))
    page('/daily/', 'Daily network troubleshooting puzzle | NetConfig',
         'Diagnose, respond and verify a simulated network incident. Compare three decisions with NetConfig 4B and share a spoiler-free scorecard.',
         Path('tools/daily.html').read_text('utf8'))
    page('/mcp/', 'NetConfig MCP server and local Qwen3-4B GGUF',
         'Find local network models, connect an MCP agent and score simulated network troubleshooting decisions for free.',
         Path('tools/mcp.html').read_text('utf8').replace('GGUF_URL',models['models'][0]['download']))
