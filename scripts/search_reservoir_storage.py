import requests

resp = requests.get('https://nwdp.nwic.gov.in/api/3/action/package_search?q=reservoir+storage&rows=20', timeout=15)
if resp.status_code == 200:
    results = resp.json().get('result', {}).get('results', [])
    print(f"Found {len(results)} datasets for 'reservoir storage':")
    for r in results:
        print(f"- {r.get('name')}: {r.get('title')}")
        for res in r.get('resources', []):
            print(f"    * [{res.get('format')}] {res.get('name')} -> {res.get('url')}")
