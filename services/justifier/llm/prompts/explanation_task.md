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

# Evidence Contradicting the Prediction

List signals that weaken or contradict the prediction.

# Relevant Dataset Insights

Explain which dataset observations are relevant.

# Similar Historical Cases

Explain similarities and differences between the retrieved cases and the current case.

# Expert Knowledge

Assess whether the classifier prediction is supported, contradicted, or not addressed by the retrieved expert knowledge.

Focus on evaluating the prediction, not on recommending actions or interventions.

# Uncertainty Analysis

Discuss conflicting evidence and uncertainty.

# Final Assessment

Provide a balanced conclusion based only on the supplied evidence.