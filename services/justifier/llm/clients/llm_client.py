import requests


class OllamaClient:
    def __init__(self, model: str, host: str, port: int, options: dict | None = None):
        self.model = model
        self.url = f"http://{host}:{port}/api/generate"
        self.options = options or {}

    def generate(self, prompt: str, json_output: bool = False) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": self.options,
        }
        if json_output:
            payload["format"] = "json"

        r = requests.post(self.url, json=payload)
        r.raise_for_status()
        data = r.json()

        print(
            f"ollama: prompt_eval_count={data.get('prompt_eval_count')} "
            f"eval_count={data.get('eval_count')} "
            f"total_duration={data.get('total_duration', 0) / 1e9:.1f}s "
            f"num_ctx={self.options.get('num_ctx', 'default')}",
            flush=True,
        )

        return data["response"]
