import chromadb


class ChromaClient:
    def __init__(self, host, port, collection):
        self.client = chromadb.HttpClient(host=host, port=port)
        self.collection = collection

    def get_collection(self):
        return self.client.get_or_create_collection(
            name=self.collection,
            embedding_function=None
        )
