import json
from rag.vector_db.chroma_client import ChromaClient
from rag.embedding.bge_embedder import Embedder
from transformers import AutoTokenizer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from tqdm import tqdm
from utils import open_markdown, smart_truncate


class Ingestor:
    def __init__(self, config, client_classifier):
        self.max_tokens = config["max_tokens"]
        self.db = ChromaClient(**config["vector_db_config"])
        self.embedder = Embedder(config["embedding_model"])
        self.collection = self.db.get_collection()
        self.client_classifier = client_classifier
        self.tokenizer = AutoTokenizer.from_pretrained(config["embedding_model"])
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50)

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
        sections = self.parse_sections(doc)

        ids = []
        texts = []
        metadatas = []
        embeddings = []

        for si, sec in enumerate(sections):

            title = sec["title"]
            content = sec["content"]

            chunks = self._chunk_text(content)

            for ci, chunk in enumerate(chunks):

                text = f"{title}\n{chunk}"
                emb = self.embedder.encode([text])[0]

                ids.append(f"{doc_name}_{si}_{ci}")
                texts.append(text)
                embeddings.append(emb)

                metadatas.append({
                    "source": "expert_knowledge",
                    "document": doc_name,
                    "section": title
                })

        self.collection.add(
            documents=texts,
            embeddings=embeddings,
            ids=ids,
            metadatas=metadatas
        )

    def parse_sections(self, text: str):
        lines = text.split("\n")

        sections = []
        current = None

        for line in lines:
            if self._is_header(line):
                if current:
                    sections.append(current)

                current = {
                    "title": line.strip(),
                    "content": []
                }
            else:
                if current is None:
                    current = {"title": "UNKNOWN", "content": []}

                current["content"].append(line)

        if current:
            sections.append(current)

        for s in sections:
            s["content"] = "\n".join(s["content"]).strip()

        return sections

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

    def _is_header(self, text: str):
        text = text.strip()
        words = text.split()

        return (
            len(words) <= 8 and
            (
                text.endswith(":")
                or text.istitle()
                or text.isupper()
            )
        )

    def _chunk_text(self, content):
        return self.splitter.split_text(content)
