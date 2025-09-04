import os
# Set the environment variable to prevent the OMP error
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

from werkzeug.utils import secure_filename
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
import process
import vector_store
import google.generativeai as genai
from PIL import Image
import base64
import io

app = Flask(__name__)
CORS(app) 
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# --- Configure Gemini API ---
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file.")
genai.configure(api_key=GEMINI_API_KEY)
# Corrected model name: from 'gemini-pro-vision' to 'gemini-1.5-flash'
model = genai.GenerativeModel('gemini-1.5-flash')

UPLOAD_FOLDER = 'Input'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

vector_store_instance = None
image_data_store_instance = None

@app.route('/upload-pdf', methods=["POST"])
def upload_pdf():
    global vector_store_instance, image_data_store_instance
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        try:
            print(f"Processing file: {filename}")
            all_docs, all_embeddings, image_data_store = process.process_pdf(pdf_path=filepath)
            vector_store_instance = vector_store.initialize_vector_store(all_docs, all_embeddings)
            image_data_store_instance = image_data_store
            print("File processed successfully. Vector store is ready.")
            return jsonify({"status":"ready","message": "Document processed and ready for queries."}), 200
        
        except Exception as e:
            print(f"Error processing file: {e}")
            return jsonify({"status":"error","message": str(e)}), 500

@app.route('/query', methods=['POST'])
def handle_query():
    if vector_store_instance is None:
        return jsonify({"error": "Document not yet processed. Please upload a PDF first."}), 400

    data = request.json
    query = data.get("query")
    if not query:
        return jsonify({"error": "No query provided"}), 400

    try:
        response = create_gemini_multimodal_rag_pipeline(query, vector_store_instance, image_data_store_instance)
        return jsonify({"response": response}), 200
    except Exception as e:
        return jsonify({"error": f"Error during query processing: {e}"}), 500

def create_gemini_multimodal_rag_pipeline(query, vector_store_instance, image_data_store):
    context_docs = vector_store.retrieve_multimodal(query, vector_store=vector_store_instance)
    prompt_parts = [f"Question: {query}\n\nContext:\n"]
    text_docs = [doc for doc in context_docs if doc.metadata.get("type") == "text"]
    if text_docs:
        text_context = "\n\n".join([
            f"[Page {doc.metadata['page']}]: {doc.page_content}"
            for doc in text_docs
        ])
        prompt_parts.append(f"Text excerpts: \n{text_context}\n")
    image_docs = [doc for doc in context_docs if doc.metadata.get("type") == "image"]
    for doc in image_docs:
        image_id = doc.metadata.get("image_id")
        if image_id and image_id in image_data_store:
            base64_image = image_data_store[image_id]
            image_bytes = base64.b64decode(base64_image)
            pil_image = Image.open(io.BytesIO(image_bytes))
            prompt_parts.append(pil_image)
    prompt_parts.append("\nInstructions: \nPlease answer the question using the provided context.")

    response = model.generate_content(prompt_parts)
    print(f"\nRetrieved {len(context_docs)} documents.")
    for doc in context_docs:
        doc_type = doc.metadata.get("type", "unknown")
        page = doc.metadata.get("page", "?")
        if doc_type == "text":
            preview = doc.page_content[:100] + "..." if len(doc.page_content) > 100 else doc.page_content
            print(f" - Text from page {page}: {preview}")
        else:
            print(f" - Image from page {page}")
        print("\n")

    return response.text

if __name__ == "__main__":
    app.run(debug=True)