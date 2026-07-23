import os
from pathlib import Path
from typing import Dict, List, cast

from dotenv import load_dotenv
from google import genai
from google.genai import types
import chromadb
from chromadb.errors import NotFoundError

load_dotenv(dotenv_path=Path(__file__).resolve().parents[2] / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("MODEL", "gemma-4-31b-it")
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")

client = None
if API_KEY:
    client = genai.Client(api_key=API_KEY)


def cfg(**kwargs):
    kwargs.setdefault("max_output_tokens", 2048)
    kwargs.setdefault("temperature", 0.2)
    return types.GenerateContentConfig(**kwargs)


def get_text(response) -> str:
    if getattr(response, "text", None):
        return response.text.strip()
    parts = []
    for cand in getattr(response, "candidates", []) or []:
        if cand.content:
            for part in cand.content.parts:
                if not getattr(part, "thought", False) and getattr(part, "text", None):
                    parts.append(part.text)
    return "".join(parts).strip()


def chunk_overlap(text: str, chunk_size: int = 500, overlap: int = 80) -> List[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return [c for c in chunks if len(c) > 50]


def load_documents_from_folder(folder_path: str) -> Dict[str, str]:
    folder = Path(folder_path)
    if not folder.exists():
        raise FileNotFoundError(f"Knowledge folder not found: {folder}")

    docs = {}
    for file_path in sorted(folder.glob("*.md")):
        docs[file_path.stem] = file_path.read_text(encoding="utf-8")
    return docs


class MedicalRAG:
    def __init__(self, persist_dir: str | None = None):
        self.chroma_client = chromadb.PersistentClient(path=persist_dir) if persist_dir else chromadb.Client()
        self.collection = self._create_or_get_collection()
        self._documents: Dict[str, str] = {}

    def _create_or_get_collection(self):
        try:
            return self.chroma_client.get_or_create_collection(name="medical_rag_bot")
        except NotFoundError:
            return self.chroma_client.create_collection(name="medical_rag_bot")

    def count(self) -> int:
        try:
            return self.collection.count()
        except NotFoundError:
            self.collection = self._create_or_get_collection()
            return 0

    def load_documents(self, folder_path: str) -> Dict[str, str]:
        self._documents = load_documents_from_folder(folder_path)
        return self._documents

    def index_documents(self, corpus: Dict[str, str], chunk_size: int = 500, overlap: int = 80) -> int:
        if self.count() > 0:
            try:
                self.chroma_client.delete_collection("medical_rag_bot")
            except NotFoundError:
                pass
            self.collection = self._create_or_get_collection()

        chunk_id = 0
        for doc_name, text in corpus.items():
            for chunk_text in chunk_overlap(text, chunk_size=chunk_size, overlap=overlap):
                embedding = self.embed(chunk_text)
                self.collection.add(
                    ids=[f"{doc_name}_{chunk_id}"],
                    documents=[chunk_text],
                    embeddings=[embedding],
                    metadatas=[{"source": doc_name}],
                )
                chunk_id += 1
        return chunk_id

    def embed(self, text: str) -> List[float]:
        if client is None:
            raise RuntimeError("Gemini client is unavailable. Set GEMINI_API_KEY in the .env file.")

        result = client.models.embed_content(model=EMBED_MODEL, contents=text)
        embeddings = getattr(result, "embeddings", None)
        if not embeddings:
            raise RuntimeError("Gemini embedding response is missing embeddings.")

        first_embedding = embeddings[0]
        values = getattr(first_embedding, "values", None)
        if values is None:
            raise RuntimeError("Gemini embedding response is missing values.")

        return cast(List[float], values)

    def retrieve(self, question: str, top_k: int = 3) -> List[dict]:
        q_embedding = self.embed(question)
        results = self.collection.query(
            query_embeddings=[q_embedding],
            n_results=top_k,
            include=["documents", "distances", "metadatas"],
        )

        documents = results.get("documents") or []
        distances = results.get("distances") or []
        metadatas = results.get("metadatas") or []

        if not documents or not distances or not metadatas:
            return []

        docs = documents[0] or []
        dists = distances[0] or []
        metas = metadatas[0] or []

        chunks = []
        for doc, dist, meta in zip(docs, dists, metas):
            meta_dict = meta or {}
            chunks.append({
                "text": doc,
                "distance": dist,
                "source": meta_dict.get("source", "unknown"),
            })
        return chunks

    def answer(self, question: str, top_k: int = 3) -> dict:
        chunks = self.retrieve(question, top_k=top_k)
        context_parts = []
        for index, chunk in enumerate(chunks, 1):
            context_parts.append(f"[Source {index}: {chunk['source']}]")
            context_parts.append(chunk["text"])
        context = "\n\n".join(context_parts)

        prompt = f"""Answer the question using ONLY the context provided below.
If the answer is not in the context, respond with exactly:
\"I don't have that information in my knowledge base.\"

Context:
{context}

Question: {question}

Answer:"""

        if client is None:
            return {"answer": "Gemini client is not configured. Add GEMINI_API_KEY to the .env file.", "chunks": chunks}

        response = client.models.generate_content(model=MODEL, contents=prompt, config=cfg(temperature=0.0))
        return {"answer": get_text(response), "chunks": chunks}
