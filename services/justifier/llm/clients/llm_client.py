import requests


class OllamaClient:
    def __init__(self, model: str, host: str, port: int):
        self.model = model
        self.url = f"http://{host}:{port}/api/generate"

    def generate(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        r = requests.post(self.url, json=payload)
        r.raise_for_status()

        return r.json()["response"]
