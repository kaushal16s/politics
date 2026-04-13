import json

with open("tn_complete.json") as f:
    raw = json.load(f)

cleaned = []

for item in raw:
    constituency = item["constituency"].lower()

    candidates = sorted(
        item["candidates"],
        key=lambda x: x["votes"],
        reverse=True
    )

    if len(candidates) < 2:
        continue

    winner = candidates[0]
    runner = candidates[1]

    cleaned.append({
        "constituency": constituency.replace("constituency", "").strip(),
        "year": 2021,
        "candidates": candidates[:5],
        "winner": winner["name"],
        "winner_votes": winner["votes"],
        "runner_up": runner["name"],
        "runner_votes": runner["votes"],
        "margin": winner["votes"] - runner["votes"]
    })

with open("tn_clean.json", "w") as f:
    json.dump(cleaned, f, indent=2)

print("✅ Clean dataset ready")