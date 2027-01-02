import json
from rag.vector_db.chroma_client import ChromaClient
from rag.embedding.bge_embedder import Embedder
from transformers import AutoTokenizer
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from tqdm import tqdm
from utils import open_markdown, smart_truncate

HEADINGS = [("#", "h1"), ("##", "h2"), ("###", "h3"), ("####", "h4")]


class Ingestor:
    def __init__(self, config, client_classifier):
        self.max_tokens = config["max_tokens"]
        self.db = ChromaClient(**config["vector_db_config"])
        self.embedder = Embedder(config["embedding_model"])
        self.collection = self.db.get_collection()
        self.client_classifier = client_classifier
        self.tokenizer = AutoTokenizer.from_pretrained(config["embedding_model"])
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=config["chunk_size"], chunk_overlap=50
        )
        self.header_splitter = MarkdownHeaderTextSplitter(HEADINGS)

    def ingest(self, meta: dict, documents: list[str]):
        ids = []
        texts = []

        start_id = self.collection.count()
        for i, doc in enumerate(documents):
            safe_doc = smart_truncate(doc, self.tokenizer, self.max_tokens)

            texts.append(safe_doc)
            ids.append(str(start_id + i))

        embeddings = self.embedder.encode(texts)

        metadatas = [
            {
                "source": meta["source"],
                "label": meta["label"],
                "model_prediction": meta["model_prediction"],
                "model_confidence": meta["model_confidence"],
                "negative_sentiment": meta.get("negative_sentiment"),
                "neutral_sentiment": meta.get("neutral_sentiment"),
                "positive_sentiment": meta.get("positive_sentiment"),
            }
            if meta["source"] == "historical_cases" else {"source": meta["source"]}
            for _ in texts
        ]

        self.collection.add(
            documents=texts,
            embeddings=embeddings,
            ids=ids,
            metadatas=metadatas
        )

        return len(texts)

    def upload_expert_knowledge(self, path: str):
        doc_name = path.split("/")[-1]
        doc = open_markdown(path)
        sections, metadata = self.parse_sections(doc)

        ids = []
        texts = []
        metadatas = []

        for si, sec in enumerate(sections):
            for ci, chunk in enumerate(self.splitter.split_text(sec["content"])):
                ids.append(f"{doc_name}_{si}_{ci}")
                texts.append(f"{sec['title']}\n{chunk}")
                metadatas.append({
                    "source": "expert_knowledge",
                    "doc_name": doc_name,
                    "section": sec["title"],
                    "title": metadata.get("title", ""),
                    "publisher": metadata.get("publisher", ""),
                    "year": metadata.get("year", ""),
                    "license": metadata.get("license", ""),
                })

        if not texts:
            print(f"Expert knowledge: {doc_name} has no sections", flush=True)
            return

        self.collection.add(
            documents=texts,
            embeddings=self.embedder.encode(texts),
            ids=ids,
            metadatas=metadatas
        )

    def parse_sections(self, text: str) -> tuple[list[dict], dict]:
        """Split a markdown file into sections by its # headings.

        Returns the sections ({"title": heading path, "content": text}) and the
        front matter (the key: value lines between the first two --- lines).
        """
        metadata = {}
        if text.startswith("---"):
            _, header, text = text.split("---", 2)
            for line in header.strip().splitlines():
                key, _, value = line.partition(": ")
                metadata[key.strip()] = value.strip()
        metadata.pop("url", None)
        metadata.pop("pages", None)

        sections = []
        for part in self.header_splitter.split_text(text):
            path = " > ".join(part.metadata[key] for _, key in HEADINGS if key in part.metadata)
            content = part.page_content.strip()
            if content:
                sections.append({"title": path or "UNKNOWN", "content": content})

        return sections, metadata

    def upload_historical_cases(self, path: str):
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for line in tqdm(lines, desc="Ingesting"):
            row = json.loads(line)
            predicton = self.client_classifier.predict(row["text"])
            analyze = self.client_classifier.analyze(row["text"])

            self.ingest(
                {
                    "source": "historical_cases",
                    "label": row.get("class"),
                    "model_prediction": predicton.get("label"),
                    "model_confidence": predicton.get("probabilities"),
                    "negative_sentiment": analyze.get("negative_sentiment"),
                    "neutral_sentiment": analyze.get("neutral_sentiment"),
                    "positive_sentiment": analyze.get("positive_sentiment"),
                },
                [row["text"]]
            )
