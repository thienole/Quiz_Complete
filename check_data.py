import json

try:
    with open("data.json", "r", encoding="utf-8") as f:
        json.load(f)
    print("✅ File hợp lệ!")
except json.JSONDecodeError as e:
    print(f"❌ Lỗi JSON: {e}")
