INPUT TEXT
Raw user text: {text}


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

First collect the evidence in both directions, then decide. Answer with one JSON object and nothing
else, with the fields in this order:

{{
  "signs_of_risk": [
    {{"point": "a short statement", "source": "text"}}
  ],
  "signs_against_risk": [
    {{"point": "a short statement", "source": "case 2"}}
  ],
  "label": "suicidal or non-suicidal",
  "summary": "two or three sentences for the moderator"
}}

- signs_of_risk: points that suggest the post indicates suicidal risk, strongest first.
- signs_against_risk: points that suggest it does not, strongest first.
- Look for points in both directions in every source. Each historical case is a point: a suicidal case
  that is similar in situation goes into signs_of_risk, a non-suicidal one into signs_against_risk.
  The situation the text describes is a point too.
- source: exactly one of "text", "model signals", "case 1", "case 2", "case 3",
  "document 1", "document 2", "document 3", "dataset insights".
- label: "suicidal" or "non-suicidal", decided only now, by weighing the two lists.
- summary: your conclusion and the main reason for it, in plain words.
