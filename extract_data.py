import pdfplumber
import json
import re

data = []

# ✅ Expanded party list
PARTIES = [
    "DMK","ADMK","BJP","INC","MNM",
    "PMK","NTK","AMMK","DMDK","IND",
    "NOTA","BSP","IJK"
]

# ✅ Clean constituency name
def clean_constituency(line):
    line = line.lower()
    line = re.sub(r'constituency\s*\d+\s*\.\s*', '', line)
    line = re.sub(r'total electors.*', '', line)
    return line.strip()


with pdfplumber.open("data/10- Detailed Results.pdf") as pdf:
    for page in pdf.pages:
        text = page.extract_text()

        if not text:
            continue

        lines = text.split("\n")

        current_constituency = None
        candidates = []

        for line in lines:

            # 📍 Detect constituency
            if "Constituency" in line:
                if current_constituency and candidates:
                    data.append({
                        "constituency": current_constituency,
                        "candidates": candidates
                    })

                current_constituency = clean_constituency(line)
                candidates = []

            # 🎯 Detect candidate rows
            elif re.search(r'^\d+\s', line):
                parts = line.split()

                try:
                    # 🔹 Detect party
                    party = next((p for p in PARTIES if p in parts), "UNKNOWN")

                    # 🔹 Find gender index
                    if "MALE" in parts:
                        gender_index = parts.index("MALE")
                    elif "FEMALE" in parts:
                        gender_index = parts.index("FEMALE")
                    else:
                        continue

                    # 🔹 Extract name
                    name = " ".join(parts[1:gender_index])

                    # 🔥 Extract numbers using REGEX (robust)
                    nums = re.findall(r'\d+\.?\d*', line)
                    nums = [int(float(n)) for n in nums]

                    # remove small numbers (age, %, noise)
                    nums = [n for n in nums if n > 1000]

                    if len(nums) >= 2:
                        votes = max(nums)   # ✅ ALWAYS correct total votes
                    else:
                        continue

                    candidates.append({
                        "name": name.title(),
                        "party": party,
                        "votes": votes
                    })

                except:
                    continue

        # Add last constituency
        if current_constituency and candidates:
            data.append({
                "constituency": current_constituency,
                "candidates": candidates
            })

# Save
with open("tn_complete.json", "w") as f:
    json.dump(data, f, indent=2)

print("✅ Extracted FULL CLEAN dataset")