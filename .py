import os
import json

# Force writing directly to your exact working directory path
target_dir = "/Users/syedfaizjamal/BLUECODEx/LLM/SIH_Main"
json_path = os.path.join(target_dir, "master_procurement_data.json")
txt_path = os.path.join(target_dir, "master_procurement_humanized.txt")

if os.path.exists(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    with open(txt_path, "w", encoding="utf-8") as f:
        for item in data:
            f.write(f"User: {item['user_query']}\nAssistant: {item['assistant_response']}\n" + "-"*60 + "\n")
        f.flush()
        os.fsync(f.fileno())

    print(f"Successfully wrote {len(data)} records to: {txt_path}")
else:
    print("JSON source data not found in target path.")