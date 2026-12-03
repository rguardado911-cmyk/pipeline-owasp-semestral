import json, sys
total = high = 0
for path in sys.argv[1:]:
    data = json.load(open(path))
    alts = [a for s in data.get("site", []) for a in s.get("alerts", [])]
    h = [a for a in alts if a.get("riskcode") == "3"]
    total += len(alts); high += len(h)
    print(f"{path}: {len(alts)} alertas | High: {len(h)}")
    for a in h:
        print("  -", a.get("name"))
sys.exit(1 if high else 0)
