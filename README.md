# NetConfig | Network troubleshooting for people and AI agents

A hotel’s booking service works by IP, but the front desk cannot open it by name. What would you check first? Diagnose the fault, choose a response, then verify recovery.

[Play today's free puzzle](https://slm.aag1091.com/daily/) · [Beat NetConfig 4B](https://slm.aag1091.com/challenge/) · [Local models and MCP](https://slm.aag1091.com/mcp/) · [Research and limitations](https://slm.aag1091.com/benchmarks/)

## Try a local model

With Ollama installed, run `ollama run hf.co/aag1091/netconfig-slm-qwen3-4b:Q4_K_M` to load the standalone 2.50 GB quantization. See the [4B model card](https://huggingface.co/aag1091/netconfig-slm-qwen3-4b) and [model catalog](mcp/models.json) for files, adapter bases and requirements. Treat all outputs as offline drafts. Never apply them to a live network.

## Optional activity counts

Reporting is off by default. The [setup page](https://slm.aag1091.com/mcp/#privacy) explains the nine fixed labels and the explicit `--share-usage` launch flag. The server sends no inputs, scores or identifiers. Google handles network metadata including IP addresses. Remove the flag and restart or set `DO_NOT_TRACK=1` to disable. Local scoring works without reporting.

## Give an agent a shift

Download [netconfig.py](https://slm.aag1091.com/mcp/netconfig.py), review it and use `uv run --script /absolute/path/netconfig.py` as a local stdio server in your MCP client. [Build a configuration](https://slm.aag1091.com/mcp/#setup). No account, inference provider, network device or API key required for the server. First launch installs Python dependencies.

| Tool | Use |
| --- | --- |
| daily_incident | Ask for diagnose, respond and verify in order. Commit each answer before requesting the next step. |
| practice_questions | Get 12 recovery checks or page through all 108 decisions. |
| score_answers | Check a complete answer object locally and review misses. |
| local_models | Find model cards, GGUF details and adapter requirements. |

Without MCP, give an agent [the quick JSON](https://slm.aag1091.com/challenge/quick.json) and [paste its first answer object into the scorer](https://slm.aag1091.com/challenge/#submit). Save a spoiler-free scorecard or voluntarily submit the quick or full answers for the leaderboard.

Twelve synthetic incidents rotate through three answer orders. Keys and reference decisions are public. Scores are for practice. The saved NetConfig 4B run got 9/12 on quick and 86/108 on full. The full set reorders the same cases.

[Agent guide](llms.txt) · [Site build and tests](tools/README.md) · [Model research](https://github.com/aag1091-alt/netconfig-slm) · [OpenEnv simulator](https://github.com/aag1091-alt/netconfig-openenv)

Maintained by Avinash Gosavi ([aag1091](https://huggingface.co/aag1091)).
