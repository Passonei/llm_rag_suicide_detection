INPUT TEXT
Raw user text: {text}


PREDICTION

Label:
{prediction}

Confidence:
{confidence}

-----------------------

MODEL SIGNALS

Negative Sentiment:
{negative_sentiment}

Neutral Sentiment:
{neutral_sentiment}

Positive Sentiment:
{positive_sentiment}

Length:
{length}

Keywords:
{keywords}

-----------------------

DATASET INSIGHTS

{dataset_insights}

-----------------------

SIMILAR HISTORICAL CASES

{historical_cases}

-----------------------

EXPERT KNOWLEDGE

{expert_knowledge}

-----------------------

TASK

Generate an evidence-based explanation.

Structure your response using the following sections:

# Prediction Summary

Brief summary of the prediction.

# Evidence Supporting the Prediction

List the strongest signals supporting the prediction.

# Conflicting or Weak Evidence

List signals that weaken or contradict the prediction.

# Contextual Evidence Assessment

Briefly:

* Explain which dataset observations are relevant.
* Explain similarities and differences between the retrieved historical cases and the current case.
* Assess whether the classifier prediction is supported, contradicted, or not addressed by the retrieved expert knowledge.

# Final Assessment

Provide a conclusion that reflects the dominant direction of the evidence. Minor uncertainty should not override the main evidence-based assessment.
