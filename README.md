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

![](https://github.com/Passonei/llm_rag_suicide_detection/docs/architecture/architecture.png)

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

## Current Limitations

* Prompt-based reasoning can hallucinate.
* Retrieval quality depends on embedding quality.
* Historical cases may not always be truly relevant.
* Retrieved expert knowledge may contain noisy chunks.
* Explanations are only as good as the supplied evidence.

---

## Example Output


