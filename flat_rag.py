import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Khởi tạo Client mới theo chuẩn OpenAI v1.0.0+
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def flat_rag_test(query):
    context = ""
    corpus_path = "corpus"
    
    # Đọc toàn bộ dữ liệu thô từ thư mục corpus để làm ngữ cảnh (Context)
    for file_name in ["google_deepmind.txt", "microsoft.txt", "openai.txt"]:
        path = os.path.join(corpus_path, file_name)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                context += f"\n--- Nguồn: {file_name} ---\n"
                context += f.read() + "\n"
    
    # Đây là cách FlatRAG hoạt động: Nhồi trực tiếp text thô vào Prompt
    prompt = f"""Bạn là một trợ lý AI. Hãy dựa vào văn bản cung cấp dưới đây để trả lời câu hỏi. 
    Nếu thông tin không có trong văn bản, hãy nói 'Tôi không biết'.

    VĂN BẢN NGỮ CẢNH:
    {context}

    CÂU HỎI: {query}
    """
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    query = "Mối quan hệ giữa Satya Nadella và Sam Altman thông qua các hoạt động đầu tư là gì?"
    print(f"--- ĐANG CHẠY FLAT-RAG TEST ---")
    result = flat_rag_test(query)
    print(result)