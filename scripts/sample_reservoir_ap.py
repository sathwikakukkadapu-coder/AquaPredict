import requests
import io
import pandas as pd

url = "https://nwdp.nwic.gov.in/dataset/e2dc7dae-f0b5-46ed-a7c4-1edd0a73064c/resource/be847b75-154e-4cc8-b4ff-f56ad8735644/download/reservior_storage_manual_daily_andhra_pradesh_sw_ap_1970_2025.csv"

print("Checking header and first 100 rows of reservoir storage...")
r = requests.get(url, stream=True, timeout=20)
lines = []
for line in r.iter_lines():
    if len(lines) >= 100:
        break
    if line:
        lines.append(line.decode('utf-8', errors='ignore'))

print("\n--- Header & First 10 lines ---")
for l in lines[:10]:
    print(l)

# Let's parse into a DataFrame sample
sample_text = "\n".join(lines)
df_sample = pd.read_csv(io.StringIO(sample_text))
print("\nParsed Sample Columns:", list(df_sample.columns))
print("Sample head:")
print(df_sample.head(3))
