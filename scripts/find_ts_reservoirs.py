import json

print("Searching for Telangana reservoirs by PIC prefix or reservoir name...")
found = []
with open("AquaPredict/data/raw/reservoir_locations.geojson", "r", encoding="utf-8") as f:
    for line in f:
        if '"properties"' in line:
            # check names
            lower_l = line.lower()
            if any(k in lower_l for k in ["singur", "himayat", "osman sagar", "sriram sagar", "nizam sagar", "manair", "kaddam", "nagarjuna", "srisailam"]):
                try:
                    feat = json.loads(line.strip().rstrip(','))
                    props = feat.get("properties", {})
                    found.append(props)
                    print(f"Matched: {props.get('res_name')} | PIC: {props.get('PIC')} | Basin: {props.get('basin')} | Area: {props.get('area')} sq km")
                except Exception as e:
                    pass

print(f"\nTotal key Telangana reservoirs found: {len(found)}")
with open("AquaPredict/data/metadata/telangana_found_reservoirs.json", "w") as out_f:
    json.dump(found, out_f, indent=2)
