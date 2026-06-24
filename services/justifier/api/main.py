from fastapi import FastAPI
from api.schemas import IngestRequest, RetrievalRequest
from rag.ingestion.ingest import Ingestor
from rag.retrieval.retriever import Retriever
from llm.generators.response_generator import ResponseGenerator
from classifier import ClassifierClient
from utils import fill_database, open_config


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
    fill_database(ingestor)


@app.post("/ingest")
def ingest(req: IngestRequest):
    return {"added": ingestor.ingest(req.meta, req.docs)}


@app.post("/search")
def search(req: RetrievalRequest):
    return retriever.search(req.query, req.source, req.document)


@app.post("/map_text")
def map_text(text: str):
    return response_generator.map_for_expert_kb(text)


@app.get("/show_collection_info")
def show_collections():
    print(retriever.db.client.list_collections())
    print(retriever.collection.count())
    return {'ok': True}


@app.post("/explain")
def explain(text: str):
    historical_cases = retriever.search(text, "historical_cases")
    mapped_text = response_generator.map_for_expert_kb(text)
    expert_knowledge = retriever.search(mapped_text, "expert_knowledge")

    prediction = classifier.predict(text)
    additional_info = classifier.analyze(text)
    classifier_response = {"prediction": prediction, "additional_info": additional_info}

    final_prompt = response_generator.build_prompt(
        historical_cases, expert_knowledge, classifier_response
    )
    response = response_generator.generate_response(final_prompt)
    return response
