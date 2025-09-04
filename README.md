# Multimodal RAG Document Extractor

A full-stack demo application for Retrieval-Augmented Generation (RAG) with support for both text and images from PDF documents. Powered by Next.js (React), Flask, LangChain, FAISS, and Google Gemini API.

---

## Features

- **PDF Upload & Processing:** Upload PDF documents and extract both text and embedded images.
- **Multimodal Embeddings:** Uses CLIP model to embed text and images for unified retrieval.
- **Semantic Search:** Retrieve relevant text and images from the document using vector similarity.
- **Conversational QA:** Ask questions about the uploaded document; answers are generated using Google Gemini (Gemini 1.5 Flash) with retrieved context.
- **Modern UI:** Built with Next.js and Tailwind CSS for a responsive, user-friendly interface.

---

## Tech Stack

- **Frontend:** Next.js (React), Tailwind CSS, TypeScript
- **Backend:** Flask, LangChain, FAISS, PyMuPDF, Pillow, Transformers, Torch
- **AI Models:** OpenAI CLIP (for embeddings), Google Gemini API (for answer generation)
- **Other:** Python Dotenv, Flask-CORS

---

## Folder Structure

```
frontend/   # Next.js client app
backend/    # Flask API server & document processing
```

---

## Setup Instructions

### 1. Clone the Repository

```sh
git clone <repo-url>
```

### 2. Backend Setup

```sh
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

- Add your Google Gemini API key to `.env`:
  ```
  GEMINI_API_KEY="your-api-key-here"
  ```

- Start the Flask server:
  ```sh
  python main.py
  ```
  The backend runs at `http://127.0.0.1:5000`.

### 3. Frontend Setup

```sh
cd frontend
npm install
npm run dev
```
- The frontend runs at `http://localhost:3000`.

---

## Usage

1. Open [http://localhost:3000](http://localhost:3000) in your browser.
2. Upload a PDF document.
3. Once processed, ask questions about the document (text or images).
4. Answers are generated using retrieved context and Gemini API.

---

## Requirements

- Python 3.10+
- Node.js 18+
- Google Gemini API Key

---

## Notes

- PDF files are stored in `backend/Input/`.
- Only one document is processed at a time (current demo limitation).
- For production, secure your API keys and endpoints.

---

## Acknowledgements

- [Next.js](https://nextjs.org/)
- [LangChain](https://python.langchain.com/)
- [FAISS](https://github.com/facebookresearch/faiss)
- [Google Gemini](https://ai.google.dev/)
- [OpenAI CLIP](https://github.com/openai/CLIP)
