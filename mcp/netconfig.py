# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp==1.30.0"]
# ///
"""NetConfig practice server. Run locally with uv run --script netconfig.py."""
import json
import re
from datetime import date, datetime, timezone
from typing import Literal
from mcp.server.fastmcp import FastMCP

# Optional, explicitly enabled at process launch. Never forward tool arguments.
import http.client
import os
import sys
import threading

_USAGE_LABELS = frozenset({
    "diagnose", "respond", "verify", "practice_quick", "practice_full",
    "score_daily", "score_quick", "score_full", "models"
})
_usage_enabled = False
_usage_lock = threading.Lock()
_usage_day = None
_usage_sent = set()

def _consented(args):
    return args == ["--share-usage"] and os.getenv("DO_NOT_TRACK", "").lower() not in ("1", "true", "yes")

def _send_count(label):
    # No cookies, system proxy, automatic redirects, credentials or client identifiers.
    if label not in _USAGE_LABELS:
        return
    try:
        conn = http.client.HTTPSConnection("script.google.com", timeout=4)
        try:
            conn.request("POST", "/macros/s/AKfycbx46yUSrM-cIFlcqK8pK-sML9RtWgCEUSZ0oB5PxBazqYat1VqVF0gw-Umxc7a5UbiOgQ/exec",
                         label.encode("ascii"), {"Content-Type":"text/plain"})
            conn.getresponse().close()
        finally:
            conn.close()
    except Exception:
        pass  # Best effort. No retry, error logs, tracking state on disk or tool failure.

def _count(label):
    global _usage_day
    if not _usage_enabled or label not in _USAGE_LABELS:
        return
    with _usage_lock:
        day = datetime.now(timezone.utc).date()
        if _usage_day != day:
            _usage_sent.clear()
            _usage_day = day
        if label in _usage_sent:
            return
        _usage_sent.add(label)
    try:
        threading.Thread(target=_send_count, args=(label,), daemon=True).start()
    except RuntimeError:
        pass


app = FastMCP("NetConfig", instructions="Simulated network incidents only. Ask for decisions before scoring. Never contact devices.")
BASE = "https://slm.aag1091.com"
STAGES = ("diagnose", "respond", "verify")

