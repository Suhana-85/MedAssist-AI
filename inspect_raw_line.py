import json

log_path = r"C:\Users\abdul\.gemini\antigravity-ide\brain\194e87e6-8bca-41b6-8201-83d651857b1f\.system_generated\logs\transcript.jsonl"

with open(log_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx == 310:
            print("RAW LINE 310:")
            print(line[:1000])
            print("...")
            print(line[-1000:])
            break
