# LLM-RAG Suicide Risk Explanation System

## Overview

This project is a personal learning and research project focused on explainable AI, Retrieval-Augmented Generation (RAG), and LLM-based reasoning.
The system combines a machine learning classifier with a local Large Language Model (LLM) to generate evidence-based explanations of classifier predictions.

It is a continuation and extension of my previous suicide risk classification project:
[NLP_Suicide_Detection](https://github.com/Passonei/NLP_Suicide_Detection)

The classifier used in this repository originates from that project. Detailed information about model, feature engineering, training procedure, and evaluation can be found there.

This is a personal machine learning and software engineering project focused on explainability and RAG-based reasoning. It is not a medical or diagnostic tool, and its outputs should be treated as experimental rather than clinical assessments.


---

## Project Goal

The main objective is to investigate how a traditional machine learning classifier can be augmented with:

* semantic retrieval,
* historical examples,
* expert knowledge,
* dataset-level observations,
* local LLM reasoning,

to produce transparent and evidence-based explanations.

Instead of returning only a binary prediction, the system attempts to explain:

* why the prediction was made,
* which signals support it,
* which signals contradict it,
* how similar historical cases compare,
* how retrieved expert knowledge relates to the current input,
* where uncertainty exists.

---

## System Architecture

<img src="docs/architecture/architecture.png" width="100%">

### Main Components

| Component     | Purpose                                   |
| ------------- | ----------------------------------------- |
| Classifier    | Predicts suicide risk                     |
| ChromaDB      | Stores vector embeddings                  |
| Retriever     | Performs semantic search                  |
| Ollama        | Runs local LLMs                           |
| Justifier API | Builds prompts and orchestrates reasoning |
| Streamlit UI  | Simple user interface                     |

---

## Retrieval Sources

### Historical Cases

Semantically similar examples retrieved from previously labeled data.

Historical cases are used as supporting evidence and context, not as proof.

---

### Expert Knowledge

Information retrieved from expert sources such as WHO reports and related documentation.

Expert knowledge provides external context for explanation generation.

---

### Dataset Insights

Observations and heuristics discovered during exploratory analysis of the training dataset.

Dataset insights are treated as contextual observations and not as direct evidence about a specific input.

---

## Running the Project

### Build

```bash
docker compose build
```

### Start

```bash
docker compose up -d
```

### Stop

```bash
docker compose down
```

---

## Ollama Models

Example model installation:

```bash
docker exec -it ollama ollama pull llama3:8b
```

---

## API Endpoints

### Generate Explanation

```http
POST /explain
```

Example request:

```json
{
  "text": "example text"
}
```

---

### Semantic Search

```http
POST /search
```

Example request:

```json
{
  "query": "hopelessness",
  "source": "historical_cases"
}
```

---

## Design Principles

The system follows several principles:

* evidence over speculation,
* transparency over confidence,
* retrieval over memorization,
* balanced explanations,
* explicit discussion of uncertainty.

The LLM is instructed to distinguish between:

* supporting evidence,
* contradicting evidence,
* retrieved examples,
* expert knowledge,
* dataset observations.

---

## Future Work

Several areas can be explored to further improve the system:

* Prompt Optimization and Experiments
* Knowledge Base Expansion
* Improved Chunking Strategies
* Reranking
* Hybrid Retrieval
* Embedding Model Evaluation

---

## Example Output

**Input**
<pre>
I decided a date.I used to have intrusive thoughts that I never really thought anything more about after a few hours and occasional thoughts of suicide, but life is bad. Life is really bad. I started self harming again. Life keeps getting worse.. I know you’ve heard it all before. February 15th 2019. My favorite holiday is Valentine’s Day. I’d like to spend one more with my boyfriend before I go. That would be a nice way to go.
</pre>

**Output**
<pre>
Prediction Summary
The binary classifier predicts that the input text indicates a high probability of suicidal ideation, with a confidence of 83.77%.

Evidence Supporting the Prediction
* The Negative Sentiment score is relatively high (0.293), indicating a predominantly negative emotional tone.
* The user expresses thoughts about suicide in the past ("occasional thoughts of suicide") and current situation ("Life keeps getting worse.. I know you’ve heard it all before").
* The user mentions self-harm, which is a common signal for suicidal ideation according to the dataset insights.
* The text length (42) falls within the range often observed in suicide-related texts as per the dataset insights.
* Keywords like "thought life really" and phrases such as "I’d like to spend one more with my boyfriend before I go" could be interpreted as signs of emotional distress, hopelessness, or a lack of positive future outlook, which are common trends in suicide-related texts.

Conflicting or Weak Evidence
* The Neutral Sentiment score is relatively high (0.531), and the Positive Sentiment score is also present (0.177). However, these signals are less dominant compared to negative ones and should be weighed against the stronger evidence of suicidal ideation.

Contextual Evidence Assessment
* The dataset insights indicate that suicide-related texts frequently express hopelessness, emotional pain, helplessness, loneliness, or loss of meaning, all of which are present in the input text.
* The retrieved historical cases share similarities with the current case, such as expressions of emotional distress, suicidal ideation, and self-harm.
* Expert knowledge supports the prediction, as it defines suicidal behavior as including thoughts about suicide (ideation), planning for suicide, attempting suicide, and suicide itself.

Final Assessment
Given the dominant direction of evidence, it is reasonable to conclude that the input text suggests a high probability of suicidal ideation, with supporting signals outweighing weaker evidence or contradictions. However, this conclusion should be verified by professional mental health evaluators for accurate interpretation and intervention if necessary.
</pre>