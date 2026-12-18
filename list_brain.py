import os

brain_path = r"C:\Users\abdul\.gemini\antigravity-ide\brain"
print(f"Listing {brain_path}:")
if os.path.exists(brain_path):
    for name in os.listdir(brain_path):
        p = os.path.join(brain_path, name)
        if os.path.isdir(p):
            print(f"  Dir: {name}")
else:
    print("Path does not exist")
