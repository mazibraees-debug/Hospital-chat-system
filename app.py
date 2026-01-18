from flask import Flask, render_template, request, jsonify
import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
from transformers import pipeline

app = Flask(__name__)

# -----------------------
# Load models
# -----------------------
print("Loading embedding model...")
embedder = SentenceTransformer("all-MiniLM-L6-v2")
print("Embedding model loaded.")

print("Loading LLM model (FLAN-T5)...")
llm = pipeline(
    "text2text-generation",
    model="google/flan-t5-small",
    device=-1,  # CPU
    max_length=200
)
print("LLM model loaded.")

# -----------------------
# Load hospital CSV
# -----------------------
print("Loading hospital CSV...")
df = pd.read_csv("data/hospital_docs.csv")
documents = []
for _, row in df.iterrows():
    text = f"Category: {row['Category']}\nPrompt: {row['Prompt']}\nAnswer1: {row['Answer1']}\nAnswer2: {row['Answer2']}"
    documents.append(text)
print(f"Loaded {len(documents)} documents.")

# -----------------------
# FAISS index
# -----------------------
print("Creating FAISS index...")
embeddings = embedder.encode(documents)
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(embeddings)
print("FAISS index ready.")

# -----------------------
# RAG function
# -----------------------
def rag_answer(question):
    if not question.strip():
        return "Please enter a valid question."
    q_vec = embedder.encode([question])
    k = min(3, len(documents))
    _, ids = index.search(q_vec, k=k)
    context = "\n".join([documents[i] for i in ids[0]])

    prompt = f"You are a helpful hospital assistant. Answer the question using ONLY the information below.\n\n{context}\n\nUser question: {question}\nAnswer:"

    try:
        result = llm(prompt, max_length=200)[0]["generated_text"]
    except Exception as e:
        print("LLM error:", e)
        result = "Sorry, I cannot answer right now."
    
    return result if result.strip() else "Sorry, I don't know the answer."

# -----------------------
# Flask routes
# -----------------------
@app.route("/")
def home():
    return render_template("index.html")

# Correct /ask route
@app.route("/ask", methods=["POST"])
def ask():
    if request.is_json:
        data = request.get_json()
        question = data.get("question", "")
    else:
        # fallback if JS doesn't send proper JSON
        question = request.form.get("question", "")
    answer = rag_answer(question)
    return jsonify({"answer": answer})

# -----------------------
# Run app
# -----------------------
if __name__ == "__main__":
    print("Starting Flask server...")
    print("Open your browser and go to http://127.0.0.1:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
