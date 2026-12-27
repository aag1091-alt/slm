"""Publish only public NetConfig ticket choices, with explicit --submit."""
import argparse
import json
import re
import urllib.request

URL = "https://script.google.com/macros/s/AKfycbyc7ajzbPSUsRLH83rwmiFx1HiiB3HCs0paXsG8_2zdrVzr2C_i5_lAEbStNZnqZMDT/exec"
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="JSON object mapping ticket IDs to letters")
    parser.add_argument("--track", choices=["quick","full","daily","duel"], default="quick")
    parser.add_argument("--kind", choices=["human","agent"], default="agent")
    parser.add_argument("--submit", action="store_true", help="Send choices to Google Apps Script for public group totals")
    args = parser.parse_args()
    with open(args.file,encoding="utf-8-sig") as src:
        data = json.loads(src.read(100001))
    if not isinstance(data,dict) or len(data)!={"quick":12,"full":108,"daily":3,"duel":12}[args.track]:
        parser.error("Wrong answer count for this track")
    choices = {}
    for k,v in data.items():
        if not re.fullmatch(r"(festival|warehouse|arena|hotel|ferry|museum|campus|studio|market|train|expo|library)-(0|7|42)-(diagnose|respond|verify)",k):
            parser.error("Unexpected key. Supply only the ticket answers.")
        if not isinstance(v,str) or not re.fullmatch(r"[A-D](?:,? *[A-D])?",v.upper()):
            parser.error("Use A, AC or A,C format")
        choices[k] = v.upper().replace(",","").replace(" ","")
    if not args.submit:
        print("Local format check passed. Add --submit to publish a score. Nothing sent.")
        return
    body = json.dumps(dict(v=1,kind=args.kind,track=args.track,answers=choices)).encode()
    request = urllib.request.Request(URL, data=body,headers={"Content-Type":"text/plain"})
    try:
        with urllib.request.urlopen(request,timeout=25) as response:
            reply = json.load(response)
    except (OSError,ValueError):
        parser.error("Receipt unconfirmed. Check the community board before retrying.")
    print(json.dumps(reply))
    if not reply.get("ok"):
        raise SystemExit(1)
if __name__=="__main__":
    main()
