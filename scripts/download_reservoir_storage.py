import os
import requests
import time

url = "https://nwdp.nwic.gov.in/dataset/e2dc7dae-f0b5-46ed-a7c4-1edd0a73064c/resource/be847b75-154e-4cc8-b4ff-f56ad8735644/download/reservior_storage_manual_daily_andhra_pradesh_sw_ap_1970_2025.csv"
dest_path = "AquaPredict/data/raw/reservoir_storage.csv"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Downloading reservoir storage dataset from {url} ...")
start_t = time.time()
r = requests.get(url, headers=headers, stream=True, timeout=120)
if r.status_code == 200:
    with open(dest_path, "wb") as f:
        downloaded = 0
        for chunk in r.iter_content(chunk_size=1024*1024):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                print(f"  ... {downloaded/(1024*1024):.1f} MB", end="\r")
    elapsed = time.time() - start_t
    final_mb = os.path.getsize(dest_path) / (1024 * 1024)
    print(f"\nSaved {final_mb:.2f} MB to {dest_path} in {elapsed:.1f}s")
else:
    print(f"Failed with status: {r.status_code}")
