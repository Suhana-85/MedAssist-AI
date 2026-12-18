import json

log_path = r"C:\Users\abdul\.gemini\antigravity-ide\brain\194e87e6-8bca-41b6-8201-83d651857b1f\.system_generated\logs\transcript.jsonl"

with open(log_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if "write_to_file" in line:
            try:
                data = json.loads(line)
                tool_calls = data.get("tool_calls", [])
                for tc in tool_calls:
                    if tc.get("name") == "write_to_file":
                        args = tc.get("arguments", {})
                        print(f"Index {idx} | TargetFile: {args.get('TargetFile')}")
            except:
                pass
