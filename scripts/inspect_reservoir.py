import requests
import json

resp = requests.get('https://nwdp.nwic.gov.in/api/3/action/package_show?id=reservoir', timeout=15)
if resp.status_code == 200:
    pkg = resp.json().get('result', {})
    print('Title:', pkg.get('title'))
    for r in pkg.get('resources', []):
        print(f"  [{r.get('format')}] {r.get('name')} -> {r.get('url')}")
else:
    print('Status:', resp.status_code)
