# Tomorrow's demonstration — TruthAI

## Before class
Extract the ZIP, double-click `START_TRUTHAI.cmd`, and leave the terminal open. Use the address printed by the launcher. Default mode works without internet or a key. Check these two tabs: New investigation and Model evaluation. Have this guide and screenshots available as a backup. Do not open `index.html` directly.

## 3–4 minute demonstration
**1. Introduction (30 sec)** — “Our project is Fake News Detector, branded TruthAI. Users paste a headline or article. We use NLP and a trained logistic regression model to provide preliminary screening, not a final truth verdict. Our main feature is an interactive claim investigation tree.”

**2. Evidence tree (60 sec)** — Click Mixed article and Run investigation. “The article is split into three statements. Green is supported by a local reference, red contradicts a local reference, and amber means there is no reference match.” Click Claim 2. “The claim says Jupiter is the smallest planet. Our NASA reference identifies Jupiter as the largest. Click the source to verify independently. Unrecognized claims remain unverified.” Show zoom controls.

**3. Actual ML prediction (45 sec)** — New investigation → Classifier example → Run investigation → Model signals. “The model uses TF-IDF and logistic regression. It learns word patterns from historical labelled claims. The red and green bars show contributions to the logit. These patterns are not evidence about the actual truth.” This example is an illustrative sentence, not a factual verified claim.

**4. Measured evaluation (45 sec)** — Click Model evaluation. “We trained on 8,136 labelled LIAR claims after filtering and evaluated on 1,013 held-out claims. The accuracy is 62.5%, positive-class F1 is 69%, and the confusion matrix shows errors. To avoid overconfident outputs, we abstain on unclear or insufficiently recognized text. We also executed 68 software tests.”

**5. Closing (30 sec)** — “This prototype is useful as a starting point for investigation. It does not automatically fact-check current news. Future work is live source retrieval, contextual transformer models, broader datasets and multilingual support.”

## Viva quick answers
- **Dataset?** LIAR by William Yang Wang (2017), binary subset with half-true excluded and exact duplicate claims removed. 8,136 train / 1,031 validation / 1,013 test.
- **Model?** TF-IDF unigram features + logistic regression; 384 features; weights were trained on the actual labelled dataset. We did not train BERT.
- **Why logistic regression?** Lightweight, fast on CPU, and term contributions can be inspected.
- **How is the model explainable?** Each recognized term contributes its normalized TF-IDF value multiplied by its learned coefficient. The intercept plus all contributions produces the logit; sigmoid yields the score.
- **Is accuracy 100%?** No. Held-out model accuracy is 62.49%. All 68 software tests passed; test pass rate is not model accuracy.
- **What makes this creative?** It separates a story into individual claims and displays clickable evidence and model branches. It separates factual reference matches from statistical predictions.
- **Where is GenAI?** Optional GPT explanation code receives only numerical/decision summaries. Local explanations are deterministic. The real API call has not been verified with a key.
- **Agentic AI?** Controlled modular workflow; not a fully autonomous or multi-agent system.
- **Backend?** Shared Python analysis engine, Flask adapter for the report architecture, and a no-dependency local HTTP server for reliable offline execution.
- **Does it search Google?** No. It generates search links for the user to open. Six curated NASA examples are exact-matched offline. No arbitrary URLs are fetched.
- **Can it verify any news?** No. It can screen English text and return uncertainty. It cannot reliably establish truth from text alone.
- **What about privacy?** Raw input is not stored by the server; saving summary history is opt-in, and the optional GPT call receives no raw article text or URL.
