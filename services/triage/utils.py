import json
import os
from contextlib import contextmanager
from time import perf_counter


@contextmanager
def timer(timings: dict, key: str):
    start = perf_counter()
    try:
        yield
    finally:
        timings[key] = perf_counter() - start


def fill_database(ingestor, rag_config):
    """Ingest the files listed in the config. A missing expert file is skipped, not an error:
    the markdown of some sources is not in git and has to be rebuilt from its PDF (see README)."""
    print("Filling the database", flush=True)
    ingestor.upload_historical_cases(rag_config["historical_cases_file"])
    for path in rag_config["expert_knowledge_files"]:
        if not os.path.exists(path):
            print(f"Expert knowledge: {path} not found, skipped", flush=True)
            continue
        ingestor.upload_expert_knowledge(path)
        print(f"Expert knowledge: {path} ingested", flush=True)


def get_url(host, port):
    return f"http://{host}:{port}"


def open_config(path):
    return json.load(open(path, 'r'))


def df_to_jsonl(df, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, row in df.iterrows():
            obj = {
                "id": i,
                "negative": row["negative"],
                "neutral": row["neutral"],
                "positive": row["positive"],
                "text": row["text"],
                "class": row["class"]
            }
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def open_markdown(path: str) -> str:
    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def smart_truncate(text, tokenizer, max_tokens, marker=" [...] "):
    tokens = tokenizer.encode(text, add_special_tokens=False)

    if len(tokens) <= max_tokens:
        return text

    start_size = int(max_tokens * 0.6)
    end_size = max_tokens - start_size

    start = tokenizer.decode(tokens[:start_size], skip_special_tokens=True)
    end = tokenizer.decode(tokens[-end_size:], skip_special_tokens=True)
    return f"{start}{marker}{end}"