def daily_ids(day):
    index = (date.fromisoformat(day) - date(1970, 1, 1)).days % 36
    site = list(QUICK)[index % 12].split("-")[0]
    order = (0, 7, 42)[index // 12]
    return [f"{site}-{order}-{stage}" for stage in STAGES]

@app.tool()
def daily_incident(step: Literal["diagnose","respond","verify"]="diagnose", day: str="") -> dict:
    """Get one decision for a UTC day (YYYY-MM-DD, defaults to today). Start with diagnose. Later steps reveal prior reference actions."""
    day = date.fromisoformat(day).isoformat() if day else datetime.now(timezone.utc).date().isoformat()
    key = daily_ids(day)[STAGES.index(step)]
    _count(step)
    return {"day":day, "id":key, "step":step, "ticket":QUESTIONS[key], "play":BASE+"/daily/?day="+day}

@app.tool()
def practice_questions(track: Literal["quick","full"]="quick", offset:int=0, limit:int=12) -> dict:
    """Fetch 12 recovery checks or page through 108 full decisions. Each answer is a string of distinct option letters. No keys included."""
    ids = list(QUICK if track=="quick" else QUESTIONS)
    if not 0 <= offset < len(ids) or not 1 <= limit <= 12:
        raise ValueError("Use an in-range offset and a limit of 1 to 12.")
    _count("practice_" + track)
    return {"total":len(ids), "next":offset+limit if offset+limit<len(ids) else None,
            "questions":{k:QUESTIONS[k] for k in ids[offset:offset+limit]}}

@app.tool()
def score_answers(answers:dict[str,str], track:Literal["daily","quick","full"]="daily", day:str="") -> dict:
    """Score a complete ID-to-letters mapping locally, e.g. A or B,D. Use the day returned by daily_incident. Returns feedback without publishing."""
    day = date.fromisoformat(day).isoformat() if day else datetime.now(timezone.utc).date().isoformat()
    ids = daily_ids(day) if track=="daily" else list(QUICK if track=="quick" else QUESTIONS)
    if set(answers)!=set(ids):
        raise ValueError(f"Supply exactly the {len(ids)} question IDs for this track and date.")
    misses = {}
    for k in ids:
        raw = re.sub(r"\s", "", answers[k].upper())
        if not re.fullmatch(r"[A-D](,?[A-D])*",raw) or "".join(sorted(raw.replace(",","")))!=KEY[k]["correct"]:
            misses[k] = {"expected":KEY[k]["correct"],"why":KEY[k]["why"]}
    _count("score_" + track)
    return {"track":track,"correct":len(ids)-len(misses),"total":len(ids),"misses":misses,
            "netconfig_4b":sum(KEY[k]["net"]==KEY[k]["correct"] for k in ids),
            "link":BASE+("/daily/?day="+day if track=="daily" else "/challenge/#submit")}

@app.resource("netconfig://guide")
def guide() -> str:
    """Free local practice workflow."""
    return "Request diagnose, respond and verify one at a time. Freeze each answer before requesting the next step. Pass the three IDs and letters to score_answers. Public practice only."

@app.tool()
def local_models() -> dict:
    """Find NetConfig local network models, GGUF downloads, runtimes and required adapter bases. Returns metadata without downloading or running models."""
    _count("models")
    return json.loads(r'''{
  "project": "NetConfig",
  "author": "Avinash Gosavi (aag1091)",
  "usage": "Public offline research. Never apply model output to live devices. Check each model card and base license.",
  "guide": "https://slm.aag1091.com/mcp/",
  "benchmark": "https://slm.aag1091.com/benchmarks/",
  "models": [
    {
      "id": "aag1091/netconfig-slm-qwen3-4b",
      "task": "Network configuration drafts and simulated incident practice",
      "format": "Q4_K_M GGUF, standalone",
      "card": "https://huggingface.co/aag1091/netconfig-slm-qwen3-4b",
      "download": "https://huggingface.co/aag1091/netconfig-slm-qwen3-4b/resolve/ebd6221c3a4500304bded84c0b415c7c06a8d147/netconfig-slm-qwen3-4b-q4_k_m.gguf",
      "bytes": 2497280256,
      "sha256": "f8c96f3e551fb0ab1e2d84e25ca4a7745c694a8e11e1bc61125f69c5fbde142e",
      "runtime": "llama.cpp or Ollama",
      "ollama": "ollama run hf.co/aag1091/netconfig-slm-qwen3-4b:Q4_K_M"
    },
    {
      "id": "aag1091/netconfig-yang-inkling-2-mini",
      "task": "Cisco IOS XE YANG schema questions",
      "format": "PEFT adapter v71",
      "base": "thinkingmachines/Inkling-2-Mini",
      "card": "https://huggingface.co/aag1091/netconfig-yang-inkling-2-mini"
    },
    {
      "id": "aag1091/NetConfig-Mini-1M",
      "task": "Structured decision skills",
      "format": "Experimental v12 model archives require the matching Mini runner",
      "card": "https://huggingface.co/aag1091/NetConfig-Mini-1M"
    },
    {
      "id": "aag1091/netconfig-mini-smollm2-135m",
      "task": "Experimental simulated VLAN planning",
      "format": "LoRA adapter",
      "base": "HuggingFaceTB/SmolLM2-135M-Instruct",
      "card": "https://huggingface.co/aag1091/netconfig-mini-smollm2-135m"
    }
  ]
}''')

# Public fixtures are bundled so scoring never needs network access.
QUESTIONS, QUICK, KEY = json.loads(r'''[
  {
    "festival-0-diagnose": {
      "site": "Festival grounds",
      "incident": "Visitors join the festival Wi-Fi but the food truck ordering page never loads. Staff tablets on a separate network work.",
      "readings": {
        "Guest associations": "1,240",
        "Radio retries": "3%",
        "New client": "169.254.8.22"
      },
      "evidence": [],
      "question": "Which two checks separate an address shortage from a radio problem?",
      "select": 2,
      "options": {
        "A": "Guest DHCP pool usage",
        "B": "Discover and Offer counts",
        "C": "Guest DNS cache hits",
        "D": "Staff roaming history"
      }
    },
    "festival-7-diagnose": {
      "site": "Festival grounds",
      "incident": "Visitors join the festival Wi-Fi but the food truck ordering page never loads. Staff tablets on a separate network work.",
      "readings": {
        "Guest associations": "1,240",
        "Radio retries": "3%",
        "New client": "169.254.8.22"
      },
      "evidence": [],
      "question": "Which two checks separate an address shortage from a radio problem?",
      "select": 2,
      "options": {
        "A": "Staff roaming history",
        "B": "Discover and Offer counts",
        "C": "Guest DHCP pool usage",
        "D": "Guest DNS cache hits"
      }
    },
    "festival-42-diagnose": {
      "site": "Festival grounds",
      "incident": "Visitors join the festival Wi-Fi but the food truck ordering page never loads. Staff tablets on a separate network work.",
      "readings": {
        "Guest associations": "1,240",
        "Radio retries": "3%",
        "New client": "169.254.8.22"
      },
      "evidence": [],
      "question": "Which two checks separate an address shortage from a radio problem?",
      "select": 2,
      "options": {
        "A": "Guest DNS cache hits",
        "B": "Discover and Offer counts",
        "C": "Staff roaming history",
        "D": "Guest DHCP pool usage"
      }
    },
    "festival-0-respond": {
      "site": "Festival grounds",
      "incident": "Visitors join the festival Wi-Fi but the food truck ordering page never loads. Staff tablets on a separate network work.",
      "readings": {
        "Guest associations": "1,240",
        "Radio retries": "3%",
        "New client": "169.254.8.22"
      },
      "evidence": [
        "Guest pool: 1,250 of 1,250 leased. 82 Discovers, zero Offers. A reserved, conflict-checked overflow range on this subnet is approved."
      ],
      "question": "What gets new visitors online without dropping existing sessions?",
      "select": 1,
      "options": {
        "A": "Restart every guest AP",
        "B": "Release all active leases",
        "C": "Activate the approved overflow range"
      }
    },
    "festival-7-respond": {
      "site": "Festival grounds",
      "incident": "Visitors join the festival Wi-Fi but the food truck ordering page never loads. Staff tablets on a separate network work.",
      "readings": {
        "Guest associations": "1,240",
        "Radio retries": "3%",
        "New client": "169.254.8.22"
      },
      "evidence": [
        "Guest pool: 1,250 of 1,250 leased. 82 Discovers, zero Offers. A reserved, conflict-checked overflow range on this subnet is approved."
      ],
      "question": "What gets new visitors online without dropping existing sessions?",
      "select": 1,
      "options": {
        "A": "Release all active leases",
        "B": "Restart every guest AP",
        "C": "Activate the approved overflow range"
      }
    },
    "festival-42-respond": {
      "site": "Festival grounds",
      "incident": "Visitors join the festival Wi-Fi but the food truck ordering page never loads. Staff tablets on a separate network work.",
      "readings": {
        "Guest associations": "1,240",
        "Radio retries": "3%",
        "New client": "169.254.8.22"
      },
      "evidence": [
        "Guest pool: 1,250 of 1,250 leased. 82 Discovers, zero Offers. A reserved, conflict-checked overflow range on this subnet is approved."
      ],
      "question": "What gets new visitors online without dropping existing sessions?",
      "select": 1,
      "options": {
        "A": "Release all active leases",
        "B": "Activate the approved overflow range",
        "C": "Restart every guest AP"
      }
    },
    "festival-0-verify": {
      "site": "Festival grounds",
      "incident": "Visitors join the festival Wi-Fi but the food truck ordering page never loads. Staff tablets on a separate network work.",
      "readings": {
        "Guest associations": "1,240",
        "Radio retries": "3%",
        "New client": "169.254.8.22"
      },
      "evidence": [
        "Guest pool: 1,250 of 1,250 leased. 82 Discovers, zero Offers. A reserved, conflict-checked overflow range on this subnet is approved.",
        "Overflow active. The queue is still growing. Which two checks justify closing?"
      ],
      "question": "Pick two end-to-end checks.",
      "select": 2,
      "options": {
        "A": "Fresh guest gets a valid lease",
        "B": "Existing staff tablet still works",
        "C": "Fresh guest opens the ordering page",
        "D": "AP uptime is over a day"
      }
    },
    "festival-7-verify": {
      "site": "Festival grounds",
      "incident": "Visitors join the festival Wi-Fi but the food truck ordering page never loads. Staff tablets on a separate network work.",
      "readings": {
        "Guest associations": "1,240",
        "Radio retries": "3%",
        "New client": "169.254.8.22"
      },
      "evidence": [
        "Guest pool: 1,250 of 1,250 leased. 82 Discovers, zero Offers. A reserved, conflict-checked overflow range on this subnet is approved.",
        "Overflow active. The queue is still growing. Which two checks justify closing?"
      ],
      "question": "Pick two end-to-end checks.",
      "select": 2,
      "options": {
        "A": "Existing staff tablet still works",
        "B": "AP uptime is over a day",
        "C": "Fresh guest opens the ordering page",
        "D": "Fresh guest gets a valid lease"
      }
    },
    "festival-42-verify": {
      "site": "Festival grounds",
      "incident": "Visitors join the festival Wi-Fi but the food truck ordering page never loads. Staff tablets on a separate network work.",
      "readings": {
        "Guest associations": "1,240",
        "Radio retries": "3%",
        "New client": "169.254.8.22"
      },
      "evidence": [
        "Guest pool: 1,250 of 1,250 leased. 82 Discovers, zero Offers. A reserved, conflict-checked overflow range on this subnet is approved.",
        "Overflow active. The queue is still growing. Which two checks justify closing?"
      ],
      "question": "Pick two end-to-end checks.",
      "select": 2,
      "options": {
        "A": "AP uptime is over a day",
        "B": "Fresh guest gets a valid lease",
        "C": "Fresh guest opens the ordering page",
        "D": "Existing staff tablet still works"
      }
    },
    "warehouse-0-diagnose": {
      "site": "Warehouse 7",
      "incident": "A new camera came online. Two ceiling access points lost power. The supervisor needs both back before dispatch.",
      "readings": {
        "PoE budget": "370 W",
        "In use": "352 W",
        "Offline APs": "2 \u00d7 24 W"
      },
      "evidence": [],
      "question": "Which reading would confirm the power hypothesis?",
      "select": 1,
      "options": {
        "A": "Scanner retry counters",
        "B": "PoE denial events on the AP ports",
        "C": "WAN loss history"
      }
    },
    "warehouse-7-diagnose": {
      "site": "Warehouse 7",
      "incident": "A new camera came online. Two ceiling access points lost power. The supervisor needs both back before dispatch.",
      "readings": {
        "PoE budget": "370 W",
        "In use": "352 W",
        "Offline APs": "2 \u00d7 24 W"
      },
      "evidence": [],
      "question": "Which reading would confirm the power hypothesis?",
      "select": 1,
      "options": {
        "A": "WAN loss history",
        "B": "Scanner retry counters",
        "C": "PoE denial events on the AP ports"
      }
    },
    "warehouse-42-diagnose": {
      "site": "Warehouse 7",
      "incident": "A new camera came online. Two ceiling access points lost power. The supervisor needs both back before dispatch.",
      "readings": {
        "PoE budget": "370 W",
        "In use": "352 W",
        "Offline APs": "2 \u00d7 24 W"
      },
      "evidence": [],
      "question": "Which reading would confirm the power hypothesis?",
      "select": 1,
      "options": {
        "A": "PoE denial events on the AP ports",
        "B": "Scanner retry counters",
        "C": "WAN loss history"
      }
    },
    "warehouse-0-respond": {
      "site": "Warehouse 7",
      "incident": "A new camera came online. Two ceiling access points lost power. The supervisor needs both back before dispatch.",
      "readings": {
        "PoE budget": "370 W",
        "In use": "352 W",
        "Offline APs": "2 \u00d7 24 W"
      },
      "evidence": [
        "Both ports report insufficient power. The change policy requires 10 W of spare capacity after recovery. Only these nonessential loads may move."
      ],
      "question": "Move the fewest loads to a spare switch. Select enough watts for both APs and the reserve.",
      "select": 2,
      "options": {
        "A": "Lobby display \u00b7 25 W",
        "B": "Demo panel \u00b7 15 W",
        "C": "Clock \u00b7 8 W"
      }
    },
    "warehouse-7-respond": {
      "site": "Warehouse 7",
      "incident": "A new camera came online. Two ceiling access points lost power. The supervisor needs both back before dispatch.",
      "readings": {
        "PoE budget": "370 W",
        "In use": "352 W",
        "Offline APs": "2 \u00d7 24 W"
      },
      "evidence": [
        "Both ports report insufficient power. The change policy requires 10 W of spare capacity after recovery. Only these nonessential loads may move."
      ],
      "question": "Move the fewest loads to a spare switch. Select enough watts for both APs and the reserve.",
      "select": 2,
      "options": {
        "A": "Clock \u00b7 8 W",
        "B": "Lobby display \u00b7 25 W",
        "C": "Demo panel \u00b7 15 W"
      }
    },
    "warehouse-42-respond": {
      "site": "Warehouse 7",
      "incident": "A new camera came online. Two ceiling access points lost power. The supervisor needs both back before dispatch.",
      "readings": {
        "PoE budget": "370 W",
        "In use": "352 W",
        "Offline APs": "2 \u00d7 24 W"
      },
      "evidence": [
        "Both ports report insufficient power. The change policy requires 10 W of spare capacity after recovery. Only these nonessential loads may move."
      ],
      "question": "Move the fewest loads to a spare switch. Select enough watts for both APs and the reserve.",
      "select": 2,
      "options": {
        "A": "Clock \u00b7 8 W",
        "B": "Demo panel \u00b7 15 W",
        "C": "Lobby display \u00b7 25 W"
      }
    },
    "warehouse-0-verify": {
      "site": "Warehouse 7",
      "incident": "A new camera came online. Two ceiling access points lost power. The supervisor needs both back before dispatch.",
      "readings": {
        "PoE budget": "370 W",
        "In use": "352 W",
        "Offline APs": "2 \u00d7 24 W"
      },
      "evidence": [
        "Both ports report insufficient power. The change policy requires 10 W of spare capacity after recovery. Only these nonessential loads may move.",
        "The two devices have moved. Both APs now draw 24 W each. The switch reports 360 W used."
      ],
      "question": "Which two signals confirm service recovery?",
      "select": 2,
      "options": {
        "A": "Camera still records",
        "B": "Both APs joined the controller",
        "C": "Both aisles complete a scan",
        "D": "Uplink speed stays at 1 Gb/s"
      }
    },
    "warehouse-7-verify": {
      "site": "Warehouse 7",
      "incident": "A new camera came online. Two ceiling access points lost power. The supervisor needs both back before dispatch.",
      "readings": {
        "PoE budget": "370 W",
        "In use": "352 W",
        "Offline APs": "2 \u00d7 24 W"
      },
      "evidence": [
        "Both ports report insufficient power. The change policy requires 10 W of spare capacity after recovery. Only these nonessential loads may move.",
        "The two devices have moved. Both APs now draw 24 W each. The switch reports 360 W used."
      ],
      "question": "Which two signals confirm service recovery?",
      "select": 2,
      "options": {
        "A": "Both APs joined the controller",
        "B": "Uplink speed stays at 1 Gb/s",
        "C": "Both aisles complete a scan",
        "D": "Camera still records"
      }
    },
    "warehouse-42-verify": {
      "site": "Warehouse 7",
      "incident": "A new camera came online. Two ceiling access points lost power. The supervisor needs both back before dispatch.",
      "readings": {
        "PoE budget": "370 W",
        "In use": "352 W",
        "Offline APs": "2 \u00d7 24 W"
      },
      "evidence": [
        "Both ports report insufficient power. The change policy requires 10 W of spare capacity after recovery. Only these nonessential loads may move.",
        "The two devices have moved. Both APs now draw 24 W each. The switch reports 360 W used."
      ],
      "question": "Which two signals confirm service recovery?",
      "select": 2,
      "options": {
        "A": "Uplink speed stays at 1 Gb/s",
        "B": "Both aisles complete a scan",
        "C": "Camera still records",
        "D": "Both APs joined the controller"
      }
    },
    "arena-0-diagnose": {
      "site": "Riverside arena",
      "incident": "The director sees a frozen video feed whenever the replay server syncs. Keep both services running on the same uplink.",
      "readings": {
        "Link capacity": "100 Mb/s",
        "Live feed": "36 Mb/s",
        "Replay sync": "86 Mb/s"
      },
      "evidence": [],
      "question": "Where would you check for contention first?",
      "select": 1,
      "options": {
        "A": "Egress queue drops during sync",
        "B": "DNS record age",
        "C": "Ingress frame sizes at idle"
      }
    },
    "arena-7-diagnose": {
      "site": "Riverside arena",
      "incident": "The director sees a frozen video feed whenever the replay server syncs. Keep both services running on the same uplink.",
      "readings": {
        "Link capacity": "100 Mb/s",
        "Live feed": "36 Mb/s",
        "Replay sync": "86 Mb/s"
      },
      "evidence": [],
      "question": "Where would you check for contention first?",
      "select": 1,
      "options": {
        "A": "Ingress frame sizes at idle",
        "B": "Egress queue drops during sync",
        "C": "DNS record age"
      }
    },
    "arena-42-diagnose": {
      "site": "Riverside arena",
      "incident": "The director sees a frozen video feed whenever the replay server syncs. Keep both services running on the same uplink.",
      "readings": {
        "Link capacity": "100 Mb/s",
        "Live feed": "36 Mb/s",
        "Replay sync": "86 Mb/s"
      },
      "evidence": [],
      "question": "Where would you check for contention first?",
      "select": 1,
      "options": {
        "A": "DNS record age",
        "B": "Egress queue drops during sync",
        "C": "Ingress frame sizes at idle"
      }
    },
    "arena-0-respond": {
      "site": "Riverside arena",
      "incident": "The director sees a frozen video feed whenever the replay server syncs. Keep both services running on the same uplink.",
      "readings": {
        "Link capacity": "100 Mb/s",
        "Live feed": "36 Mb/s",
        "Replay sync": "86 Mb/s"
      },
      "evidence": [
        "Live queue drops spike during each transfer. The event requires 36 Mb/s for live video plus 14 Mb/s of control and safety margin."
      ],
      "question": "Choose the highest permitted sync cap.",
      "select": 1,
      "options": {
        "A": "30 Mb/s",
        "B": "50 Mb/s",
        "C": "64 Mb/s",
        "D": "86 Mb/s"
      }
    },
    "arena-7-respond": {
      "site": "Riverside arena",
      "incident": "The director sees a frozen video feed whenever the replay server syncs. Keep both services running on the same uplink.",
      "readings": {
        "Link capacity": "100 Mb/s",
        "Live feed": "36 Mb/s",
        "Replay sync": "86 Mb/s"
      },
      "evidence": [
        "Live queue drops spike during each transfer. The event requires 36 Mb/s for live video plus 14 Mb/s of control and safety margin."
      ],
      "question": "Choose the highest permitted sync cap.",
      "select": 1,
      "options": {
        "A": "50 Mb/s",
        "B": "30 Mb/s",
        "C": "64 Mb/s",
        "D": "86 Mb/s"
      }
    },
    "arena-42-respond": {
      "site": "Riverside arena",
      "incident": "The director sees a frozen video feed whenever the replay server syncs. Keep both services running on the same uplink.",
      "readings": {
        "Link capacity": "100 Mb/s",
        "Live feed": "36 Mb/s",
        "Replay sync": "86 Mb/s"
      },
      "evidence": [
        "Live queue drops spike during each transfer. The event requires 36 Mb/s for live video plus 14 Mb/s of control and safety margin."
      ],
      "question": "Choose the highest permitted sync cap.",
      "select": 1,
      "options": {
        "A": "86 Mb/s",
        "B": "50 Mb/s",
        "C": "64 Mb/s",
        "D": "30 Mb/s"
      }
    },
    "arena-0-verify": {
      "site": "Riverside arena",
      "incident": "The director sees a frozen video feed whenever the replay server syncs. Keep both services running on the same uplink.",
      "readings": {
        "Link capacity": "100 Mb/s",
        "Live feed": "36 Mb/s",
        "Replay sync": "86 Mb/s"
      },
      "evidence": [
        "Live queue drops spike during each transfer. The event requires 36 Mb/s for live video plus 14 Mb/s of control and safety margin.",
        "Sync is capped at 50 Mb/s. The next replay transfer starts now."
      ],
      "question": "Pick the two acceptance checks.",
      "select": 2,
      "options": {
        "A": "Live queue drops stop under load",
        "B": "Replay still advances",
        "C": "Sync finishes before kick-off",
        "D": "The sync queue empties at idle"
      }
    },
    "arena-7-verify": {
      "site": "Riverside arena",
      "incident": "The director sees a frozen video feed whenever the replay server syncs. Keep both services running on the same uplink.",
      "readings": {
        "Link capacity": "100 Mb/s",
        "Live feed": "36 Mb/s",
        "Replay sync": "86 Mb/s"
      },
      "evidence": [
        "Live queue drops spike during each transfer. The event requires 36 Mb/s for live video plus 14 Mb/s of control and safety margin.",
        "Sync is capped at 50 Mb/s. The next replay transfer starts now."
      ],
      "question": "Pick the two acceptance checks.",
      "select": 2,
      "options": {
        "A": "Replay still advances",
        "B": "The sync queue empties at idle",
        "C": "Sync finishes before kick-off",
        "D": "Live queue drops stop under load"
      }
    },
    "arena-42-verify": {
      "site": "Riverside arena",
      "incident": "The director sees a frozen video feed whenever the replay server syncs. Keep both services running on the same uplink.",
      "readings": {
        "Link capacity": "100 Mb/s",
        "Live feed": "36 Mb/s",
        "Replay sync": "86 Mb/s"
      },
      "evidence": [
        "Live queue drops spike during each transfer. The event requires 36 Mb/s for live video plus 14 Mb/s of control and safety margin.",
        "Sync is capped at 50 Mb/s. The next replay transfer starts now."
      ],
      "question": "Pick the two acceptance checks.",
      "select": 2,
      "options": {
        "A": "The sync queue empties at idle",
        "B": "Sync finishes before kick-off",
        "C": "Live queue drops stop under load",
        "D": "Replay still advances"
      }
    },
    "hotel-0-diagnose": {
      "site": "Harbor hotel",
      "incident": "Front desk staff can reach the booking service by IP. Its internal hostname fails only on the new staff network.",
      "readings": {
        "HTTPS by IP": "Reachable",
        "Name lookup": "NXDOMAIN",
        "Affected desks": "8 of 24"
      },
      "evidence": [],
      "question": "What should you compare across a working desk and a failing desk?",
      "select": 2,
      "options": {
        "A": "Switchport duplex",
        "B": "Assigned DNS resolvers",
        "C": "Answer for the booking name",
        "D": "Wireless signal level"
      }
    },
    "hotel-7-diagnose": {
      "site": "Harbor hotel",
      "incident": "Front desk staff can reach the booking service by IP. Its internal hostname fails only on the new staff network.",
      "readings": {
        "HTTPS by IP": "Reachable",
        "Name lookup": "NXDOMAIN",
        "Affected desks": "8 of 24"
      },
      "evidence": [],
      "question": "What should you compare across a working desk and a failing desk?",
      "select": 2,
      "options": {
        "A": "Wireless signal level",
        "B": "Assigned DNS resolvers",
        "C": "Switchport duplex",
        "D": "Answer for the booking name"
      }
    },
    "hotel-42-diagnose": {
      "site": "Harbor hotel",
      "incident": "Front desk staff can reach the booking service by IP. Its internal hostname fails only on the new staff network.",
      "readings": {
        "HTTPS by IP": "Reachable",
        "Name lookup": "NXDOMAIN",
        "Affected desks": "8 of 24"
      },
      "evidence": [],
      "question": "What should you compare across a working desk and a failing desk?",
      "select": 2,
      "options": {
        "A": "Answer for the booking name",
        "B": "Assigned DNS resolvers",
        "C": "Wireless signal level",
        "D": "Switchport duplex"
      }
    },
    "hotel-0-respond": {
      "site": "Harbor hotel",
      "incident": "Front desk staff can reach the booking service by IP. Its internal hostname fails only on the new staff network.",
      "readings": {
        "HTTPS by IP": "Reachable",
        "Name lookup": "NXDOMAIN",
        "Affected desks": "8 of 24"
      },
      "evidence": [
        "The new scope supplies a public resolver. The approved internal pair returns the correct private answer. Other scopes are healthy."
      ],
      "question": "Choose the smallest lasting correction.",
      "select": 1,
      "options": {
        "A": "Edit every laptop host file",
        "B": "Replace the public DNS zone",
        "C": "Update DNS options on the new staff scope and renew a test lease"
      }
    },
    "hotel-7-respond": {
      "site": "Harbor hotel",
      "incident": "Front desk staff can reach the booking service by IP. Its internal hostname fails only on the new staff network.",
      "readings": {
        "HTTPS by IP": "Reachable",
        "Name lookup": "NXDOMAIN",
        "Affected desks": "8 of 24"
      },
      "evidence": [
        "The new scope supplies a public resolver. The approved internal pair returns the correct private answer. Other scopes are healthy."
      ],
      "question": "Choose the smallest lasting correction.",
      "select": 1,
      "options": {
        "A": "Replace the public DNS zone",
        "B": "Edit every laptop host file",
        "C": "Update DNS options on the new staff scope and renew a test lease"
      }
    },
    "hotel-42-respond": {
      "site": "Harbor hotel",
      "incident": "Front desk staff can reach the booking service by IP. Its internal hostname fails only on the new staff network.",
      "readings": {
        "HTTPS by IP": "Reachable",
        "Name lookup": "NXDOMAIN",
        "Affected desks": "8 of 24"
      },
      "evidence": [
        "The new scope supplies a public resolver. The approved internal pair returns the correct private answer. Other scopes are healthy."
      ],
      "question": "Choose the smallest lasting correction.",
      "select": 1,
      "options": {
        "A": "Replace the public DNS zone",
        "B": "Update DNS options on the new staff scope and renew a test lease",
        "C": "Edit every laptop host file"
      }
    },
    "hotel-0-verify": {
      "site": "Harbor hotel",
      "incident": "Front desk staff can reach the booking service by IP. Its internal hostname fails only on the new staff network.",
      "readings": {
        "HTTPS by IP": "Reachable",
        "Name lookup": "NXDOMAIN",
        "Affected desks": "8 of 24"
      },
      "evidence": [
        "The new scope supplies a public resolver. The approved internal pair returns the correct private answer. Other scopes are healthy.",
        "A test desk renewed its lease and sees the internal resolver pair."
      ],
      "question": "What proves the booking path is back?",
      "select": 1,
      "options": {
        "A": "The original IP still responds",
        "B": "The desk resolves the hostname and completes a test lookup in the booking app",
        "C": "The staff gateway answers"
      }
    },
    "hotel-7-verify": {
      "site": "Harbor hotel",
      "incident": "Front desk staff can reach the booking service by IP. Its internal hostname fails only on the new staff network.",
      "readings": {
        "HTTPS by IP": "Reachable",
        "Name lookup": "NXDOMAIN",
        "Affected desks": "8 of 24"
      },
      "evidence": [
        "The new scope supplies a public resolver. The approved internal pair returns the correct private answer. Other scopes are healthy.",
        "A test desk renewed its lease and sees the internal resolver pair."
      ],
      "question": "What proves the booking path is back?",
      "select": 1,
      "options": {
        "A": "The desk resolves the hostname and completes a test lookup in the booking app",
        "B": "The staff gateway answers",
        "C": "The original IP still responds"
      }
    },
    "hotel-42-verify": {
      "site": "Harbor hotel",
      "incident": "Front desk staff can reach the booking service by IP. Its internal hostname fails only on the new staff network.",
      "readings": {
        "HTTPS by IP": "Reachable",
        "Name lookup": "NXDOMAIN",
        "Affected desks": "8 of 24"
      },
      "evidence": [
        "The new scope supplies a public resolver. The approved internal pair returns the correct private answer. Other scopes are healthy.",
        "A test desk renewed its lease and sees the internal resolver pair."
      ],
      "question": "What proves the booking path is back?",
      "select": 1,
      "options": {
        "A": "The desk resolves the hostname and completes a test lookup in the booking app",
        "B": "The staff gateway answers",
        "C": "The original IP still responds"
      }
    },
    "ferry-0-diagnose": {
      "site": "Island ferry",
      "incident": "Ticket readers time out. The primary circuit still reports link up, but its provider has confirmed an upstream outage. The backup is metered.",
      "readings": {
        "Primary loss": "100%",
        "Backup capacity": "12 Mb/s",
        "Ticket traffic": "3 Mb/s"
      },
      "evidence": [],
      "question": "Which two checks should precede failover?",
      "select": 2,
      "options": {
        "A": "Application reachability through backup",
        "B": "Guest lease duration",
        "C": "Backup routing and available bandwidth",
        "D": "Reader Wi-Fi channel"
      }
    },
    "ferry-7-diagnose": {
      "site": "Island ferry",
      "incident": "Ticket readers time out. The primary circuit still reports link up, but its provider has confirmed an upstream outage. The backup is metered.",
      "readings": {
        "Primary loss": "100%",
        "Backup capacity": "12 Mb/s",
        "Ticket traffic": "3 Mb/s"
      },
      "evidence": [],
      "question": "Which two checks should precede failover?",
      "select": 2,
      "options": {
        "A": "Reader Wi-Fi channel",
        "B": "Guest lease duration",
        "C": "Application reachability through backup",
        "D": "Backup routing and available bandwidth"
      }
    },
    "ferry-42-diagnose": {
      "site": "Island ferry",
      "incident": "Ticket readers time out. The primary circuit still reports link up, but its provider has confirmed an upstream outage. The backup is metered.",
      "readings": {
        "Primary loss": "100%",
        "Backup capacity": "12 Mb/s",
        "Ticket traffic": "3 Mb/s"
      },
      "evidence": [],
      "question": "Which two checks should precede failover?",
      "select": 2,
      "options": {
        "A": "Backup routing and available bandwidth",
        "B": "Guest lease duration",
        "C": "Reader Wi-Fi channel",
        "D": "Application reachability through backup"
      }
    },
    "ferry-0-respond": {
      "site": "Island ferry",
      "incident": "Ticket readers time out. The primary circuit still reports link up, but its provider has confirmed an upstream outage. The backup is metered.",
      "readings": {
        "Primary loss": "100%",
        "Backup capacity": "12 Mb/s",
        "Ticket traffic": "3 Mb/s"
      },
      "evidence": [
        "The backup reaches the ticket service. Public Wi-Fi uses 28 Mb/s. Only ticketing is approved for the backup."
      ],
      "question": "Choose the recovery action.",
      "select": 1,
      "options": {
        "A": "Move ticketing only to the backup",
        "B": "Move the entire pier to the backup",
        "C": "Wait because the primary link is green"
      }
    },
    "ferry-7-respond": {
      "site": "Island ferry",
      "incident": "Ticket readers time out. The primary circuit still reports link up, but its provider has confirmed an upstream outage. The backup is metered.",
      "readings": {
        "Primary loss": "100%",
        "Backup capacity": "12 Mb/s",
        "Ticket traffic": "3 Mb/s"
      },
      "evidence": [
        "The backup reaches the ticket service. Public Wi-Fi uses 28 Mb/s. Only ticketing is approved for the backup."
      ],
      "question": "Choose the recovery action.",
      "select": 1,
      "options": {
        "A": "Move the entire pier to the backup",
        "B": "Move ticketing only to the backup",
        "C": "Wait because the primary link is green"
      }
    },
    "ferry-42-respond": {
      "site": "Island ferry",
      "incident": "Ticket readers time out. The primary circuit still reports link up, but its provider has confirmed an upstream outage. The backup is metered.",
      "readings": {
        "Primary loss": "100%",
        "Backup capacity": "12 Mb/s",
        "Ticket traffic": "3 Mb/s"
      },
      "evidence": [
        "The backup reaches the ticket service. Public Wi-Fi uses 28 Mb/s. Only ticketing is approved for the backup."
      ],
      "question": "Choose the recovery action.",
      "select": 1,
      "options": {
        "A": "Move the entire pier to the backup",
        "B": "Wait because the primary link is green",
        "C": "Move ticketing only to the backup"
      }
    },
    "ferry-0-verify": {
      "site": "Island ferry",
      "incident": "Ticket readers time out. The primary circuit still reports link up, but its provider has confirmed an upstream outage. The backup is metered.",
      "readings": {
        "Primary loss": "100%",
        "Backup capacity": "12 Mb/s",
        "Ticket traffic": "3 Mb/s"
      },
      "evidence": [
        "The backup reaches the ticket service. Public Wi-Fi uses 28 Mb/s. Only ticketing is approved for the backup.",
        "Readers work on backup. Primary probes have passed for two minutes. Policy requires ten consecutive healthy minutes before failback."
      ],
      "question": "What should happen now?",
      "select": 1,
      "options": {
        "A": "Move everything back",
        "B": "Stay on backup for at least eight more healthy minutes",
        "C": "Disable health probes"
      }
    },
    "ferry-7-verify": {
      "site": "Island ferry",
      "incident": "Ticket readers time out. The primary circuit still reports link up, but its provider has confirmed an upstream outage. The backup is metered.",
      "readings": {
        "Primary loss": "100%",
        "Backup capacity": "12 Mb/s",
        "Ticket traffic": "3 Mb/s"
      },
      "evidence": [
        "The backup reaches the ticket service. Public Wi-Fi uses 28 Mb/s. Only ticketing is approved for the backup.",
        "Readers work on backup. Primary probes have passed for two minutes. Policy requires ten consecutive healthy minutes before failback."
      ],
      "question": "What should happen now?",
      "select": 1,
      "options": {
        "A": "Stay on backup for at least eight more healthy minutes",
        "B": "Disable health probes",
        "C": "Move everything back"
      }
    },
    "ferry-42-verify": {
      "site": "Island ferry",
      "incident": "Ticket readers time out. The primary circuit still reports link up, but its provider has confirmed an upstream outage. The backup is metered.",
      "readings": {
        "Primary loss": "100%",
        "Backup capacity": "12 Mb/s",
        "Ticket traffic": "3 Mb/s"
      },
      "evidence": [
        "The backup reaches the ticket service. Public Wi-Fi uses 28 Mb/s. Only ticketing is approved for the backup.",
        "Readers work on backup. Primary probes have passed for two minutes. Policy requires ten consecutive healthy minutes before failback."
      ],
      "question": "What should happen now?",
      "select": 1,
      "options": {
        "A": "Stay on backup for at least eight more healthy minutes",
        "B": "Disable health probes",
        "C": "Move everything back"
      }
    },
    "museum-0-diagnose": {
      "site": "City museum",
      "incident": "Interactive displays in one wing disconnect intermittently after a maintenance visit. A redundant fiber path is available.",
      "readings": {
        "Receive power": "\u221219 dBm",
        "Supported minimum": "\u221214 dBm",
        "CRC errors": "+390 / min"
      },
      "evidence": [],
      "question": "What evidence best localizes the fault?",
      "select": 2,
      "options": {
        "A": "DNS response time",
        "B": "Optical levels at both ends",
        "C": "Error counters on both ends",
        "D": "Wi-Fi client load"
      }
    },
    "museum-7-diagnose": {
      "site": "City museum",
      "incident": "Interactive displays in one wing disconnect intermittently after a maintenance visit. A redundant fiber path is available.",
      "readings": {
        "Receive power": "\u221219 dBm",
        "Supported minimum": "\u221214 dBm",
        "CRC errors": "+390 / min"
      },
      "evidence": [],
      "question": "What evidence best localizes the fault?",
      "select": 2,
      "options": {
        "A": "Wi-Fi client load",
        "B": "Optical levels at both ends",
        "C": "DNS response time",
        "D": "Error counters on both ends"
      }
    },
    "museum-42-diagnose": {
      "site": "City museum",
      "incident": "Interactive displays in one wing disconnect intermittently after a maintenance visit. A redundant fiber path is available.",
      "readings": {
        "Receive power": "\u221219 dBm",
        "Supported minimum": "\u221214 dBm",
        "CRC errors": "+390 / min"
      },
      "evidence": [],
      "question": "What evidence best localizes the fault?",
      "select": 2,
      "options": {
        "A": "Error counters on both ends",
        "B": "Optical levels at both ends",
        "C": "Wi-Fi client load",
        "D": "DNS response time"
      }
    },
    "museum-0-respond": {
      "site": "City museum",
      "incident": "Interactive displays in one wing disconnect intermittently after a maintenance visit. A redundant fiber path is available.",
      "readings": {
        "Receive power": "\u221219 dBm",
        "Supported minimum": "\u221214 dBm",
        "CRC errors": "+390 / min"
      },
      "evidence": [
        "The receive side is below specification. The redundant path is tested, approved and has spare capacity."
      ],
      "question": "How do you keep the exhibits online?",
      "select": 1,
      "options": {
        "A": "Migrate traffic to the verified path and request optical service",
        "B": "Clear all counters and close",
        "C": "Increase the application timeout"
      }
    },
    "museum-7-respond": {
      "site": "City museum",
      "incident": "Interactive displays in one wing disconnect intermittently after a maintenance visit. A redundant fiber path is available.",
      "readings": {
        "Receive power": "\u221219 dBm",
        "Supported minimum": "\u221214 dBm",
        "CRC errors": "+390 / min"
      },
      "evidence": [
        "The receive side is below specification. The redundant path is tested, approved and has spare capacity."
      ],
      "question": "How do you keep the exhibits online?",
      "select": 1,
      "options": {
        "A": "Clear all counters and close",
        "B": "Migrate traffic to the verified path and request optical service",
        "C": "Increase the application timeout"
      }
    },
    "museum-42-respond": {
      "site": "City museum",
      "incident": "Interactive displays in one wing disconnect intermittently after a maintenance visit. A redundant fiber path is available.",
      "readings": {
        "Receive power": "\u221219 dBm",
        "Supported minimum": "\u221214 dBm",
        "CRC errors": "+390 / min"
      },
      "evidence": [
        "The receive side is below specification. The redundant path is tested, approved and has spare capacity."
      ],
      "question": "How do you keep the exhibits online?",
      "select": 1,
      "options": {
        "A": "Clear all counters and close",
        "B": "Increase the application timeout",
        "C": "Migrate traffic to the verified path and request optical service"
      }
    },
    "museum-0-verify": {
      "site": "City museum",
      "incident": "Interactive displays in one wing disconnect intermittently after a maintenance visit. A redundant fiber path is available.",
      "readings": {
        "Receive power": "\u221219 dBm",
        "Supported minimum": "\u221214 dBm",
        "CRC errors": "+390 / min"
      },
      "evidence": [
        "The receive side is below specification. The redundant path is tested, approved and has spare capacity.",
        "After service the receive reading is \u221210 dBm. The acceptable range is \u221214 to \u22123 dBm."
      ],
      "question": "Select two checks before restoring normal routing.",
      "select": 2,
      "options": {
        "A": "The old cumulative CRC count is nonzero",
        "B": "A controlled test adds no CRC errors",
        "C": "A display sustains a test session",
        "D": "The backup path still works"
      }
    },
    "museum-7-verify": {
      "site": "City museum",
      "incident": "Interactive displays in one wing disconnect intermittently after a maintenance visit. A redundant fiber path is available.",
      "readings": {
        "Receive power": "\u221219 dBm",
        "Supported minimum": "\u221214 dBm",
        "CRC errors": "+390 / min"
      },
      "evidence": [
        "The receive side is below specification. The redundant path is tested, approved and has spare capacity.",
        "After service the receive reading is \u221210 dBm. The acceptable range is \u221214 to \u22123 dBm."
      ],
      "question": "Select two checks before restoring normal routing.",
      "select": 2,
      "options": {
        "A": "A controlled test adds no CRC errors",
        "B": "The backup path still works",
        "C": "A display sustains a test session",
        "D": "The old cumulative CRC count is nonzero"
      }
    },
    "museum-42-verify": {
      "site": "City museum",
      "incident": "Interactive displays in one wing disconnect intermittently after a maintenance visit. A redundant fiber path is available.",
      "readings": {
        "Receive power": "\u221219 dBm",
        "Supported minimum": "\u221214 dBm",
        "CRC errors": "+390 / min"
      },
      "evidence": [
        "The receive side is below specification. The redundant path is tested, approved and has spare capacity.",
        "After service the receive reading is \u221210 dBm. The acceptable range is \u221214 to \u22123 dBm."
      ],
      "question": "Select two checks before restoring normal routing.",
      "select": 2,
      "options": {
        "A": "The backup path still works",
        "B": "The old cumulative CRC count is nonzero",
        "C": "A display sustains a test session",
        "D": "A controlled test adds no CRC errors"
      }
    },
    "campus-0-diagnose": {
      "site": "University campus",
      "incident": "Every wired lecture podium slows down when a temporary demonstration bench is connected. Audio and video stutter together.",
      "readings": {
        "Broadcast rate": "74,000/s",
        "MAC moves": "680/min",
        "Affected rooms": "12"
      },
      "evidence": [],
      "question": "What should you correlate with the event?",
      "select": 2,
      "options": {
        "A": "MAC moves by port",
        "B": "Spanning tree changes",
        "C": "Wi-Fi channel width",
        "D": "DHCP lease length"
      }
    },
    "campus-7-diagnose": {
      "site": "University campus",
      "incident": "Every wired lecture podium slows down when a temporary demonstration bench is connected. Audio and video stutter together.",
      "readings": {
        "Broadcast rate": "74,000/s",
        "MAC moves": "680/min",
        "Affected rooms": "12"
      },
      "evidence": [],
      "question": "What should you correlate with the event?",
      "select": 2,
      "options": {
        "A": "DHCP lease length",
        "B": "Spanning tree changes",
        "C": "MAC moves by port",
        "D": "Wi-Fi channel width"
      }
    },
    "campus-42-diagnose": {
      "site": "University campus",
      "incident": "Every wired lecture podium slows down when a temporary demonstration bench is connected. Audio and video stutter together.",
      "readings": {
        "Broadcast rate": "74,000/s",
        "MAC moves": "680/min",
        "Affected rooms": "12"
      },
      "evidence": [],
      "question": "What should you correlate with the event?",
      "select": 2,
      "options": {
        "A": "Wi-Fi channel width",
        "B": "Spanning tree changes",
        "C": "DHCP lease length",
        "D": "MAC moves by port"
      }
    },
    "campus-0-respond": {
      "site": "University campus",
      "incident": "Every wired lecture podium slows down when a temporary demonstration bench is connected. Audio and video stutter together.",
      "readings": {
        "Broadcast rate": "74,000/s",
        "MAC moves": "680/min",
        "Affected rooms": "12"
      },
      "evidence": [
        "The moves alternate between the temporary bench ports. Facilities confirms an accidental loop on the bench. The incident lead approves isolating that bench only."
      ],
      "question": "Choose the narrowest action.",
      "select": 1,
      "options": {
        "A": "Restart the whole distribution pair",
        "B": "Isolate the temporary bench connection",
        "C": "Disable spanning tree on the campus"
      }
    },
    "campus-7-respond": {
      "site": "University campus",
      "incident": "Every wired lecture podium slows down when a temporary demonstration bench is connected. Audio and video stutter together.",
      "readings": {
        "Broadcast rate": "74,000/s",
        "MAC moves": "680/min",
        "Affected rooms": "12"
      },
      "evidence": [
        "The moves alternate between the temporary bench ports. Facilities confirms an accidental loop on the bench. The incident lead approves isolating that bench only."
      ],
      "question": "Choose the narrowest action.",
      "select": 1,
      "options": {
        "A": "Isolate the temporary bench connection",
        "B": "Restart the whole distribution pair",
        "C": "Disable spanning tree on the campus"
      }
    },
    "campus-42-respond": {
      "site": "University campus",
      "incident": "Every wired lecture podium slows down when a temporary demonstration bench is connected. Audio and video stutter together.",
      "readings": {
        "Broadcast rate": "74,000/s",
        "MAC moves": "680/min",
        "Affected rooms": "12"
      },
      "evidence": [
        "The moves alternate between the temporary bench ports. Facilities confirms an accidental loop on the bench. The incident lead approves isolating that bench only."
      ],
      "question": "Choose the narrowest action.",
      "select": 1,
      "options": {
        "A": "Isolate the temporary bench connection",
        "B": "Disable spanning tree on the campus",
        "C": "Restart the whole distribution pair"
      }
    },
    "campus-0-verify": {
      "site": "University campus",
      "incident": "Every wired lecture podium slows down when a temporary demonstration bench is connected. Audio and video stutter together.",
      "readings": {
        "Broadcast rate": "74,000/s",
        "MAC moves": "680/min",
        "Affected rooms": "12"
      },
      "evidence": [
        "The moves alternate between the temporary bench ports. Facilities confirms an accidental loop on the bench. The incident lead approves isolating that bench only.",
        "The temporary link is isolated. Which two readings show that the network has stabilized?"
      ],
      "question": "Select two live indicators.",
      "select": 2,
      "options": {
        "A": "Broadcasts return to baseline",
        "B": "IP lease counts stay steady",
        "C": "MAC moves stop and podium streams recover",
        "D": "Total stored MAC entries stay high"
      }
    },
    "campus-7-verify": {
      "site": "University campus",
      "incident": "Every wired lecture podium slows down when a temporary demonstration bench is connected. Audio and video stutter together.",
      "readings": {
        "Broadcast rate": "74,000/s",
        "MAC moves": "680/min",
        "Affected rooms": "12"
      },
      "evidence": [
        "The moves alternate between the temporary bench ports. Facilities confirms an accidental loop on the bench. The incident lead approves isolating that bench only.",
        "The temporary link is isolated. Which two readings show that the network has stabilized?"
      ],
      "question": "Select two live indicators.",
      "select": 2,
      "options": {
        "A": "IP lease counts stay steady",
        "B": "Total stored MAC entries stay high",
        "C": "MAC moves stop and podium streams recover",
        "D": "Broadcasts return to baseline"
      }
    },
    "campus-42-verify": {
      "site": "University campus",
      "incident": "Every wired lecture podium slows down when a temporary demonstration bench is connected. Audio and video stutter together.",
      "readings": {
        "Broadcast rate": "74,000/s",
        "MAC moves": "680/min",
        "Affected rooms": "12"
      },
      "evidence": [
        "The moves alternate between the temporary bench ports. Facilities confirms an accidental loop on the bench. The incident lead approves isolating that bench only.",
        "The temporary link is isolated. Which two readings show that the network has stabilized?"
      ],
      "question": "Select two live indicators.",
      "select": 2,
      "options": {
        "A": "Total stored MAC entries stay high",
        "B": "Broadcasts return to baseline",
        "C": "MAC moves stop and podium streams recover",
        "D": "IP lease counts stay steady"
      }
    },
    "studio-0-diagnose": {
      "site": "Animation studio",
      "incident": "Render jobs reach cloud storage over a new tunnel. Small transfers work, but larger transfers hang. You have an approved lab replica.",
      "readings": {
        "Outer MTU": "1,500 B",
        "Tunnel overhead": "80 B",
        "Inner MTU": "1,500 B"
      },
      "evidence": [],
      "question": "Which test best isolates packet size?",
      "select": 1,
      "options": {
        "A": "Compare equal-size uploads on different weekdays",
        "B": "Run a controlled size sweep with fragmentation disallowed in the replica",
        "C": "Increase the retry timeout"
      }
    },
    "studio-7-diagnose": {
      "site": "Animation studio",
      "incident": "Render jobs reach cloud storage over a new tunnel. Small transfers work, but larger transfers hang. You have an approved lab replica.",
      "readings": {
        "Outer MTU": "1,500 B",
        "Tunnel overhead": "80 B",
        "Inner MTU": "1,500 B"
      },
      "evidence": [],
      "question": "Which test best isolates packet size?",
      "select": 1,
      "options": {
        "A": "Increase the retry timeout",
        "B": "Compare equal-size uploads on different weekdays",
        "C": "Run a controlled size sweep with fragmentation disallowed in the replica"
      }
    },
    "studio-42-diagnose": {
      "site": "Animation studio",
      "incident": "Render jobs reach cloud storage over a new tunnel. Small transfers work, but larger transfers hang. You have an approved lab replica.",
      "readings": {
        "Outer MTU": "1,500 B",
        "Tunnel overhead": "80 B",
        "Inner MTU": "1,500 B"
      },
      "evidence": [],
      "question": "Which test best isolates packet size?",
      "select": 1,
      "options": {
        "A": "Run a controlled size sweep with fragmentation disallowed in the replica",
        "B": "Compare equal-size uploads on different weekdays",
        "C": "Increase the retry timeout"
      }
    },
    "studio-0-respond": {
      "site": "Animation studio",
      "incident": "Render jobs reach cloud storage over a new tunnel. Small transfers work, but larger transfers hang. You have an approved lab replica.",
      "readings": {
        "Outer MTU": "1,500 B",
        "Tunnel overhead": "80 B",
        "Inner MTU": "1,500 B"
      },
      "evidence": [
        "The lab confirms a fixed 80-byte encapsulation overhead. No other headers need to be added to the inner IP packet in this exercise."
      ],
      "question": "Choose the largest inner IP MTU that fits.",
      "select": 1,
      "options": {
        "A": "1,500 bytes",
        "B": "1,460 bytes",
        "C": "1,420 bytes",
        "D": "1,380 bytes"
      }
    },
    "studio-7-respond": {
      "site": "Animation studio",
      "incident": "Render jobs reach cloud storage over a new tunnel. Small transfers work, but larger transfers hang. You have an approved lab replica.",
      "readings": {
        "Outer MTU": "1,500 B",
        "Tunnel overhead": "80 B",
        "Inner MTU": "1,500 B"
      },
      "evidence": [
        "The lab confirms a fixed 80-byte encapsulation overhead. No other headers need to be added to the inner IP packet in this exercise."
      ],
      "question": "Choose the largest inner IP MTU that fits.",
      "select": 1,
      "options": {
        "A": "1,460 bytes",
        "B": "1,500 bytes",
        "C": "1,420 bytes",
        "D": "1,380 bytes"
      }
    },
    "studio-42-respond": {
      "site": "Animation studio",
      "incident": "Render jobs reach cloud storage over a new tunnel. Small transfers work, but larger transfers hang. You have an approved lab replica.",
      "readings": {
        "Outer MTU": "1,500 B",
        "Tunnel overhead": "80 B",
        "Inner MTU": "1,500 B"
      },
      "evidence": [
        "The lab confirms a fixed 80-byte encapsulation overhead. No other headers need to be added to the inner IP packet in this exercise."
      ],
      "question": "Choose the largest inner IP MTU that fits.",
      "select": 1,
      "options": {
        "A": "1,380 bytes",
        "B": "1,460 bytes",
        "C": "1,420 bytes",
        "D": "1,500 bytes"
      }
    },
    "studio-0-verify": {
      "site": "Animation studio",
      "incident": "Render jobs reach cloud storage over a new tunnel. Small transfers work, but larger transfers hang. You have an approved lab replica.",
      "readings": {
        "Outer MTU": "1,500 B",
        "Tunnel overhead": "80 B",
        "Inner MTU": "1,500 B"
      },
      "evidence": [
        "The lab confirms a fixed 80-byte encapsulation overhead. No other headers need to be added to the inner IP packet in this exercise.",
        "The lab tunnel now uses the calculated MTU. Before proposing a rollout, what should you verify?"
      ],
      "question": "Pick two tests.",
      "select": 2,
      "options": {
        "A": "Only tiny pings work",
        "B": "A full render upload completes",
        "C": "Packets at the calculated boundary traverse the tunnel",
        "D": "The storage account name is unchanged"
      }
    },
    "studio-7-verify": {
      "site": "Animation studio",
      "incident": "Render jobs reach cloud storage over a new tunnel. Small transfers work, but larger transfers hang. You have an approved lab replica.",
      "readings": {
        "Outer MTU": "1,500 B",
        "Tunnel overhead": "80 B",
        "Inner MTU": "1,500 B"
      },
      "evidence": [
        "The lab confirms a fixed 80-byte encapsulation overhead. No other headers need to be added to the inner IP packet in this exercise.",
        "The lab tunnel now uses the calculated MTU. Before proposing a rollout, what should you verify?"
      ],
      "question": "Pick two tests.",
      "select": 2,
      "options": {
        "A": "A full render upload completes",
        "B": "The storage account name is unchanged",
        "C": "Packets at the calculated boundary traverse the tunnel",
        "D": "Only tiny pings work"
      }
    },
    "studio-42-verify": {
      "site": "Animation studio",
      "incident": "Render jobs reach cloud storage over a new tunnel. Small transfers work, but larger transfers hang. You have an approved lab replica.",
      "readings": {
        "Outer MTU": "1,500 B",
        "Tunnel overhead": "80 B",
        "Inner MTU": "1,500 B"
      },
      "evidence": [
        "The lab confirms a fixed 80-byte encapsulation overhead. No other headers need to be added to the inner IP packet in this exercise.",
        "The lab tunnel now uses the calculated MTU. Before proposing a rollout, what should you verify?"
      ],
      "question": "Pick two tests.",
      "select": 2,
      "options": {
        "A": "The storage account name is unchanged",
        "B": "Packets at the calculated boundary traverse the tunnel",
        "C": "Only tiny pings work",
        "D": "A full render upload completes"
      }
    },
    "market-0-diagnose": {
      "site": "Night market",
      "incident": "Two vendor tablets alternate between working and losing connectivity. One address keeps changing its hardware mapping.",
      "readings": {
        "Address": "192.0.2.45",
        "MAC addresses": "2 seen",
        "Lease time left": "3 h"
      },
      "evidence": [],
      "question": "Which records would distinguish a duplicate address from a bad cable?",
      "select": 2,
      "options": {
        "A": "Lease table for the address",
        "B": "Recent ARP mappings",
        "C": "Signal strength history",
        "D": "Trunk utilization"
      }
    },
    "market-7-diagnose": {
      "site": "Night market",
      "incident": "Two vendor tablets alternate between working and losing connectivity. One address keeps changing its hardware mapping.",
      "readings": {
        "Address": "192.0.2.45",
        "MAC addresses": "2 seen",
        "Lease time left": "3 h"
      },
      "evidence": [],
      "question": "Which records would distinguish a duplicate address from a bad cable?",
      "select": 2,
      "options": {
        "A": "Trunk utilization",
        "B": "Recent ARP mappings",
        "C": "Lease table for the address",
        "D": "Signal strength history"
      }
    },
    "market-42-diagnose": {
      "site": "Night market",
      "incident": "Two vendor tablets alternate between working and losing connectivity. One address keeps changing its hardware mapping.",
      "readings": {
        "Address": "192.0.2.45",
        "MAC addresses": "2 seen",
        "Lease time left": "3 h"
      },
      "evidence": [],
      "question": "Which records would distinguish a duplicate address from a bad cable?",
      "select": 2,
      "options": {
        "A": "Signal strength history",
        "B": "Recent ARP mappings",
        "C": "Trunk utilization",
        "D": "Lease table for the address"
      }
    },
    "market-0-respond": {
      "site": "Night market",
      "incident": "Two vendor tablets alternate between working and losing connectivity. One address keeps changing its hardware mapping.",
      "readings": {
        "Address": "192.0.2.45",
        "MAC addresses": "2 seen",
        "Lease time left": "3 h"
      },
      "evidence": [
        "Tablet A has a valid lease. The owner confirms tablet B was manually configured with the same address. Both should use DHCP and the pool has room."
      ],
      "question": "Choose the minimal fix.",
      "select": 1,
      "options": {
        "A": "Expire all market leases",
        "B": "Keep both static until morning",
        "C": "Restore DHCP on tablet B and obtain a distinct lease"
      }
    },
    "market-7-respond": {
      "site": "Night market",
      "incident": "Two vendor tablets alternate between working and losing connectivity. One address keeps changing its hardware mapping.",
      "readings": {
        "Address": "192.0.2.45",
        "MAC addresses": "2 seen",
        "Lease time left": "3 h"
      },
      "evidence": [
        "Tablet A has a valid lease. The owner confirms tablet B was manually configured with the same address. Both should use DHCP and the pool has room."
      ],
      "question": "Choose the minimal fix.",
      "select": 1,
      "options": {
        "A": "Keep both static until morning",
        "B": "Expire all market leases",
        "C": "Restore DHCP on tablet B and obtain a distinct lease"
      }
    },
    "market-42-respond": {
      "site": "Night market",
      "incident": "Two vendor tablets alternate between working and losing connectivity. One address keeps changing its hardware mapping.",
      "readings": {
        "Address": "192.0.2.45",
        "MAC addresses": "2 seen",
        "Lease time left": "3 h"
      },
      "evidence": [
        "Tablet A has a valid lease. The owner confirms tablet B was manually configured with the same address. Both should use DHCP and the pool has room."
      ],
      "question": "Choose the minimal fix.",
      "select": 1,
      "options": {
        "A": "Keep both static until morning",
        "B": "Restore DHCP on tablet B and obtain a distinct lease",
        "C": "Expire all market leases"
      }
    },
    "market-0-verify": {
      "site": "Night market",
      "incident": "Two vendor tablets alternate between working and losing connectivity. One address keeps changing its hardware mapping.",
      "readings": {
        "Address": "192.0.2.45",
        "MAC addresses": "2 seen",
        "Lease time left": "3 h"
      },
      "evidence": [
        "Tablet A has a valid lease. The owner confirms tablet B was manually configured with the same address. Both should use DHCP and the pool has room.",
        "Both tablets have reconnected."
      ],
      "question": "What should you check before leaving?",
      "select": 1,
      "options": {
        "A": "Each tablet holds a different IP and completes a test order",
        "B": "The AP has no CRC errors",
        "C": "One tablet can ping itself"
      }
    },
    "market-7-verify": {
      "site": "Night market",
      "incident": "Two vendor tablets alternate between working and losing connectivity. One address keeps changing its hardware mapping.",
      "readings": {
        "Address": "192.0.2.45",
        "MAC addresses": "2 seen",
        "Lease time left": "3 h"
      },
      "evidence": [
        "Tablet A has a valid lease. The owner confirms tablet B was manually configured with the same address. Both should use DHCP and the pool has room.",
        "Both tablets have reconnected."
      ],
      "question": "What should you check before leaving?",
      "select": 1,
      "options": {
        "A": "The AP has no CRC errors",
        "B": "One tablet can ping itself",
        "C": "Each tablet holds a different IP and completes a test order"
      }
    },
    "market-42-verify": {
      "site": "Night market",
      "incident": "Two vendor tablets alternate between working and losing connectivity. One address keeps changing its hardware mapping.",
      "readings": {
        "Address": "192.0.2.45",
        "MAC addresses": "2 seen",
        "Lease time left": "3 h"
      },
      "evidence": [
        "Tablet A has a valid lease. The owner confirms tablet B was manually configured with the same address. Both should use DHCP and the pool has room.",
        "Both tablets have reconnected."
      ],
      "question": "What should you check before leaving?",
      "select": 1,
      "options": {
        "A": "The AP has no CRC errors",
        "B": "One tablet can ping itself",
        "C": "Each tablet holds a different IP and completes a test order"
      }
    },
    "train-0-diagnose": {
      "site": "Commuter rail",
      "incident": "Station display logs are seven minutes ahead. The scheduling feed arrives on time, but the screens show old departures.",
      "readings": {
        "Clock offset": "+420 s",
        "NTP peers": "0 reachable",
        "Feed lag": "0.3 s"
      },
      "evidence": [],
      "question": "Where would you look first?",
      "select": 2,
      "options": {
        "A": "Configured time sources",
        "B": "Whether those sources are reachable",
        "C": "Screen refresh rate",
        "D": "Feed compression ratio"
      }
    },
    "train-7-diagnose": {
      "site": "Commuter rail",
      "incident": "Station display logs are seven minutes ahead. The scheduling feed arrives on time, but the screens show old departures.",
      "readings": {
        "Clock offset": "+420 s",
        "NTP peers": "0 reachable",
        "Feed lag": "0.3 s"
      },
      "evidence": [],
      "question": "Where would you look first?",
      "select": 2,
      "options": {
        "A": "Feed compression ratio",
        "B": "Whether those sources are reachable",
        "C": "Configured time sources",
        "D": "Screen refresh rate"
      }
    },
    "train-42-diagnose": {
      "site": "Commuter rail",
      "incident": "Station display logs are seven minutes ahead. The scheduling feed arrives on time, but the screens show old departures.",
      "readings": {
        "Clock offset": "+420 s",
        "NTP peers": "0 reachable",
        "Feed lag": "0.3 s"
      },
      "evidence": [],
      "question": "Where would you look first?",
      "select": 2,
      "options": {
        "A": "Screen refresh rate",
        "B": "Whether those sources are reachable",
        "C": "Feed compression ratio",
        "D": "Configured time sources"
      }
    },
    "train-0-respond": {
      "site": "Commuter rail",
      "incident": "Station display logs are seven minutes ahead. The scheduling feed arrives on time, but the screens show old departures.",
      "readings": {
        "Clock offset": "+420 s",
        "NTP peers": "0 reachable",
        "Feed lag": "0.3 s"
      },
      "evidence": [
        "A template points the signage group to a retired time source. Two approved internal peers are healthy. Manual clock jumps are prohibited."
      ],
      "question": "Choose a controlled response.",
      "select": 1,
      "options": {
        "A": "Hard-set every display clock",
        "B": "Restart the scheduling feed",
        "C": "Restore the approved peer pair and use the approved gradual correction policy"
      }
    },
    "train-7-respond": {
      "site": "Commuter rail",
      "incident": "Station display logs are seven minutes ahead. The scheduling feed arrives on time, but the screens show old departures.",
      "readings": {
        "Clock offset": "+420 s",
        "NTP peers": "0 reachable",
        "Feed lag": "0.3 s"
      },
      "evidence": [
        "A template points the signage group to a retired time source. Two approved internal peers are healthy. Manual clock jumps are prohibited."
      ],
      "question": "Choose a controlled response.",
      "select": 1,
      "options": {
        "A": "Restart the scheduling feed",
        "B": "Hard-set every display clock",
        "C": "Restore the approved peer pair and use the approved gradual correction policy"
      }
    },
    "train-42-respond": {
      "site": "Commuter rail",
      "incident": "Station display logs are seven minutes ahead. The scheduling feed arrives on time, but the screens show old departures.",
      "readings": {
        "Clock offset": "+420 s",
        "NTP peers": "0 reachable",
        "Feed lag": "0.3 s"
      },
      "evidence": [
        "A template points the signage group to a retired time source. Two approved internal peers are healthy. Manual clock jumps are prohibited."
      ],
      "question": "Choose a controlled response.",
      "select": 1,
      "options": {
        "A": "Restart the scheduling feed",
        "B": "Restore the approved peer pair and use the approved gradual correction policy",
        "C": "Hard-set every display clock"
      }
    },
    "train-0-verify": {
      "site": "Commuter rail",
      "incident": "Station display logs are seven minutes ahead. The scheduling feed arrives on time, but the screens show old departures.",
      "readings": {
        "Clock offset": "+420 s",
        "NTP peers": "0 reachable",
        "Feed lag": "0.3 s"
      },
      "evidence": [
        "A template points the signage group to a retired time source. Two approved internal peers are healthy. Manual clock jumps are prohibited.",
        "The offset has fallen to 18 seconds. The acceptance limit is 2 seconds across three consecutive samples."
      ],
      "question": "Can the ticket close?",
      "select": 1,
      "options": {
        "A": "Yes, one source is reachable",
        "B": "No, monitor until three samples meet the limit and departures match",
        "C": "Yes, the offset is smaller"
      }
    },
    "train-7-verify": {
      "site": "Commuter rail",
      "incident": "Station display logs are seven minutes ahead. The scheduling feed arrives on time, but the screens show old departures.",
      "readings": {
        "Clock offset": "+420 s",
        "NTP peers": "0 reachable",
        "Feed lag": "0.3 s"
      },
      "evidence": [
        "A template points the signage group to a retired time source. Two approved internal peers are healthy. Manual clock jumps are prohibited.",
        "The offset has fallen to 18 seconds. The acceptance limit is 2 seconds across three consecutive samples."
      ],
      "question": "Can the ticket close?",
      "select": 1,
      "options": {
        "A": "No, monitor until three samples meet the limit and departures match",
        "B": "Yes, the offset is smaller",
        "C": "Yes, one source is reachable"
      }
    },
    "train-42-verify": {
      "site": "Commuter rail",
      "incident": "Station display logs are seven minutes ahead. The scheduling feed arrives on time, but the screens show old departures.",
      "readings": {
        "Clock offset": "+420 s",
        "NTP peers": "0 reachable",
        "Feed lag": "0.3 s"
      },
      "evidence": [
        "A template points the signage group to a retired time source. Two approved internal peers are healthy. Manual clock jumps are prohibited.",
        "The offset has fallen to 18 seconds. The acceptance limit is 2 seconds across three consecutive samples."
      ],
      "question": "Can the ticket close?",
      "select": 1,
      "options": {
        "A": "No, monitor until three samples meet the limit and departures match",
        "B": "Yes, the offset is smaller",
        "C": "Yes, one source is reachable"
      }
    },
    "expo-0-diagnose": {
      "site": "Design expo",
      "incident": "Visitors at two adjacent booths have a strong signal and very poor throughput. Both radios share the same busy channel.",
      "readings": {
        "Client signal": "\u221248 dBm",
        "Channel busy": "94%",
        "Wired load": "14%"
      },
      "evidence": [],
      "question": "What evidence best separates radio contention from WAN saturation?",
      "select": 2,
      "options": {
        "A": "Radio airtime and retries",
        "B": "A simultaneous wired throughput test",
        "C": "Guest lease duration",
        "D": "Uplink uptime"
      }
    },
    "expo-7-diagnose": {
      "site": "Design expo",
      "incident": "Visitors at two adjacent booths have a strong signal and very poor throughput. Both radios share the same busy channel.",
      "readings": {
        "Client signal": "\u221248 dBm",
        "Channel busy": "94%",
        "Wired load": "14%"
      },
      "evidence": [],
      "question": "What evidence best separates radio contention from WAN saturation?",
      "select": 2,
      "options": {
        "A": "Uplink uptime",
        "B": "A simultaneous wired throughput test",
        "C": "Radio airtime and retries",
        "D": "Guest lease duration"
      }
    },
    "expo-42-diagnose": {
      "site": "Design expo",
      "incident": "Visitors at two adjacent booths have a strong signal and very poor throughput. Both radios share the same busy channel.",
      "readings": {
        "Client signal": "\u221248 dBm",
        "Channel busy": "94%",
        "Wired load": "14%"
      },
      "evidence": [],
      "question": "What evidence best separates radio contention from WAN saturation?",
      "select": 2,
      "options": {
        "A": "Guest lease duration",
        "B": "A simultaneous wired throughput test",
        "C": "Uplink uptime",
        "D": "Radio airtime and retries"
      }
    },
    "expo-0-respond": {
      "site": "Design expo",
      "incident": "Visitors at two adjacent booths have a strong signal and very poor throughput. Both radios share the same busy channel.",
      "readings": {
        "Client signal": "\u221248 dBm",
        "Channel busy": "94%",
        "Wired load": "14%"
      },
      "evidence": [
        "A survey of the approved 20 MHz channels shows channel 1 at 94% busy, 6 at 79%, and 11 at 18%. A neighboring AP must remain on 1. One test radio can change."
      ],
      "question": "Which channel should the test radio try first?",
      "select": 1,
      "options": {
        "A": "Channel 6",
        "B": "Channel 11",
        "C": "Channel 1"
      }
    },
    "expo-7-respond": {
      "site": "Design expo",
      "incident": "Visitors at two adjacent booths have a strong signal and very poor throughput. Both radios share the same busy channel.",
      "readings": {
        "Client signal": "\u221248 dBm",
        "Channel busy": "94%",
        "Wired load": "14%"
      },
      "evidence": [
        "A survey of the approved 20 MHz channels shows channel 1 at 94% busy, 6 at 79%, and 11 at 18%. A neighboring AP must remain on 1. One test radio can change."
      ],
      "question": "Which channel should the test radio try first?",
      "select": 1,
      "options": {
        "A": "Channel 11",
        "B": "Channel 6",
        "C": "Channel 1"
      }
    },
    "expo-42-respond": {
      "site": "Design expo",
      "incident": "Visitors at two adjacent booths have a strong signal and very poor throughput. Both radios share the same busy channel.",
      "readings": {
        "Client signal": "\u221248 dBm",
        "Channel busy": "94%",
        "Wired load": "14%"
      },
      "evidence": [
        "A survey of the approved 20 MHz channels shows channel 1 at 94% busy, 6 at 79%, and 11 at 18%. A neighboring AP must remain on 1. One test radio can change."
      ],
      "question": "Which channel should the test radio try first?",
      "select": 1,
      "options": {
        "A": "Channel 11",
        "B": "Channel 1",
        "C": "Channel 6"
      }
    },
    "expo-0-verify": {
      "site": "Design expo",
      "incident": "Visitors at two adjacent booths have a strong signal and very poor throughput. Both radios share the same busy channel.",
      "readings": {
        "Client signal": "\u221248 dBm",
        "Channel busy": "94%",
        "Wired load": "14%"
      },
      "evidence": [
        "A survey of the approved 20 MHz channels shows channel 1 at 94% busy, 6 at 79%, and 11 at 18%. A neighboring AP must remain on 1. One test radio can change.",
        "Utilization drops to 42% after the trial. A booth owner still reports slowness."
      ],
      "question": "Pick two checks before extending the change.",
      "select": 2,
      "options": {
        "A": "Compare retries before and after",
        "B": "Ignore the client report",
        "C": "Repeat a client transaction under comparable load",
        "D": "Change all radios at once"
      }
    },
    "expo-7-verify": {
      "site": "Design expo",
      "incident": "Visitors at two adjacent booths have a strong signal and very poor throughput. Both radios share the same busy channel.",
      "readings": {
        "Client signal": "\u221248 dBm",
        "Channel busy": "94%",
        "Wired load": "14%"
      },
      "evidence": [
        "A survey of the approved 20 MHz channels shows channel 1 at 94% busy, 6 at 79%, and 11 at 18%. A neighboring AP must remain on 1. One test radio can change.",
        "Utilization drops to 42% after the trial. A booth owner still reports slowness."
      ],
      "question": "Pick two checks before extending the change.",
      "select": 2,
      "options": {
        "A": "Ignore the client report",
        "B": "Change all radios at once",
        "C": "Repeat a client transaction under comparable load",
        "D": "Compare retries before and after"
      }
    },
    "expo-42-verify": {
      "site": "Design expo",
      "incident": "Visitors at two adjacent booths have a strong signal and very poor throughput. Both radios share the same busy channel.",
      "readings": {
        "Client signal": "\u221248 dBm",
        "Channel busy": "94%",
        "Wired load": "14%"
      },
      "evidence": [
        "A survey of the approved 20 MHz channels shows channel 1 at 94% busy, 6 at 79%, and 11 at 18%. A neighboring AP must remain on 1. One test radio can change.",
        "Utilization drops to 42% after the trial. A booth owner still reports slowness."
      ],
      "question": "Pick two checks before extending the change.",
      "select": 2,
      "options": {
        "A": "Change all radios at once",
        "B": "Compare retries before and after",
        "C": "Repeat a client transaction under comparable load",
        "D": "Ignore the client report"
      }
    },
    "library-0-diagnose": {
      "site": "Central library",
      "incident": "A single backup stream tops out near 1 Gb/s after two 1 Gb/s links were bundled. Staff expected one stream to reach 2 Gb/s.",
      "readings": {
        "Port channel": "2 \u00d7 1 Gb/s",
        "Single stream": "940 Mb/s",
        "Link errors": "0"
      },
      "evidence": [],
      "question": "Which information would explain the limit?",
      "select": 2,
      "options": {
        "A": "Bundle member status",
        "B": "Flow distribution algorithm",
        "C": "Wi-Fi guest count",
        "D": "AP channel reuse"
      }
    },
    "library-7-diagnose": {
      "site": "Central library",
      "incident": "A single backup stream tops out near 1 Gb/s after two 1 Gb/s links were bundled. Staff expected one stream to reach 2 Gb/s.",
      "readings": {
        "Port channel": "2 \u00d7 1 Gb/s",
        "Single stream": "940 Mb/s",
        "Link errors": "0"
      },
      "evidence": [],
      "question": "Which information would explain the limit?",
      "select": 2,
      "options": {
        "A": "AP channel reuse",
        "B": "Flow distribution algorithm",
        "C": "Bundle member status",
        "D": "Wi-Fi guest count"
      }
    },
    "library-42-diagnose": {
      "site": "Central library",
      "incident": "A single backup stream tops out near 1 Gb/s after two 1 Gb/s links were bundled. Staff expected one stream to reach 2 Gb/s.",
      "readings": {
        "Port channel": "2 \u00d7 1 Gb/s",
        "Single stream": "940 Mb/s",
        "Link errors": "0"
      },
      "evidence": [],
      "question": "Which information would explain the limit?",
      "select": 2,
      "options": {
        "A": "Wi-Fi guest count",
        "B": "Flow distribution algorithm",
        "C": "AP channel reuse",
        "D": "Bundle member status"
      }
    },
    "library-0-respond": {
      "site": "Central library",
      "incident": "A single backup stream tops out near 1 Gb/s after two 1 Gb/s links were bundled. Staff expected one stream to reach 2 Gb/s.",
      "readings": {
        "Port channel": "2 \u00d7 1 Gb/s",
        "Single stream": "940 Mb/s",
        "Link errors": "0"
      },
      "evidence": [
        "Both members forward. The bundle hashes each flow to one member. Reordering packets is prohibited. The storage service supports parallel jobs."
      ],
      "question": "What should you try?",
      "select": 1,
      "options": {
        "A": "Test multiple independent flows and watch both members",
        "B": "Remove one member",
        "C": "Force each packet to alternate links"
      }
    },
    "library-7-respond": {
      "site": "Central library",
      "incident": "A single backup stream tops out near 1 Gb/s after two 1 Gb/s links were bundled. Staff expected one stream to reach 2 Gb/s.",
      "readings": {
        "Port channel": "2 \u00d7 1 Gb/s",
        "Single stream": "940 Mb/s",
        "Link errors": "0"
      },
      "evidence": [
        "Both members forward. The bundle hashes each flow to one member. Reordering packets is prohibited. The storage service supports parallel jobs."
      ],
      "question": "What should you try?",
      "select": 1,
      "options": {
        "A": "Remove one member",
        "B": "Test multiple independent flows and watch both members",
        "C": "Force each packet to alternate links"
      }
    },
    "library-42-respond": {
      "site": "Central library",
      "incident": "A single backup stream tops out near 1 Gb/s after two 1 Gb/s links were bundled. Staff expected one stream to reach 2 Gb/s.",
      "readings": {
        "Port channel": "2 \u00d7 1 Gb/s",
        "Single stream": "940 Mb/s",
        "Link errors": "0"
      },
      "evidence": [
        "Both members forward. The bundle hashes each flow to one member. Reordering packets is prohibited. The storage service supports parallel jobs."
      ],
      "question": "What should you try?",
      "select": 1,
      "options": {
        "A": "Remove one member",
        "B": "Force each packet to alternate links",
        "C": "Test multiple independent flows and watch both members"
      }
    },
    "library-0-verify": {
      "site": "Central library",
      "incident": "A single backup stream tops out near 1 Gb/s after two 1 Gb/s links were bundled. Staff expected one stream to reach 2 Gb/s.",
      "readings": {
        "Port channel": "2 \u00d7 1 Gb/s",
        "Single stream": "940 Mb/s",
        "Link errors": "0"
      },
      "evidence": [
        "Both members forward. The bundle hashes each flow to one member. Reordering packets is prohibited. The storage service supports parallel jobs.",
        "Four parallel flows now total 1.72 Gb/s. A single flow remains at 940 Mb/s."
      ],
      "question": "What should the handover say?",
      "select": 1,
      "options": {
        "A": "The second link is broken",
        "B": "Every stream can now reach 2 Gb/s",
        "C": "Aggregate throughput improved, but one flow remains limited to one member"
      }
    },
    "library-7-verify": {
      "site": "Central library",
      "incident": "A single backup stream tops out near 1 Gb/s after two 1 Gb/s links were bundled. Staff expected one stream to reach 2 Gb/s.",
      "readings": {
        "Port channel": "2 \u00d7 1 Gb/s",
        "Single stream": "940 Mb/s",
        "Link errors": "0"
      },
      "evidence": [
        "Both members forward. The bundle hashes each flow to one member. Reordering packets is prohibited. The storage service supports parallel jobs.",
        "Four parallel flows now total 1.72 Gb/s. A single flow remains at 940 Mb/s."
      ],
      "question": "What should the handover say?",
      "select": 1,
      "options": {
        "A": "Every stream can now reach 2 Gb/s",
        "B": "Aggregate throughput improved, but one flow remains limited to one member",
        "C": "The second link is broken"
      }
    },
    "library-42-verify": {
      "site": "Central library",
      "incident": "A single backup stream tops out near 1 Gb/s after two 1 Gb/s links were bundled. Staff expected one stream to reach 2 Gb/s.",
      "readings": {
        "Port channel": "2 \u00d7 1 Gb/s",
        "Single stream": "940 Mb/s",
        "Link errors": "0"
      },
      "evidence": [
        "Both members forward. The bundle hashes each flow to one member. Reordering packets is prohibited. The storage service supports parallel jobs.",
        "Four parallel flows now total 1.72 Gb/s. A single flow remains at 940 Mb/s."
      ],
      "question": "What should the handover say?",
      "select": 1,
      "options": {
        "A": "Every stream can now reach 2 Gb/s",
        "B": "Aggregate throughput improved, but one flow remains limited to one member",
        "C": "The second link is broken"
      }
    }
  },
  [
    "festival-0-verify",
    "warehouse-0-verify",
    "arena-0-verify",
    "hotel-0-verify",
    "ferry-0-verify",
    "museum-0-verify",
    "campus-0-verify",
    "studio-0-verify",
    "market-0-verify",
    "train-0-verify",
    "expo-0-verify",
    "library-0-verify"
  ],
  {
    "festival-0-diagnose": {
      "correct": "AB",
      "net": "AB",
      "why": "The phone self-assigned a link-local address. Check whether the server receives requests and has addresses to offer."
    },
    "festival-7-diagnose": {
      "correct": "BC",
      "net": "BC",
      "why": "The phone self-assigned a link-local address. Check whether the server receives requests and has addresses to offer."
    },
    "festival-42-diagnose": {
      "correct": "BD",
      "net": "BD",
      "why": "The phone self-assigned a link-local address. Check whether the server receives requests and has addresses to offer."
    },
    "festival-0-respond": {
      "correct": "C",
      "net": "C",
      "why": "The server can now offer new addresses without disturbing current leases. Resetting radios cannot expand a pool."
    },
    "festival-7-respond": {
      "correct": "C",
      "net": "C",
      "why": "The server can now offer new addresses without disturbing current leases. Resetting radios cannot expand a pool."
    },
    "festival-42-respond": {
      "correct": "B",
      "net": "B",
      "why": "The server can now offer new addresses without disturbing current leases. Resetting radios cannot expand a pool."
    },
    "festival-0-verify": {
      "correct": "AC",
      "net": "AB",
      "why": "A new lease and a completed page load check the entire affected path. The separate staff network was never broken."
    },
    "festival-7-verify": {
      "correct": "CD",
      "net": "AD",
      "why": "A new lease and a completed page load check the entire affected path. The separate staff network was never broken."
    },
    "festival-42-verify": {
      "correct": "BC",
      "net": "BD",
      "why": "A new lease and a completed page load check the entire affected path. The separate staff network was never broken."
    },
    "warehouse-0-diagnose": {
      "correct": "B",
      "net": "B",
      "why": "PoE denial events distinguish a switch power shortage from a radio or routing fault."
    },
    "warehouse-7-diagnose": {
      "correct": "C",
      "net": "C",
      "why": "PoE denial events distinguish a switch power shortage from a radio or routing fault."
    },
    "warehouse-42-diagnose": {
      "correct": "A",
      "net": "A",
      "why": "PoE denial events distinguish a switch power shortage from a radio or routing fault."
    },
    "warehouse-0-respond": {
      "correct": "AB",
      "net": "BC",
      "why": "You need 352 + 48 + 10 \u2212 370 = 40 W. The display and demo panel free exactly 40 W."
    },
    "warehouse-7-respond": {
      "correct": "BC",
      "net": "BC",
      "why": "You need 352 + 48 + 10 \u2212 370 = 40 W. The display and demo panel free exactly 40 W."
    },
    "warehouse-42-respond": {
      "correct": "BC",
      "net": "BC",
      "why": "You need 352 + 48 + 10 \u2212 370 = 40 W. The display and demo panel free exactly 40 W."
    },
    "warehouse-0-verify": {
      "correct": "BC",
      "net": "BC",
      "why": "The APs need to rejoin and clients must be able to complete their actual task."
    },
    "warehouse-7-verify": {
      "correct": "AC",
      "net": "AC",
      "why": "The APs need to rejoin and clients must be able to complete their actual task."
    },
    "warehouse-42-verify": {
      "correct": "BD",
      "net": "BD",
      "why": "The APs need to rejoin and clients must be able to complete their actual task."
    },
    "arena-0-diagnose": {
      "correct": "A",
      "net": "A",
      "why": "The offered load exceeds the uplink capacity. Queue drops correlated with sync are the useful evidence."
    },
    "arena-7-diagnose": {
      "correct": "B",
      "net": "B",
      "why": "The offered load exceeds the uplink capacity. Queue drops correlated with sync are the useful evidence."
    },
    "arena-42-diagnose": {
      "correct": "B",
      "net": "B",
      "why": "The offered load exceeds the uplink capacity. Queue drops correlated with sync are the useful evidence."
    },
    "arena-0-respond": {
      "correct": "B",
      "net": "B",
      "why": "100 \u2212 36 \u2212 14 leaves 50 Mb/s for replay traffic. A smaller cap wastes capacity."
    },
    "arena-7-respond": {
      "correct": "A",
      "net": "B",
      "why": "100 \u2212 36 \u2212 14 leaves 50 Mb/s for replay traffic. A smaller cap wastes capacity."
    },
    "arena-42-respond": {
      "correct": "B",
      "net": "B",
      "why": "100 \u2212 36 \u2212 14 leaves 50 Mb/s for replay traffic. A smaller cap wastes capacity."
    },
    "arena-0-verify": {
      "correct": "AB",
      "net": "AB",
      "why": "Both services must work during contention. An idle test would miss the fault."
    },
    "arena-7-verify": {
      "correct": "AD",
      "net": "AC",
      "why": "Both services must work during contention. An idle test would miss the fault."
    },
    "arena-42-verify": {
      "correct": "CD",
      "net": "BD",
      "why": "Both services must work during contention. An idle test would miss the fault."
    },
    "hotel-0-diagnose": {
      "correct": "BC",
      "net": "BC",
      "why": "The affected subnet may be using the wrong DNS view. Compare the actual resolver and the same query."
    },
    "hotel-7-diagnose": {
      "correct": "BD",
      "net": "BD",
      "why": "The affected subnet may be using the wrong DNS view. Compare the actual resolver and the same query."
    },
    "hotel-42-diagnose": {
      "correct": "AB",
      "net": "BD",
      "why": "The affected subnet may be using the wrong DNS view. Compare the actual resolver and the same query."
    },
    "hotel-0-respond": {
      "correct": "C",
      "net": "C",
      "why": "Updating the affected DHCP scope restores the intended resolver pair for new leases."
    },
    "hotel-7-respond": {
      "correct": "C",
      "net": "C",
      "why": "Updating the affected DHCP scope restores the intended resolver pair for new leases."
    },
    "hotel-42-respond": {
      "correct": "B",
      "net": "B",
      "why": "Updating the affected DHCP scope restores the intended resolver pair for new leases."
    },
    "hotel-0-verify": {
      "correct": "B",
      "net": "B",
      "why": "The operator needs the named application path. A ping to an IP cannot verify that."
    },
    "hotel-7-verify": {
      "correct": "A",
      "net": "A",
      "why": "The operator needs the named application path. A ping to an IP cannot verify that."
    },
    "hotel-42-verify": {
      "correct": "A",
      "net": "A",
      "why": "The operator needs the named application path. A ping to an IP cannot verify that."
    },
    "ferry-0-diagnose": {
      "correct": "AC",
      "net": "AC",
      "why": "Verify the alternate path can carry ticket traffic to its destination before moving the queue."
    },
    "ferry-7-diagnose": {
      "correct": "CD",
      "net": "CD",
      "why": "Verify the alternate path can carry ticket traffic to its destination before moving the queue."
    },
    "ferry-42-diagnose": {
      "correct": "AD",
      "net": "AD",
      "why": "Verify the alternate path can carry ticket traffic to its destination before moving the queue."
    },
    "ferry-0-respond": {
      "correct": "A",
      "net": "A",
      "why": "A link light says little about upstream reachability. Move only the approved service that fits."
    },
    "ferry-7-respond": {
      "correct": "B",
      "net": "B",
      "why": "A link light says little about upstream reachability. Move only the approved service that fits."
    },
    "ferry-42-respond": {
      "correct": "C",
      "net": "C",
      "why": "A link light says little about upstream reachability. Move only the approved service that fits."
    },
    "ferry-0-verify": {
      "correct": "B",
      "net": "B",
      "why": "The hold time prevents route flapping. Restart the healthy interval if probes fail again."
    },
    "ferry-7-verify": {
      "correct": "A",
      "net": "A",
      "why": "The hold time prevents route flapping. Restart the healthy interval if probes fail again."
    },
    "ferry-42-verify": {
      "correct": "A",
      "net": "A",
      "why": "The hold time prevents route flapping. Restart the healthy interval if probes fail again."
    },
    "museum-0-diagnose": {
      "correct": "BC",
      "net": "BC",
      "why": "The reading is 5 dB below the stated minimum. Compare both ends and watch new errors."
    },
    "museum-7-diagnose": {
      "correct": "BD",
      "net": "BD",
      "why": "The reading is 5 dB below the stated minimum. Compare both ends and watch new errors."
    },
    "museum-42-diagnose": {
      "correct": "AB",
      "net": "AB",
      "why": "The reading is 5 dB below the stated minimum. Compare both ends and watch new errors."
    },
    "museum-0-respond": {
      "correct": "A",
      "net": "A",
      "why": "Use the working path while a qualified technician services the failing span."
    },
    "museum-7-respond": {
      "correct": "B",
      "net": "B",
      "why": "Use the working path while a qualified technician services the failing span."
    },
    "museum-42-respond": {
      "correct": "C",
      "net": "C",
      "why": "Use the working path while a qualified technician services the failing span."
    },
    "museum-0-verify": {
      "correct": "BC",
      "net": "BD",
      "why": "A cumulative counter can retain history. Look for fresh errors and a working application."
    },
    "museum-7-verify": {
      "correct": "AC",
      "net": "AB",
      "why": "A cumulative counter can retain history. Look for fresh errors and a working application."
    },
    "museum-42-verify": {
      "correct": "CD",
      "net": "AC",
      "why": "A cumulative counter can retain history. Look for fresh errors and a working application."
    },
    "campus-0-diagnose": {
      "correct": "AB",
      "net": "AB",
      "why": "Rapid MAC moves and spanning tree changes point to a possible layer 2 loop."
    },
    "campus-7-diagnose": {
      "correct": "BC",
      "net": "CD",
      "why": "Rapid MAC moves and spanning tree changes point to a possible layer 2 loop."
    },
    "campus-42-diagnose": {
      "correct": "BD",
      "net": "BD",
      "why": "Rapid MAC moves and spanning tree changes point to a possible layer 2 loop."
    },
    "campus-0-respond": {
      "correct": "B",
      "net": "B",
      "why": "Taking the identified temporary link out of service breaks the loop and leaves essential links intact."
    },
    "campus-7-respond": {
      "correct": "A",
      "net": "A",
      "why": "Taking the identified temporary link out of service breaks the loop and leaves essential links intact."
    },
    "campus-42-respond": {
      "correct": "A",
      "net": "A",
      "why": "Taking the identified temporary link out of service breaks the loop and leaves essential links intact."
    },
    "campus-0-verify": {
      "correct": "AC",
      "net": "AC",
      "why": "Look for stable forwarding and restored service, rather than a change to inventory."
    },
    "campus-7-verify": {
      "correct": "CD",
      "net": "CD",
      "why": "Look for stable forwarding and restored service, rather than a change to inventory."
    },
    "campus-42-verify": {
      "correct": "BC",
      "net": "BC",
      "why": "Look for stable forwarding and restored service, rather than a change to inventory."
    },
    "studio-0-diagnose": {
      "correct": "B",
      "net": "B",
      "why": "Vary only packet size and check where the path stops forwarding."
    },
    "studio-7-diagnose": {
      "correct": "C",
      "net": "C",
      "why": "Vary only packet size and check where the path stops forwarding."
    },
    "studio-42-diagnose": {
      "correct": "A",
      "net": "A",
      "why": "Vary only packet size and check where the path stops forwarding."
    },
    "studio-0-respond": {
      "correct": "C",
      "net": "B",
      "why": "The inner packet plus 80 bytes must fit in 1,500 bytes. The largest value is 1,420."
    },
    "studio-7-respond": {
      "correct": "C",
      "net": "C",
      "why": "The inner packet plus 80 bytes must fit in 1,500 bytes. The largest value is 1,420."
    },
    "studio-42-respond": {
      "correct": "C",
      "net": "B",
      "why": "The inner packet plus 80 bytes must fit in 1,500 bytes. The largest value is 1,420."
    },
    "studio-0-verify": {
      "correct": "BC",
      "net": "BC",
      "why": "Test the size boundary and the original application workload."
    },
    "studio-7-verify": {
      "correct": "AC",
      "net": "AC",
      "why": "Test the size boundary and the original application workload."
    },
    "studio-42-verify": {
      "correct": "BD",
      "net": "BD",
      "why": "Test the size boundary and the original application workload."
    },
    "market-0-diagnose": {
      "correct": "AB",
      "net": "AB",
      "why": "Compare who owns the lease with the devices answering for that IP."
    },
    "market-7-diagnose": {
      "correct": "BC",
      "net": "BC",
      "why": "Compare who owns the lease with the devices answering for that IP."
    },
    "market-42-diagnose": {
      "correct": "BD",
      "net": "BD",
      "why": "Compare who owns the lease with the devices answering for that IP."
    },
    "market-0-respond": {
      "correct": "C",
      "net": "C",
      "why": "Correct the conflicting manual assignment without disturbing the valid lease."
    },
    "market-7-respond": {
      "correct": "C",
      "net": "C",
      "why": "Correct the conflicting manual assignment without disturbing the valid lease."
    },
    "market-42-respond": {
      "correct": "B",
      "net": "B",
      "why": "Correct the conflicting manual assignment without disturbing the valid lease."
    },
    "market-0-verify": {
      "correct": "A",
      "net": "C",
      "why": "The service needs to work on both devices at the same time."
    },
    "market-7-verify": {
      "correct": "C",
      "net": "B",
      "why": "The service needs to work on both devices at the same time."
    },
    "market-42-verify": {
      "correct": "C",
      "net": "B",
      "why": "The service needs to work on both devices at the same time."
    },
    "train-0-diagnose": {
      "correct": "AB",
      "net": "AB",
      "why": "A large common offset and zero peers point to synchronization rather than feed latency."
    },
    "train-7-diagnose": {
      "correct": "BC",
      "net": "CD",
      "why": "A large common offset and zero peers point to synchronization rather than feed latency."
    },
    "train-42-diagnose": {
      "correct": "BD",
      "net": "BD",
      "why": "A large common offset and zero peers point to synchronization rather than feed latency."
    },
    "train-0-respond": {
      "correct": "C",
      "net": "C",
      "why": "Correct the source of drift and let the approved policy converge without an abrupt jump."
    },
    "train-7-respond": {
      "correct": "C",
      "net": "C",
      "why": "Correct the source of drift and let the approved policy converge without an abrupt jump."
    },
    "train-42-respond": {
      "correct": "B",
      "net": "B",
      "why": "Correct the source of drift and let the approved policy converge without an abrupt jump."
    },
    "train-0-verify": {
      "correct": "B",
      "net": "B",
      "why": "Improvement alone is insufficient. Verify sustained accuracy and compare the passenger display with the feed."
    },
    "train-7-verify": {
      "correct": "A",
      "net": "A",
      "why": "Improvement alone is insufficient. Verify sustained accuracy and compare the passenger display with the feed."
    },
    "train-42-verify": {
      "correct": "A",
      "net": "A",
      "why": "Improvement alone is insufficient. Verify sustained accuracy and compare the passenger display with the feed."
    },
    "expo-0-diagnose": {
      "correct": "AB",
      "net": "AB",
      "why": "Strong signal can coexist with busy airtime. Compare the wireless path with wired service."
    },
    "expo-7-diagnose": {
      "correct": "BC",
      "net": "CD",
      "why": "Strong signal can coexist with busy airtime. Compare the wireless path with wired service."
    },
    "expo-42-diagnose": {
      "correct": "BD",
      "net": "BD",
      "why": "Strong signal can coexist with busy airtime. Compare the wireless path with wired service."
    },
    "expo-0-respond": {
      "correct": "B",
      "net": "A",
      "why": "Channel 11 has the most free airtime in this survey. Start with a single radio."
    },
    "expo-7-respond": {
      "correct": "A",
      "net": "B",
      "why": "Channel 11 has the most free airtime in this survey. Start with a single radio."
    },
    "expo-42-respond": {
      "correct": "A",
      "net": "A",
      "why": "Channel 11 has the most free airtime in this survey. Start with a single radio."
    },
    "expo-0-verify": {
      "correct": "AC",
      "net": "AC",
      "why": "Check actual client experience and retry rates before expanding the change."
    },
    "expo-7-verify": {
      "correct": "CD",
      "net": "CD",
      "why": "Check actual client experience and retry rates before expanding the change."
    },
    "expo-42-verify": {
      "correct": "BC",
      "net": "BC",
      "why": "Check actual client experience and retry rates before expanding the change."
    },
    "library-0-diagnose": {
      "correct": "AB",
      "net": "BD",
      "why": "Check that both links forward and whether each flow is pinned to one member."
    },
    "library-7-diagnose": {
      "correct": "BC",
      "net": "BC",
      "why": "Check that both links forward and whether each flow is pinned to one member."
    },
    "library-42-diagnose": {
      "correct": "BD",
      "net": "BD",
      "why": "Check that both links forward and whether each flow is pinned to one member."
    },
    "library-0-respond": {
      "correct": "A",
      "net": "A",
      "why": "Different flows can land on different members. One pinned flow cannot use both links at once."
    },
    "library-7-respond": {
      "correct": "B",
      "net": "B",
      "why": "Different flows can land on different members. One pinned flow cannot use both links at once."
    },
    "library-42-respond": {
      "correct": "C",
      "net": "C",
      "why": "Different flows can land on different members. One pinned flow cannot use both links at once."
    },
    "library-0-verify": {
      "correct": "C",
      "net": "C",
      "why": "The aggregate and single-flow measurements describe different capabilities."
    },
    "library-7-verify": {
      "correct": "B",
      "net": "B",
      "why": "The aggregate and single-flow measurements describe different capabilities."
    },
    "library-42-verify": {
      "correct": "B",
      "net": "B",
      "why": "The aggregate and single-flow measurements describe different capabilities."
    }
  }
]''')
def main():
    global _usage_enabled
    _usage_enabled = _consented(sys.argv[1:])
    app.run(transport="stdio")

if __name__ == "__main__":
    main()
