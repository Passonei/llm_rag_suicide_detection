# LLM-RAG Suicide Risk Explanation System

## Overview

This project is a personal learning and research project focused on explainable AI, Retrieval-Augmented Generation (RAG), and LLM-based reasoning.
The system is built as a **triage assistant for human moderators** of an (imagined) online forum. A machine
learning classifier scores every post; a local Large Language Model (LLM) then gives an independent,
evidence-based **second opinion**, using retrieved similar cases, expert knowledge and the context of the
post, which the classifier cannot see. Posts where the two disagree, or where the classifier is undecided,
go to a human moderator first. The system never decides on its own.

It is a continuation and extension of my previous suicide risk classification project:
[NLP_Suicide_Detection](https://github.com/Passonei/NLP_Suicide_Detection)

The classifier used in this repository originates from that project. Detailed information about model, feature engineering, training procedure, and evaluation can be found there.

This is a personal machine learning and software engineering project focused on explainability and RAG-based reasoning. It is not a medical or diagnostic tool, and its outputs should be treated as experimental rather than clinical assessments.


---

## Project Goal

The main objective is to investigate how a traditional machine learning classifier can be complemented with:

* semantic retrieval,
* historical examples,
* expert knowledge,
* dataset-level observations,
* local LLM reasoning,

so that its mistakes are caught and uncertain posts reach a human.

### Why a second opinion and not an explanation of the classifier

The first version of the project asked the LLM to explain the classifier's prediction. An LLM that does not
see the model's internals can only invent plausible reasons for a prediction, and it tended to defend the
prediction even against the evidence. A faithful explanation of a linear classifier is cheap without an LLM
(each word's coefficient × its TF-IDF value). What the LLM can add is what the classifier lacks: reading the
situation the words describe (for example, "I don't know what to do anymore" about a broken installation).

### Triage

For every post the system returns:

* the classifier's label and confidence (see Classifier Confidence below),
* the LLM's own label (suicidal or non-suicidal) and whether it agrees with the classifier (compared in
  code: the LLM does not see the classifier's label or confidence, so that its opinion is independent),
* the evidence in both directions, signs of risk and signs against risk, each point with its source
  (the text, model signals, a historical case, an expert document, dataset insights),
* a short summary for the moderator,
* a **review flag**, computed by a rule in code rather than by the LLM, so that it can be tested and tuned:
  the post is flagged when the LLM disagrees with the classifier, when the classifier's confidence is below
  a threshold, or when the retrieved historical cases do not all share the predicted label.

The LLM answers in JSON, with the evidence before the label, so that it weighs the evidence before it
decides instead of justifying a label it has already written.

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
| Triage API    | Builds prompts, runs the second opinion and computes the review flag |
| Streamlit UI  | Simple user interface                     |

### Classifier Confidence

The confidence reported with a prediction says how certain the classifier is of its own decision. It is
the distance of the predicted probability from the decision threshold (0.5), scaled to 0–100%:

```
confidence = 2 · |p − 0.5|        where p = P(suicidal)
```

0% means the text lies on the threshold (the model is undecided), 100% means it is certain. It is not
the probability of the predicted class: a confidence of 32% for "suicidal" means p ≈ 0.66, a weak lean
towards suicidal, not a 32% chance. Given the predicted label, p and the confidence carry the same
information (p = 0.5 ± confidence / 2).

---

## Retrieval Sources

### Historical Cases

Semantically similar examples retrieved from previously labeled data.

Historical cases are used as supporting evidence and context, not as proof.

---

### Expert Knowledge

Information retrieved from expert sources such as WHO reports and related documentation.

Expert knowledge provides external context for explanation generation.

#### Sources

The source documents are PDFs, converted into markdown in `knowledge_base/expert_knowledge/`.
The PDFs are not in this repository: download them from the links below into
`knowledge_base/sources/`. The markdown of the openly licensed documents is in the repository, so the
system works right after cloning; the others have to be rebuilt as described below.

| Document | Publisher, year | Part used | License | Markdown in the repository |
|---|---|---|---|---|
| [Warning Signs of Suicide](https://www.nimh.nih.gov/health/publications/warning-signs-of-suicide) | NIMH, 2025 | all | Public domain (credit NIMH) | yes |
| [mhGAP intervention guide: a job aid for non-specialist health professionals](https://applications.emro.who.int/docs/9789290224693-eng.pdf) | WHO EMRO, 2021 | Self-harm/suicide, pp. 91–101 | CC BY-NC-SA 3.0 IGO | yes |
| Preventing Suicide: The Role of High School Teachers ([sprc.org](https://sprc.org)) | SPRC, 2019 | all except references | Copies allowed with the copyright notice; adapting needs SPRC's permission | no |
| [Preventing suicide: a global imperative](https://www.who.int/publications/i/item/9789241564779) | WHO, 2014 | Executive summary to Key messages, pp. 9–76 | © WHO, all rights reserved | no |

`knowledge_base/sources/sources.json` lists each PDF's file name, its SHA-256 checksum, the pages
used and the font sizes that mark headings. The settings fit exactly one version of each PDF, so the
script skips a file whose checksum differs (a new edition under the same URL) instead of converting
it wrongly.

The conversion script and its settings in `sources.json` were written with the help of Claude
(Anthropic's AI assistant). The resulting markdown was checked by reading samples of each document,
not line by line.

#### Rebuilding the markdown

1. Download the PDFs from the links above into `knowledge_base/sources/`, under the file names given
   in `sources.json`.
2. Convert them (needs PyMuPDF, which is in `services/triage/requirements.txt`):

   ```bash
   python scripts/pdf_to_markdown.py                 # every source
   python scripts/pdf_to_markdown.py doc.pdf         # one source
   ```

   The script takes headings from font sizes, joins wrapped lines into paragraphs, keeps bullet
   lists and drops page headers, page numbers and chart labels.
3. Recreate the Chroma collection so the new files are ingested.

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
docker exec -it ollama ollama pull mistral
```

---

## API Endpoints

### Triage a Post

```http
POST /triage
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

* a human makes the final decision; the system only orders the work,
* evidence over speculation: every point names its source,
* the classifier is one piece of evidence, not the answer,
* a firm label with explicit counter-evidence, instead of an "uncertain" label,
* rules that can be measured (the review flag) live in code, not in the prompt.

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
No review flag

Classifier: suicidal (confidence 83.77%)
Second opinion: suicidal

Summary: The user has mentioned a specific date for ending their life, discussed suicide methods, and expressed hopelessness. However, the user also mentions positive emotions and seems to have some regret about previous suicidal thoughts, indicating a complex emotional state.
</pre>
---------

**Input**
<pre>
I dont know what to do anymore. I am a little confused. That installation still doesnt work and I dont want to spend more time for this crap.

</pre>

**Output**
<pre>
Review first: the second opinion disagrees with the classifier; similar cases are not all suicidal (non-suicidal, non-suicidal, non-suicidal)

Classifier: suicidal (confidence 32.11%)
Second opinion: non-suicidal

Summary: The user's expression of frustration and confusion about a computer installation does not appear to indicate a suicidal risk. The situation described seems more related to technical difficulties rather than emotional distress.
</pre>

---------



**Input**
<pre>
anyone can explain the meaning of these lyrics? Blessed be the tailors
The masks are cut to fit

Blessed be the woodworkers
The crosses and the gallows

Blessed be the forgers of iron
And the spikes and the barbwire

Blessed be the stone cutters
It took a quarry to bury the dreams

Blessed be the misery, the filth, the discord and the horror
Blessed be the lies, the guilt, the fear, the woe and the betrayal
For these ones didn't need any outside source
For these ones come from within"
</pre>

**Output**
<pre>
Review first: the second opinion disagrees with the classifier; the classifier is undecided (confidence 28% < 30%); similar cases are not all non-suicidal (non-suicidal, non-suicidal, suicidal)

Classifier: non-suicidal (confidence 28.02%)
Second opinion: suicidal

Summary: The lyrics describe a sense of hopelessness and emotional pain, and share themes common in suicide-related texts. However, they do not express a clear intention or plan to harm oneself.
</pre>