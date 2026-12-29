# Created with AI
import json
import pandas as pd

# --- CONFIGURATION ---
ODS_FILENAME = "waste_callender_mersch_2026.ods"  # Change this to your actual .ods filename
OUTPUT_HTML = "index.html"

WASTE_COLUMNS = ["waste", "biomass", "glas", "paper", "valorlux", "bulky_waste"]

# 1. Read the raw sheet and locate the "date" header row
raw_df = pd.read_excel(ODS_FILENAME, engine="odf", header=None)

header_row_idx = None
for idx, row in raw_df.head(10).iterrows():
  row_values = [str(val).strip().lower() for val in row.values]
  if "date" in row_values:
    header_row_idx = idx
    break

if header_row_idx is None:
  raise SystemExit("Could not find 'date' column in the first 10 rows.")

# 2. Load the data starting at the detected header row
df = pd.read_excel(ODS_FILENAME, engine="odf", header=header_row_idx)
df.columns = [str(col).strip().lower() for col in df.columns]

# Format date column as YYYY-MM-DD and drop invalid/empty rows
df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
df = df.dropna(subset=["date"])

# 3. Map each date to its waste type
schedule = {}

for _, row in df.iterrows():
  date_str = row["date"]
  for col in WASTE_COLUMNS:
    if col in df.columns and pd.notna(row[col]):
      if str(row[col]).strip() in ["1", "1.0"]:
        schedule[date_str] = col
        break

# 4. Sort chronologically and format as compact JSON (no extra spaces)
sorted_schedule = dict(sorted(schedule.items()))
json_output = json.dumps(sorted_schedule, separators=(",", ":"))

# 5. Write the raw JSON directly to index.html so the browser displays it cleanly
with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
  f.write(json_output)

print(
    f"Done! Generated {OUTPUT_HTML} with {len(sorted_schedule)} entries."
)
