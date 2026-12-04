"""RAG (Retrieval-Augmented Generation) business context module (Step 2).

Loads local business documents, splits them into chunks, embeds them with
Google Generative AI embeddings (or a deterministic local fallback when offline),
and retrieves relevant context via LangChain's InMemoryVectorStore.
"""

import hashlib
import math
import os
from pathlib import Path
import re
from typing import List, Optional, Sequence, Union

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import InMemoryVectorStore, VectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv(override=True)

SUPPORTED_EXTENSIONS = (".txt", ".md")


def _cosine_similarity(vec_a: Sequence[float], vec_b: Sequence[float]) -> float:
    """Compute cosine similarity in pure Python (used when numpy is unavailable)."""
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


class PurePythonVectorStore(VectorStore):
    """Minimal pure-Python cosine-similarity VectorStore fallback when numpy is absent."""

    def __init__(self, embedding: Embeddings) -> None:
        self._embedding = embedding
        self._docs: List[Document] = []
        self._vectors: List[List[float]] = []

    def add_texts(
        self,
        texts: Sequence[str],
        metadatas: Optional[List[dict]] = None,
        **kwargs,
    ) -> List[str]:
        vectors = self._embedding.embed_documents(list(texts))
        ids: List[str] = []
        for idx, (text, vec) in enumerate(zip(texts, vectors)):
            meta = metadatas[idx] if metadatas and idx < len(metadatas) else {}
            self._docs.append(Document(page_content=text, metadata=meta))
            self._vectors.append(vec)
            ids.append(str(len(self._docs) - 1))
        return ids

    @classmethod
    def from_texts(
        cls,
        texts: List[str],
        embedding: Embeddings,
        metadatas: Optional[List[dict]] = None,
        **kwargs,
    ) -> "PurePythonVectorStore":
        store = cls(embedding=embedding)
        store.add_texts(texts, metadatas=metadatas)
        return store

    def similarity_search(
        self, query: str, k: int = 4, **kwargs
    ) -> List[Document]:
        if not self._docs:
            return []
        query_vec = self._embedding.embed_query(query)
        scored = [
            (_cosine_similarity(query_vec, vec), doc)
            for doc, vec in zip(self._docs, self._vectors)
        ]
        scored.sort(key=lambda item: item[0], reverse=True)
        return [doc for _, doc in scored[:k]]


_STOP_WORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "has", "have", "in", "is", "it", "of", "on", "or", "that", "the",
        "to", "was", "were", "what", "when", "where", "which", "who", "will",
        "with", "you", "your", "can", "do", "does", "ka", "ki", "ke", "kya",
        "hai", "hain", "ho", "mein", "me", "se", "ko",
    }
)


class LocalKeywordEmbeddings(Embeddings):
    """Deterministic local hash-based embeddings for offline testing and fallback."""

    def __init__(self, dimensions: int = 256) -> None:
        self.dimensions = dimensions

    def _embed(self, text: str) -> List[float]:
        vector = [0.0] * self.dimensions
        tokens = [
            tok
            for tok in re.findall(r"[a-z0-9]+", (text or "").lower())
            if tok not in _STOP_WORDS and len(tok) > 1
        ]
        if not tokens:
            return vector

        for token in set(tokens):
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "big") % self.dimensions
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[idx] += sign

        norm = math.sqrt(sum(v * v for v in vector))
        if norm > 0:
            vector = [v / norm for v in vector]
        return vector

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed(text)


def load_business_documents(
    data_dir: Union[str, Path] = "data",
) -> List[Document]:
    """Load `.txt` and `.md` business documents from `data_dir`."""
    directory = Path(data_dir)
    if not directory.exists():
        raise FileNotFoundError(f"Business data directory not found: {directory}")

    documents: List[Document] = []
    for path in sorted(directory.iterdir()):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            content = path.read_text(encoding="utf-8").strip()
            if content:
                documents.append(
                    Document(
                        page_content=content,
                        metadata={
                            "source": str(path),
                            "filename": path.name,
                        },
                    )
                )
    return documents


