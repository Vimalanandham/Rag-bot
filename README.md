<<<<<<< HEAD
# Medical RAG Bot

A medical retrieval-augmented generation (RAG) app that uses Gemini embeddings and ChromaDB to answer questions from markdown documents.

## Structure

- `src/medical_rag_bot/` — application package
- `app.py` — Flask web app entrypoint
- `files/` — markdown knowledge documents used by the bot
- `tests/` — regression tests
- `chroma_db/` — local ChromaDB persistent storage
- `notebooks/` — notebook content

## Usage

1. Ensure `GEMINI_API_KEY` is set in `.env`
2. Activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate
   ```
3. Run the app:
   ```powershell
   .\.venv\Scripts\python app.py
   ```
4. Open `http://127.0.0.1:5000`

## Notes

- Keep markdown docs in `files/`
- The app will index documents automatically
- Use `tests/` to validate the document loader
=======
# Rag-bot
>>>>>>> 2a857c2e86e60c07614fbf98e9a523e6d2381e4c
