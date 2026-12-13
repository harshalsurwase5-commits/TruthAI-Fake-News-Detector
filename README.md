# TruthAI — Fake News Detector
### An AI-Based System for Detecting and Explaining Misleading News

A local-first, text-based investigation application for the Generative and Agentic Artificial Intelligence Lab mini project at D. Y. Patil College of Engineering. This is a **new runnable implementation** aligned with the supplied Fake News Detector report, not the old deployed Render application.

## Start immediately (Windows)
1. Extract the ZIP completely. Open the `TruthAI` folder.
2. Double-click **`START_TRUTHAI.cmd`**. Python 3.10+ must be installed. No pip packages, npm installation, dataset download, or API key are needed for the default demo.
3. The launcher opens your browser. If it does not, open the URL printed in the terminal (usually `http://127.0.0.1:8000`). If SkillPath AI already occupies port 8000, TruthAI automatically uses another available local port.
4. Keep the terminal open while using the application. Ctrl+C stops the server.

Alternatively, in the VS Code terminal from the `TruthAI` folder:

```powershell
python launch.py
```

Use `py -3 launch.py` if Windows has the Python launcher but not the `python` command. Do not open `frontend/index.html` directly; it needs the local API.

## Demonstrate tomorrow
Open **Mixed article** in the demo playbook, click **Run investigation**, and select the second claim. You will see one supported claim, one contradicted claim, and one unverified claim in the interactive evidence tree. Open the NASA link if internet is available. Next try **Classifier example**, open **Model signals**, and explain its word-level contributions. Finally open **Model evaluation** to show the actual held-out metrics.

A detailed 3–4 minute demonstration and common viva questions are in [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md).

## What is implemented
- English headline/article input and safe validation; optional source URL is context only.
- TF-IDF features and a trained logistic-regression baseline using the actual LIAR short-claim benchmark.
- Article-level and per-sentence predictions, confidence indication, uncertainty band and model-term coverage.
- Clickable, zoomable and pannable investigation tree, with claim, model-signal and evidence nodes.
- Six exact-match NASA reference entries for demonstration. These are separate from the statistical classifier; the system does not automatically search the internet.
- Faithful term-level contributions to the model logit; separate writing-pattern cues (not proof of falsehood).
- Grounded local explanations and optional GPT-generated summary. No user article is sent to GPT; only numerical/decision summary data is sent if explicitly enabled.
- Verification links, local opt-in saved-case summaries (no stored article text), JSON result export, light/dark themes, responsive UI.
- Actual trained model artifact and reproducible training code, automated tests, deployment configuration.

## Architecture

```text
Browser (HTML / CSS / JavaScript)
        |
        v
Local HTTP API (Python stdlib) or Flask adapter
        |
        v
Validate + preprocess --> sentence extraction (max 8)
        |                        |
        v                        v
TF-IDF + Logistic Regression     Exact reference matching
        |                        |
        +----> grounded explanation <---- optional GPT summary
                       |
                       v
           Claim tree + model signals + verification guide
```

The workflow is a controlled sequence of modular operations, not a fully autonomous or collaborative multi-agent system. The offline explanation is deterministic, not a live LLM call. The report's optional transformer model (BERT) is not implemented in this version.

## Measured model results
Model: `liar-tfidf-lr-384-v1` — 384 selected unigram TF-IDF features, logistic regression, L2 regularization. Trained on the real LIAR dataset mirror. The six-way dataset is reduced to two classes: `true`/`mostly-true` = 0 and `false`/`barely-true`/`pants-fire` = 1. `half-true` is excluded. Exact duplicate claims (normalized case and whitespace) are removed across splits. Features are selected using training data only.

| Split | Claims |
|---|---:|
| Train | 8,136 |
| Validation | 1,031 |
| Held-out test | 1,013 |

| Held-out metric | Value |
|---|---:|
| Accuracy | 62.49% |
| Precision (positive class) | 62.99% |
| Recall (positive class) | 76.17% |
| F1 (positive class) | 68.95% |
| Macro F1 | 60.79% |

Confusion matrix (actual rows, predicted columns): `[[211,248],[132,422]]`. The more decisive subset (at least two distinct model terms and score outside the 40–60% uncertainty band) contains 353/1,013 claims, with 70.82% accuracy **on that subset only**. This is not an overall 70.82% accuracy claim. The 68 automated software tests are distinct from model accuracy.