def split_documents(
    documents: Sequence[Document],
    chunk_size: int = 400,
    chunk_overlap: int = 60,
) -> List[Document]:
    """Split loaded business documents into overlapping text chunks."""
    if not documents:
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(list(documents))


class BusinessKnowledgeBase:
    """Vector store retriever over local Indian small-business documents."""

    def __init__(
        self,
        data_dir: Union[str, Path] = "data",
        api_key: Optional[str] = None,
        embedding_model: Optional[str] = None,
        embeddings: Optional[Embeddings] = None,
        chunk_size: int = 400,
        chunk_overlap: int = 60,
        top_k: int = 3,
    ) -> None:
        load_dotenv(override=True)
        self.data_dir = Path(data_dir)
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self.embedding_model = (
            embedding_model
            or os.getenv("GEMINI_EMBEDDING_MODEL")
            or "models/gemini-embedding-001"
        ).strip()
        self.top_k = top_k

        self.documents = load_business_documents(self.data_dir)
        self.chunks = split_documents(
            self.documents,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

        self.embeddings = self._resolve_embeddings(embeddings)
        self.vector_store = self._build_vector_store()

    def _resolve_embeddings(
        self, custom_embeddings: Optional[Embeddings]
    ) -> Embeddings:
        if custom_embeddings is not None:
            return custom_embeddings

        if self.api_key:
            from langchain_google_genai import GoogleGenerativeAIEmbeddings

            return GoogleGenerativeAIEmbeddings(
                model=self.embedding_model,
                google_api_key=self.api_key,
            )

        return LocalKeywordEmbeddings()

    def _build_vector_store(self) -> Optional[VectorStore]:
        if not self.chunks:
            return None

        try:
            return InMemoryVectorStore.from_documents(
                documents=self.chunks,
                embedding=self.embeddings,
            )
        except Exception:
            # Fall back to local deterministic embeddings if the remote embedding API fails.
            if not isinstance(self.embeddings, LocalKeywordEmbeddings):
                self.embeddings = LocalKeywordEmbeddings()
                return InMemoryVectorStore.from_documents(
                    documents=self.chunks,
                    embedding=self.embeddings,
                )
            raise

    def retrieve(self, query: str, k: Optional[int] = None) -> List[Document]:
        """Retrieve the top-k most relevant business document chunks for `query`."""
        text = (query or "").strip()
        if not text or self.vector_store is None:
            return []

        limit = k if k is not None else self.top_k
        try:
            return self.vector_store.similarity_search(text, k=limit)
        except ImportError:
            # InMemoryVectorStore requires numpy; switch to pure-Python VectorStore seamlessly.
            self.vector_store = PurePythonVectorStore.from_documents(
                documents=self.chunks,
                embedding=self.embeddings,
            )
            return self.vector_store.similarity_search(text, k=limit)
        except Exception:
            # Gracefully fall back to local embeddings if a remote query embedding call fails.
            if not isinstance(self.embeddings, LocalKeywordEmbeddings):
                self.embeddings = LocalKeywordEmbeddings()
                self.vector_store = PurePythonVectorStore.from_documents(
                    documents=self.chunks,
                    embedding=self.embeddings,
                )
                return self.vector_store.similarity_search(text, k=limit)
            return []

    @staticmethod
    def format_context(documents: Sequence[Document]) -> str:
        """Format retrieved documents into a readable prompt context block."""
        if not documents:
            return "No relevant business information found in the knowledge base."

        sections = []
        for doc in documents:
            filename = doc.metadata.get("filename", "business_doc")
            sections.append(f"[Source: {filename}]\n{doc.page_content}")
        return "\n\n---\n\n".join(sections)

    def retrieve_context(self, query: str, k: Optional[int] = None) -> str:
        """Retrieve and format business context for `query`."""
        return self.format_context(self.retrieve(query, k=k))
