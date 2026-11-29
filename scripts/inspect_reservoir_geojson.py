import json

print("Inspecting reservoir_locations.geojson for Telangana reservoirs...")
with open("AquaPredict/data/raw/reservoir_locations.geojson", "r", encoding="utf-8") as f:
    data = json.load(f)

features = data.get("features", [])
print(f"Total Reservoirs in India: {len(features)}")

ts_reservoirs = []
for f in features:
    props = f.get("properties", {})
    state_str = str(props.get("State", props.get("STATE", props.get("state_name", "")))).lower()
    if "telangana" in state_str:
        ts_reservoirs.append(props)

print(f"Total Reservoirs located in Telangana: {len(ts_reservoirs)}")
for r in ts_reservoirs[:20]:
    name = r.get("Name", r.get("name", r.get("RESERVOIR_", r.get("STATION_NA", ""))))
    district = r.get("District", r.get("district", ""))
    capacity = r.get("GROSS_STOR", r.get("Gross_Capacity", r.get("capacity", "N/A")))
    print(f"  - {name} (District: {district}, Capacity: {capacity})")

# Save Telangana reservoir metadata
with open("AquaPredict/data/metadata/telangana_reservoirs_meta.json", "w") as f_out:
    json.dump(ts_reservoirs, f_out, indent=2)
print("Saved Telangana reservoir metadata to AquaPredict/data/metadata/telangana_reservoirs_meta.json")
