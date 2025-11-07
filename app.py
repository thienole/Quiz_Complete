from flask import Flask, render_template, jsonify, request
import json
import random
import os

app = Flask(__name__)

# --- Đọc dữ liệu câu hỏi từ file JSON ---
def load_questions():
    data_file = os.path.join(os.path.dirname(__file__), "data.json")
    try:
        with open(data_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print("⚠️ Lỗi khi đọc data.json:", e)
        return []

questions = load_questions()

# --- Hàm chuyển đổi ký hiệu sub/sup cho các công thức (nếu không hiển thị được LaTeX) ---
def convert_sub_sup(text):
    if not isinstance(text, str):
        return text
    text = (
        text.replace("₀", "<sub>0</sub>").replace("₁", "<sub>1</sub>").replace("₂", "<sub>2</sub>")
        .replace("₃", "<sub>3</sub>").replace("₄", "<sub>4</sub>").replace("₅", "<sub>5</sub>")
        .replace("₆", "<sub>6</sub>").replace("₇", "<sub>7</sub>").replace("₈", "<sub>8</sub>").replace("₉", "<sub>9</sub>")
    )
    text = (
        text.replace("⁺", "<sup>+</sup>").replace("⁻", "<sup>−</sup>")
        .replace("²", "<sup>2</sup>").replace("³", "<sup>3</sup>")
    )
    return text

# --- API: Lấy danh sách câu hỏi ---
@app.route("/api/questions")
def get_questions():
    shuffle = request.args.get("shuffle", "true").lower() == "true"

    # Nếu shuffle=true → trộn ngẫu nhiên
    selected = random.sample(questions, len(questions)) if shuffle else questions

    processed = []
    for q in selected:
        q_copy = q.copy()
        q_copy["question"] = convert_sub_sup(q_copy["question"])
        if "options" in q_copy:
            for k, v in q_copy["options"].items():
                q_copy["options"][k] = convert_sub_sup(v)
        processed.append(q_copy)

    return jsonify(processed)

# --- Trang chính ---
@app.route("/")
def index():
    return render_template("index.html")

# --- Chạy server ---
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
