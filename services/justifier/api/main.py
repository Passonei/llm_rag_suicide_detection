from fastapi import FastAPI
from api.schemas import IngestRequest, RetrievalRequest, TextRequest
from rag.ingestion.ingest import Ingestor
from rag.retrieval.retriever import Retriever
from llm.generators.response_generator import ResponseGenerator
from classifier import ClassifierClient
from triage import parse_second_opinion, review_reasons
from utils import fill_database, open_config, smart_truncate, timer


app = FastAPI(
    title="Explaination layer API",
    version="1.0.0"
)

config = open_config("configs/config.json")


classifier = ClassifierClient(**config["classifier_client_config"])
ingestor = Ingestor(config["rag_config"], classifier)
retriever = Retriever(config["rag_config"])
response_generator = ResponseGenerator(config["llm_config"])


if retriever.collection.count() == 0:
    fill_database(ingestor, config["rag_config"])


@app.post("/ingest")
def ingest(req: IngestRequest):
    return {"added": ingestor.ingest(req.meta, req.docs)}


@app.post("/search")
def search(req: RetrievalRequest):
    return retriever.search(req.query, req.source, req.document)


@app.post("/map_text")
def map_text(req: TextRequest):
    return response_generator.map_for_expert_kb(req.text)


@app.get("/show_collection_info")
def show_collections():
    print(retriever.db.client.list_collections())
    print(retriever.collection.count())
    return {'ok': True}


@app.post("/explain")
def explain(req: TextRequest):
    text = req.text
    timings = {}
    with timer(timings, "total"):
        short_text = smart_truncate(text, ingestor.tokenizer, config["rag_config"]["max_tokens"])

        with timer(timings, "historical_search"):
            historical_cases = retriever.search(short_text, "historical_cases")
        with timer(timings, "mapping"):
            mapped_text = response_generator.map_for_expert_kb(short_text)
        with timer(timings, "expert_search"):
            expert_knowledge = retriever.search(mapped_text, "expert_knowledge")

        with timer(timings, "classification"):
            prediction = classifier.predict(text)
        with timer(timings, "analysis"):
            additional_info = classifier.analyze(text)
        classifier_response = {"prediction": prediction, "additional_info": additional_info}

        with timer(timings, "prompt_building"):
            final_prompt = response_generator.build_prompt(
                short_text, historical_cases, expert_knowledge, classifier_response
            )
        with timer(timings, "response_generation"):
            response = response_generator.generate_response(final_prompt, json_output=True)

    opinion = parse_second_opinion(response)
    reasons = review_reasons(
        opinion, prediction, historical_cases, config["triage"]["confidence_threshold"]
    )
    return {
        "classifier": {"label": prediction["label"], "confidence": prediction["probabilities"]},
        "second_opinion": opinion,
        "raw_response": None if opinion else response, 
        "review": {"flag": bool(reasons), "reasons": reasons},
        "timings_s": {key: round(value, 2) for key, value in timings.items()},
    }
