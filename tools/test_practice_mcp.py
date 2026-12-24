"""Integration test with an actual local stdio client, no model or API key."""
import asyncio,json,sys
from pathlib import Path
from datetime import date,timedelta
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    key=json.loads(Path("challenge/scoring.json").read_text())
    args=sys.argv[1:] or [sys.executable,"mcp/netconfig.py"]
    async with stdio_client(StdioServerParameters(command=args[0],args=args[1:])) as (reader,writer):
        async with ClientSession(reader,writer) as session:
            await session.initialize()
            print([tool.name for tool in (await session.list_tools()).tools])
            async def call(name,**values):
                r=await session.call_tool(name,values)
                assert not r.isError,r.content[0].text
                return json.loads(r.content[0].text)
            assert len((await call("local_models"))["models"])==4
            for track,count in [("quick",9),("full",86)]:
                answers={}
                for offset in range(0,12 if count==9 else 108,12):
                    data=await call("practice_questions",track=track,offset=offset)
                    answers.update({k:key[k]["net"] for k in data["questions"]})
                score=await call("score_answers",track=track,answers=answers)
                assert score["correct"]==score["netconfig_4b"]==count
                print(track,count)
            seen=set()
            for n in range(36):
                day=str(date(2026,12,24)-timedelta(days=n))
                answers={}
                for step in ("diagnose","respond","verify"):
                    q=await call("daily_incident",step=step,day=day)
                    assert "correct" not in q["ticket"]
                    seen.add(q["id"])
                    answers[q["id"]]=key[q["id"]]["correct"]
                assert (await call("score_answers",day=day,answers=answers))["correct"]==3
            assert len(seen)==108
            print("36 daily puzzles OK")
if __name__=="__main__":
    asyncio.run(main())
