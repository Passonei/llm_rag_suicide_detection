from llm.clients.llm_client import OllamaClient
from utils import open_markdown


class ResponseGenerator:
    def __init__(self, config: dict):
        self.llm_client = OllamaClient(**config["client"])
        self.dataset_insights = []
        prompts = config["prompts_paths"]
        self.dataset_insights = open_markdown(config["dataset_insights_path"])
        self.system_prompt = open_markdown(prompts["system_prompt"])
        self.variable_desc = open_markdown(prompts["variable_desc"])
        self.explanation_task = open_markdown(prompts["explanation_task"])

    def generate_response(self, text: str) -> str:
        return self.llm_client.generate(text)

    def build_prompt(self, historical_cases, expert_knowledge, classifier_response):
        expert_knowledge, historical_cases = self._parse_docs(
            expert_knowledge, historical_cases
        )

        user_prompt = f"""
        {self.variable_desc}

        --------------------------------------------------

        {self.explanation_task.format(
            text=classifier_response["prediction"]["text"],
            prediction=classifier_response["prediction"]["label"],
            confidence=classifier_response["prediction"]["probabilities"],
            negative_sentiment=classifier_response["additional_info"]["negative_sentiment"],
            neutral_sentiment=classifier_response["additional_info"]["neutral_sentiment"],
            positive_sentiment=classifier_response["additional_info"]["positive_sentiment"],
            length=classifier_response["additional_info"]["length"],
            keywords=" ".join(classifier_response["additional_info"]["keywords"]),
            dataset_insights=self.dataset_insights,
            historical_cases=historical_cases,
            expert_knowledge=expert_knowledge,
        )}
        """

        return self.system_prompt + user_prompt

    def _parse_docs(self, expert_knowledge, historical_cases) -> tuple[str, str, str]:
        historical_cases = "\n\n".join(
            f"CASE {i+1}\nHistorical_label: {metadata['label']}\nModel confidence: {metadata['model_confidence']}\nText:'{text}'\n"
            for i, (metadata, text) in enumerate(zip(historical_cases["metadatas"][0], historical_cases["documents"][0]))
        )
        expert_knowledge = "\n\n".join(
            f"DOCUMENT {i+1}\nTitle: {metadata['section']}\nContent: '{text}'\n"
            for i, (metadata, text) in enumerate(
                zip(expert_knowledge["metadatas"][0], expert_knowledge["documents"][0])
            )
        )

        return expert_knowledge, historical_cases

    def map_for_expert_kb(self, query: str) -> str:
        user_prompt = """
        You are a clinical interpretation layer for a retrieval system.

        Your task is NOT to rewrite the text.

        Your task is to:
        1. Interpret the situation described in the text in a clinical / psychological perspective
        2. Identify relevant mental health / suicide risk concepts
        3. Produce a search query for retrieving expert knowledge about these concepts

        Do NOT summarize the story.
        Do NOT repeat emotional language.
        Focus on clinical signals and warning signs.
        
        TEXT:
        """

        return self.generate_response(user_prompt + query)
