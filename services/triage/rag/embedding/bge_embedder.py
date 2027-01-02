from sentence_transformers import SentenceTransformer


class Embedder:
    def __init__(self, model: str):
        self.model = SentenceTransformer(model)

    def encode(self, texts: list[str]):
        texts = [self._whitespace_normalize(t) for t in texts]
        return self.model.encode(texts).tolist()

    def _whitespace_normalize(self, text: str):
        text = text.strip()
        return " ".join(text.split())
