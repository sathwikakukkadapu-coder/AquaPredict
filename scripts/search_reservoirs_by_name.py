import requests

for q in ["Singur", "Nizam", "Sriram Sagar", "Himayat Sagar", "Osman", "Nagarjuna", "Manair"]:
    resp = requests.get(f'https://nwdp.nwic.gov.in/api/3/action/package_search?q={q}&rows=5', timeout=15)
    if resp.status_code == 200:
        results = resp.json().get('result', {}).get('results', [])
        if results:
            print(f"Query '{q}': found {len(results)} datasets:")
            for r in results:
                print(f"  - {r.get('name')}: {r.get('title')}")
                for res in r.get('resources', [])[:2]:
                    print(f"      * [{res.get('format')}] {res.get('name')} -> {res.get('url')}")
