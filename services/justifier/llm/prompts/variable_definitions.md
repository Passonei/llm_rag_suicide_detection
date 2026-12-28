VARIABLE DEFINITIONS

Text:
The text being analysed. A long text is shortened to its beginning and its end;
"[...]" marks where the middle part was left out. Do not interpret the marker itself.

Prediction:
Binary classifier output.

Confidence:
Probability assigned by the classifier. Difiened as distance from decision bound, set to 0.5.

Negative Sentiment:
Sentiment score in range [0,1].
Higher values indicate more negative emotional tone.

Neutral Sentiment:
Sentiment score in range [0,1].

Positive Sentiment:
Sentiment score in range [0,1].

Length:
Length of preprocessed text.

Keywords:
Three keywords retrived from the text.

Dataset Insights:
Observations discovered during analysis of the training dataset.
These observations describe trends in the dataset and should not be treated as direct evidence.

Historical Cases:
Semantically similar examples retrieved from historical training data.
Long cases are shortened in the same way as the text, marked with "[...]".

Expert Knowledge:
Retrieved information from expert sources such as WHO guidelines and reports.

Classifier features:
- Text embedded by TF-IDF vetorization,
- Compound sentiment campute by negative, neutral and positive sentiment, adjusted for the occurrence of help words in range [0, 1], 
- Length of preprocessed text.