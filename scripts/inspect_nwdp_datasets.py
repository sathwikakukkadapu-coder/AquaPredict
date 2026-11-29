import requests
import json
import os

BASE_URL = "https://nwdp.nwic.gov.in/api/3/action"

datasets_to_check = [
    "rainfall-daily-imd",
    "ground-water-level-manual-quarterly-telangana-gw-department",
    "district-boundary",
    "reservoir-storage"
]

print("=== Querying NWDP Portal (CKAN API) ===")

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

results = {}

for ds in datasets_to_check:
    print(f"\nChecking dataset: {ds}")
    try:
        url = f"{BASE_URL}/package_show?id={ds}"
        resp = requests.get(url, headers=headers, timeout=15)
        print(f"Status Code: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            if data.get("success"):
                pkg = data.get("result", {})
                title = pkg.get("title")
                resources = pkg.get("resources", [])
                print(f"  Title: {title}")
                print(f"  Total Resources: {len(resources)}")
                res_info = []
                for r in resources:
                    name = r.get("name")
                    fmt = r.get("format")
                    res_url = r.get("url")
                    res_id = r.get("id")
                    print(f"    - [{fmt}] {name} -> {res_url} (ID: {res_id})")
                    res_info.append({
                        "name": name,
                        "format": fmt,
                        "url": res_url,
                        "id": res_id
                    })
                results[ds] = {
                    "success": True,
                    "title": title,
                    "resources": res_info
                }
            else:
                print(f"  CKAN returned success=False: {data.get('error')}")
                results[ds] = {"success": False, "error": str(data.get("error"))}
        else:
            print(f"  HTTP error {resp.status_code}")
            results[ds] = {"success": False, "status_code": resp.status_code}
    except Exception as e:
        print(f"  Exception: {e}")
        results[ds] = {"success": False, "error": str(e)}

# Also search for rainfall and groundwater
print("\n=== Searching for related packages ===")
for q in ["rainfall", "ground water telangana", "reservoir"]:
    try:
        url = f"{BASE_URL}/package_search?q={q}&rows=5"
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("success"):
                packages = data.get("result", {}).get("results", [])
                print(f"Query '{q}': found {data.get('result', {}).get('count')} datasets:")
                for p in packages:
                    print(f"  - {p.get('name')}: {p.get('title')}")
    except Exception as e:
        print(f"Search error for {q}: {e}")

os.makedirs("AquaPredict/data/metadata", exist_ok=True)
with open("AquaPredict/data/metadata/nwdp_package_info.json", "w") as f:
    json.dump(results, f, indent=2)

print("\nWrote metadata to AquaPredict/data/metadata/nwdp_package_info.json")
