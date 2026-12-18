import json

log_path = r"C:\Users\abdul\.gemini\antigravity-ide\brain\194e87e6-8bca-41b6-8201-83d651857b1f\.system_generated\logs\transcript.jsonl"

with open(log_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 74:
            data = json.loads(line)
            print("Keys:", list(data.keys()))
            for k, v in data.items():
                if isinstance(v, (str, list, dict)):
                    val_str = str(v)
                    print(f"  {k} (type: {type(v)}): len={len(val_str)}")
                    if k != "content" and len(val_str) < 500:
                        print(f"    value: {v}")
