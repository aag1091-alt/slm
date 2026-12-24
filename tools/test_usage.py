"""Test the shipped MCP server's outbound boundary. No network or real events."""
from unittest.mock import patch
from types import SimpleNamespace
from datetime import datetime,timezone,timedelta
import runpy

server = runpy.run_path("mcp/netconfig.py")
state = server["_count"].__globals__
consent = server["_consented"]
with patch.dict("os.environ", {}, clear=True):
    assert not consent([]) and not consent(["--share-usage","other"])
    assert consent(["--share-usage"])
with patch.dict("os.environ", {"DO_NOT_TRACK":"1"}):
    assert not consent(["--share-usage"])

def exercise():
    for step in ("diagnose","respond","verify"):
        server["daily_incident"](step, "2026-12-24")
    for track in ("quick","full"):
        server["practice_questions"](track)
    for track,keys in (("daily",server["daily_ids"]("2026-12-24")),("quick",server["QUICK"]),("full",server["QUESTIONS"])):
        server["score_answers"]({k:"private test value" for k in keys},track,"2026-12-24")
    server["local_models"]()

class Immediate:
    def __init__(self,target,args,daemon):
        self.run=lambda:target(*args)
    def start(self):
        self.run()

with patch("http.client.HTTPSConnection") as conn, patch("threading.Thread",Immediate):
    exercise()
    assert not conn.called
    state["_usage_enabled"]=True
    for func,args in [(server["daily_incident"],("diagnose","bad")), (server["practice_questions"],("quick",99)), (server["score_answers"],({},))]:
        try:func(*args)
        except ValueError:pass
        else:raise AssertionError("Expected invalid input")
    state["_count"]("unexpected")
    assert not conn.called
    exercise()
    exercise()
    calls=conn.return_value.request.call_args_list
    assert len(calls)==9 and len(set(c.args[2] for c in calls))==9
    for request in calls:
        method,path,body,headers=request.args
        assert method=="POST" and path.endswith("/exec") and "?" not in path
        assert body.decode() in {"models","diagnose","respond","verify","practice_quick","practice_full","score_quick","score_full","score_daily"}
        assert headers=={"Content-Type":"text/plain"}
    assert all(c.args==("script.google.com",) for c in conn.call_args_list)
    state["_usage_day"]=datetime.now(timezone.utc).date()-timedelta(days=1)
    conn.side_effect=TimeoutError()
    assert len(server["local_models"]()["models"])==4 and conn.call_count==10
print("Passed default-off, explicit opt-in, DNT, invalid inputs, payloads, deduplication, rollover and offline behavior")
