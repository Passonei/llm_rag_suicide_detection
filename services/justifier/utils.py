import json


def fill_database(ingestor):
    print("ładowanie")
    ingestor.upload_historical_cases(
        "/knowledge_base/historical_cases/historical_cases.jsonl")
    path0 = "/knowledge_base/expert_knowledge/PREVENTING_SUICIDE.md"
    # path1 = "/knowledge_base/expert_knowledge/WHO_LIVE_LIFE.md"
    path1 = "/knowledge_base/expert_knowledge/RESOURCE_FOR_TEACHERS.md"
    ingestor.upload_expert_knowledge(path0)
    ingestor.upload_expert_knowledge(path1)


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
