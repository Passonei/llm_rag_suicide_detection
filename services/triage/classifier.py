import requests
from utils import get_url


class ClassifierClient:
    def __init__(self, host: str, port: int):
        self.url = get_url(host, port)

    def predict(self, text: str):
        r = requests.post(
            f"{self.url}/predict",
            json={"text": text}
        )
        return r.json()

    def analyze(self, text: str):
        r = requests.post(
            f"{self.url}/analyze_text",
            json={"text": text}
        )
        return r.json()
