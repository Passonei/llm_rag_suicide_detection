from rag.vector_db.chroma_client import ChromaClient
from rag.embedding.bge_embedder import Embedder


class Retriever:
    def __init__(self, config):
        self.db = ChromaClient(**config["vector_db_config"])
        self.embedder = Embedder(config["embedding_model"])
        self.collection = self.db.get_collection()
        self.k = config["top_k"]

    # separate query for historical cases and expert knoweledge
    def search(self, query: str, source: str | None = None, document: str | None = None):
        q_emb = self.embedder.encode([query])[0]

        where = {"source": source} if source else None
        if document:
            where["document"] = document

        return self.collection.query(
            query_embeddings=[q_emb],
            n_results=self.k,
            where=where
        )


def _normalize_query(query: str, embedder, max_tokens=480):
    tokens = embedder.tokenizer.encode(query, add_special_tokens=False)

    if len(tokens) <= max_tokens:
        return query

    # KEEP ONLY MOST IMPORTANT PART (end or question part)
    trimmed = tokens[-max_tokens:]
    return embedder.tokenizer.decode(trimmed)
