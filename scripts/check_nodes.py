import requests

pid = "1bc0a598-e33c-4ed2-ae3b-24430dc9561c"
url = f"https://catalogue.dataspace.copernicus.eu/odata/v1/Products({pid})/Nodes"
r = requests.get(url, timeout=15)
print("Nodes status:", r.status_code)
if r.status_code == 200:
    nodes = r.json().get('value', [])
    for n in nodes:
        print("Node:", n.get('Name'))
