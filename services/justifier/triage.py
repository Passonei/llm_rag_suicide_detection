import json

LABELS = {0: "non-suicidal", 1: "suicidal"}


def parse_second_opinion(response: str) -> dict | None:
    """The LLM's JSON answer as a dict, or None if it is not valid JSON with a label."""
    try:
        opinion = json.loads(response)
    except json.JSONDecodeError:
        return None
    if not isinstance(opinion, dict) or opinion.get("label") not in LABELS.values():
        return None
    return opinion


def review_reasons(opinion: dict | None, prediction: dict, historical_cases: dict, threshold: float) -> list[str]:
    """Why the post should go to a moderator first; an empty list means no review flag.

    The rule lives here, not in the prompt, so it can be tested and tuned on the test set."""
    reasons = []
    if opinion is None:
        reasons.append("the second opinion is not valid JSON")
    elif opinion["label"] != prediction["label"]:
        reasons.append("the second opinion disagrees with the classifier")

    confidence = float(str(prediction["probabilities"]).rstrip("%"))
    if confidence < threshold:
        reasons.append(f"the classifier is undecided (confidence {confidence:.0f}% < {threshold:.0f}%)")

    labels = [LABELS.get(int(meta["label"])) for meta in historical_cases["metadatas"][0]]
    if any(label != prediction["label"] for label in labels):
        reasons.append(f"similar cases are not all {prediction['label']} ({', '.join(map(str, labels))})")
    return reasons