The model is weak outside its historical US political training domain. The score is not calibrated factual certainty. It may miss negation, context, sarcasm, new topics and non-English text. The application does not label unknown articles definitively true or false. See [docs/MODEL_CARD.md](docs/MODEL_CARD.md).

## Optional Flask runtime (matches the report's backend)
The standard-library demo and Flask share the exact same analysis code and UI. The default demo has been executed in the build environment. Flask and hosted deployment need dependency installation and separate validation.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m backend.app
```

Open `http://127.0.0.1:8000`. Stop any other server occupying that port first, or set `$env:PORT="8001"`.

## Optional live GPT explanation
Do not put a key in source files or share one in GitHub. Set it in the terminal before starting the server. This feature sends only model decision, numeric risk score and evidence counts, not article text or the source URL. It cannot change classification or local evidence results. Live API requests may incur costs and require internet. This integration was tested with mock responses and failure cases, not with a real API key.

```powershell
$env:OPENAI_API_KEY="YOUR_API_KEY"
$env:OPENAI_MODEL="gpt-4.1-mini"
python launch.py
```

The optional GPT checkbox is enabled when a key is configured. Leave it unchecked for the offline demonstration. Do not configure a paid API key on a public deployment until authentication, rate limiting and cost controls are added.

## Reproduce training (optional)
The trained model is included; running the demo does **not** require this step. Raw LIAR text is not redistributed in this ZIP. The data download is explicit and verifies the Git blob hashes of the three source TSVs.

```powershell
python -m pip install -r requirements-train.txt
python train.py --download
```

The output defaults to `data/model_retrained.json` and does not overwrite the bundled model. Review its metrics before replacing `data/model.json`. `train.py` is an equivalent Python/SciPy reproduction of the original JavaScript training run; exact floating-point rounding may differ, and the full retraining script was not executed against the downloaded dataset in the sandbox because direct network access was blocked. See model card for the original procedure and hashes.

## Run the tests
```powershell
python -m unittest discover -s tests -v
```

Or double-click `RUN_TESTS.cmd`. Recorded results: 68 tests passed. For browser testing (optional):

```powershell
python -m pip install playwright
python -m playwright install chromium
# In a separate terminal, keep python launch.py --no-browser running.
python tests/browser_smoke.py --url http://127.0.0.1:8000
```

The actual HTTP server was tested. Direct browser navigation was blocked by the build environment's administrative policy, so frontend checks used actual Chromium rendering of the same HTML/CSS/JS and a bridge to real HTTP API responses; browser storage was shimmed in that harness. The normal browser smoke script above is included for laptop verification. See `docs/test-run.txt`, `docs/browser-test-run.txt`, and [docs/TEST_REPORT.md](docs/TEST_REPORT.md).

## Deployment
A `Dockerfile` and `render.yaml` are provided for the Flask adapter using Waitress. Deploying is optional; cloud runtime is not verified. Use a new repository or a clean folder rather than overwriting your SkillPath AI project. The app needs no database for server-side operation and does not store raw submitted articles.

## Project structure
```text
TruthAI/
  START_TRUTHAI.cmd         Windows launcher
  RUN_TESTS.cmd             Automated tests
  launch.py                 Zero-install startup
  backend/                  Model, analysis workflow, local server, Flask adapter
  frontend/                 Responsive UI, interactive graph and model card
  data/                     Trained model and exact-match evidence references
  train.py                  Reproducible training pipeline
  requirements*.txt         Optional Flask / training dependencies
  tests/                    Backend, real HTTP and browser tests
  docs/                     Demonstration, model card, screenshots and test logs
  Dockerfile, render.yaml    Optional deployment configuration
```

## References
- Wang, W. Y. (2017). *“Liar, Liar Pants on Fire”: A New Benchmark Dataset for Fake News Detection*. ACL. https://aclanthology.org/P17-2067/
- LIAR dataset mirror: https://github.com/cyu0330/Fakenews-dataset
- NASA Science, About the Planets: https://science.nasa.gov/solar-system/planets/
- NASA Science, Earth Facts: https://science.nasa.gov/earth/facts/
- OpenAI API reference: https://developers.openai.com/api/reference/chat-completions/overview

## Important limitation
This is an educational prototype for preliminary screening, not an automated truth authority. The fact-reference library is deliberately small; it does not cover breaking news. Always consult trustworthy independent sources before acting on or sharing a claim.
