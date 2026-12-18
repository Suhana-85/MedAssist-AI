import json

log_path = r"C:\Users\abdul\.gemini\antigravity-ide\brain\194e87e6-8bca-41b6-8201-83d651857b1f\.system_generated\logs\transcript.jsonl"

with open(log_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        try:
            data = json.loads(line)
            tool_calls = data.get("tool_calls", [])
            for tc in tool_calls:
                name = tc.get("name")
                args = tc.get("args", {})
                target = args.get("TargetFile", "")
                if "main.js" in target or "recommender.html" in target:
                    print(f"Step {idx} | Tool: {name} | Target: {target}")
                    if name in ("replace_file_content", "multi_replace_file_content"):
                        print(f"  StartLine: {args.get('StartLine')} | EndLine: {args.get('EndLine')}")
                        print(f"  TargetContent snippet: {args.get('TargetContent', '')[:150]}")
                        print(f"  ReplacementContent snippet: {args.get('ReplacementContent', '')[:150]}")
                    elif name == "write_to_file":
                        print(f"  Overwrite: {args.get('Overwrite')}")
                        print(f"  CodeContent length: {len(args.get('CodeContent', ''))}")
                    print("-" * 50)
        except Exception as e:
            pass
