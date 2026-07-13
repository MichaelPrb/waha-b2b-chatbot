import os
import requests # Pastikan library ini ada (pip install requests)
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.document_loaders import CSVLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. SETUP
load_dotenv()
app = Flask(__name__)
groq_api_key = os.getenv("GROQ_API_KEY")

# TOKEN FONNTE (Dari screenshot Anda)
FONNTE_TOKEN = "qnBUSkSUC2gS2Wx9CdkE"

# --- BAGIAN OTAK AI (TIDAK BERUBAH) ---
print("⚙️ Sedang memuat data stok...")
loader = CSVLoader(file_path="stok.csv", encoding="utf-8")
docs = loader.load()
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = Chroma.from_documents(documents=docs, embedding=embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

llm = ChatGroq(temperature=0.3, model_name="llama-3.1-8b-instant", groq_api_key=groq_api_key)
template = """
Kamu adalah Pak Budi, admin toko listrik.
Data Stok: {context}
Pertanyaan: {question}
Jawab singkat (Max 3 kalimat), logat Medan sopan. Kalau stok habis bilang habis.
"""
prompt = ChatPromptTemplate.from_template(template)
chain = prompt | llm | StrOutputParser()

def tanya_ai(pertanyaan):
    relevant_docs = retriever.invoke(pertanyaan)
    context_text = "\n\n".join([d.page_content for d in relevant_docs])
    return chain.invoke({"context": context_text, "question": pertanyaan})

# --- BAGIAN SERVER BARU (ACTIVE REPLY) ---
@app.route('/', methods=['GET'])
def home():
    return "Server Pak Budi Aktif!"

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    
    # Cek pesan valid
    if not data or not data.get('message') or data.get('device_status'):
        return jsonify({"status": "ignored"}), 200

    sender = data.get('sender') # Nomor HP Pengirim
    message = data.get('message') # Pesan User
    print(f"📩 Chat dari {sender}: {message}")

    # 1. Minta AI Mikir
    try:
        balasan_ai = tanya_ai(message)
        print(f"🤖 AI Menjawab: {balasan_ai}")
    except Exception as e:
        balasan_ai = "Maaf bang, lagi pening awak. Coba tanya lagi nanti."
        print(f"Error AI: {e}")

    # 2. KIRIM BALASAN KE FONNTE (METODE AKTIF)
    # Ini memaksa Fonnte mengirim pesan, tidak peduli settingan response source
    url_fonnte = "https://api.fonnte.com/send"
    headers = {
        "Authorization": FONNTE_TOKEN
    }
    payload = {
        "target": sender,
        "message": balasan_ai
    }
    
    # Tembak ke API Fonnte
    requests.post(url_fonnte, headers=headers, data=payload)

    return jsonify({"status": "sent"}), 200

if __name__ == '__main__':
    app.run(port=5000, debug=True)