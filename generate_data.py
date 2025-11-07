import re
import json
from docx import Document


# --- Trích phần trắc nghiệm 4 lựa chọn từ file .md ---
def extract_choice_questions(md_file):
    with open(md_file, "r", encoding="utf-8") as f:
        text = f.read()

    # Cắt phần PHẦN II ra (chỉ lấy phần trắc nghiệm)
    text = re.split(r"PHẦN\s*II", text, flags=re.I)[0]

    # Tìm từng câu hỏi (Câu 1 ... đến Câu 114)
    raw_blocks = re.findall(r"(Câu\s*\d+\.?.*?)(?=(?:Câu\s*\d+\.|$))", text, flags=re.S)
    questions = []
    for block in raw_blocks:
        m = re.match(r"Câu\s*(\d+)\.?\s*(.*)", block.strip(), flags=re.S)
        if not m:
            continue
        number = int(m.group(1))
        content = m.group(2).strip()

        # Tách các đáp án A-D (dù có xuống dòng)
        options = {}
        for opt in ["A", "B", "C", "D"]:
            ptn = rf"{opt}\.\s*(.*?)(?=(?:[ABCD]\.|$))"
            match = re.search(ptn, content, flags=re.S)
            if match:
                val = match.group(1).strip().replace("\n", " ")
                options[opt] = val
            else:
                options[opt] = "."

        # Tách phần câu hỏi chính (trước A.)
        question_part = re.split(r"A\.", content, 1)[0].strip()

        questions.append({
            "number": number,
            "question": question_part,
            "options": options,
            "correct": None,
            "type": "choice"
        })

    print(f"✅ Đã trích {len(questions)} câu trắc nghiệm từ file .md")
    return questions


# --- Trích phần câu hỏi Đúng/Sai từ file .md + đáp án từ file Word ---
def extract_true_false_questions(md_file, ans_file, start_index=114):
    with open(md_file, "r", encoding="utf-8") as f:
        full_text = f.read()

    m = re.search(r"PHẦN\s*II(.*)", full_text, flags=re.S | re.I)
    if not m:
        print("⚠️ Không tìm thấy PHẦN II trong file .md.")
        return []
    part2 = m.group(1)

    # Tách từng câu Đ/S (Câu 1, Câu 2,...)
    blocks = re.findall(r"(Câu\s*\d+.*?)(?=(?:Câu\s*\d+|$))", part2, flags=re.S)
    tf_list = []
    counter = start_index

    # --- Đọc đáp án Đ/S từ file Word ---
    ans_doc = Document(ans_file)
    ans_text = " ".join(p.text for p in ans_doc.paragraphs)
    ans_pairs = dict(re.findall(r"Câu\s*(\d+)\s*[:\.]?\s*([ĐS])", ans_text))
    ans_pairs = {int(k): ("Đúng" if v == "Đ" else "Sai") for k, v in ans_pairs.items()}

    for blk in blocks:
        num_m = re.search(r"Câu\s*(\d+)", blk)
        num = int(num_m.group(1)) if num_m else None

        # tìm các ý a), b), c), d)
        items = re.findall(r"[a-d]\)\s*([^a-d]+)(?=(?:[a-d]\)|$))", blk, flags=re.S)
        if items:
            for txt in items:
                counter += 1
                tf_list.append({
                    "number": counter,
                    "question": txt.strip(),
                    "options": {"Đúng": "Đúng", "Sai": "Sai"},
                    "correct": ans_pairs.get(num, None),
                    "type": "truefalse"
                })
        else:
            # fallback nếu không có a-d
            question = re.sub(r"^Câu\s*\d+[:\.]?\s*", "", blk).strip()
            counter += 1
            tf_list.append({
                "number": counter,
                "question": question,
                "options": {"Đúng": "Đúng", "Sai": "Sai"},
                "correct": ans_pairs.get(num, None),
                "type": "truefalse"
            })

    print(f"✅ Đã trích {len(tf_list)} câu Đúng/Sai.")
    return tf_list


# --- Chạy ---
if __name__ == "__main__":
    choice_part = extract_choice_questions("Hóa.md")
    truefalse_part = extract_true_false_questions("Hóa.md", "Dap_an_Hoa_11.docx")

    all_data = choice_part + truefalse_part

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

    print(f"\n🎉 Hoàn tất! Đã tạo data.json với {len(all_data)} câu hỏi.")
