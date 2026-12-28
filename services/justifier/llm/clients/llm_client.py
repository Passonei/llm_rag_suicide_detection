import requests


class OllamaClient:
    def __init__(self, model: str, host: str, port: int, options: dict | None = None):
        self.model = model
        self.url = f"http://{host}:{port}/api/generate"
        # Passed to Ollama as they are: temperature, seed, num_ctx, ...
        self.options = options or {}

    def generate(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": self.options,
        }

        r = requests.post(self.url, json=payload)
        r.raise_for_status()
        data = r.json()

        # prompt_eval_count close to num_ctx means the prompt was cut.
        print(
            f"ollama: prompt_eval_count={data.get('prompt_eval_count')} "
            f"eval_count={data.get('eval_count')} "
            f"total_duration={data.get('total_duration', 0) / 1e9:.1f}s "
            f"num_ctx={self.options.get('num_ctx', 'default')}",
            flush=True,
        )

        return data["response"]
