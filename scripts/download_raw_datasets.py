import os
import requests
import time

RAW_DIR = "AquaPredict/data/raw"
os.makedirs(RAW_DIR, exist_ok=True)

DOWNLOADS = [
    {
        "id": "rainfall",
        "url": "https://nwdp.nwic.gov.in/dataset/9380580f-9bf0-4708-9773-0cea3cbc595a/resource/8752174f-1d17-4aaf-8058-2eb396f50157/download/rainfall_districtwise_daily_imd.csv",
        "dest": os.path.join(RAW_DIR, "rainfall_districtwise_daily_imd.csv")
    },
    {
        "id": "gw_1991_2020",
        "url": "https://nwdp.nwic.gov.in/dataset/10cce234-b474-4870-aa37-42169296442b/resource/b6df164e-e86c-43a1-837f-bd94f846b694/download/gwl_manual_quarterly_telangana-gw_ts_1991_2020.csv",
        "dest": os.path.join(RAW_DIR, "groundwater_1991_2020.csv")
    },
    {
        "id": "gw_2021_2025",
        "url": "https://nwdp.nwic.gov.in/dataset/10cce234-b474-4870-aa37-42169296442b/resource/1290f7be-81f7-4d21-88f6-c608c8800b57/download/gwl_manual_quarterly_telangana_gw_ts_2021_2025.csv",
        "dest": os.path.join(RAW_DIR, "groundwater_2021_2025.csv")
    },
    {
        "id": "district_boundary",
        "url": "https://nwdp.nwic.gov.in/dataset/6c1af675-1dec-4927-882c-c1ba9d73f76b/resource/8d9aa2e9-9806-4f26-a4ac-48ba21e9b96d/download/district_nwic_geojson.zip",
        "dest": os.path.join(RAW_DIR, "district_nwic_geojson.zip")
    },
    {
        "id": "reservoir_locations",
        "url": "https://nwdp.nwic.gov.in/dataset/f098645e-950f-40fe-b100-fd2cc95b7dbc/resource/1790dd33-0e07-49d0-bc52-ca222d30543e/download/reservoir.geojson",
        "dest": os.path.join(RAW_DIR, "reservoir_locations.geojson")
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print("=== Checking file sizes (HEAD requests) ===")
for item in DOWNLOADS:
    try:
        r = requests.head(item["url"], headers=headers, timeout=15, allow_redirects=True)
        size_bytes = int(r.headers.get("Content-Length", 0))
        size_mb = size_bytes / (1024 * 1024)
        print(f"[{item['id']}] {item['url'].split('/')[-1]} -> Status: {r.status_code}, Size: {size_mb:.2f} MB")
    except Exception as e:
        print(f"[{item['id']}] HEAD error: {e}")

print("\n=== Commencing Controlled Downloads ===")
for item in DOWNLOADS:
    dest_path = item["dest"]
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 1024:
        print(f"[{item['id']}] File already exists ({os.path.getsize(dest_path)/(1024*1024):.2f} MB). Skipping download.")
        continue

    print(f"[{item['id']}] Downloading from {item['url']} ...")
    start_t = time.time()
    try:
        r = requests.get(item["url"], headers=headers, stream=True, timeout=60)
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
            print(f"\n  Done: {final_mb:.2f} MB downloaded in {elapsed:.1f}s -> {dest_path}")
        else:
            print(f"  Download failed with HTTP status {r.status_code}")
    except Exception as e:
        print(f"  Download exception: {e}")
