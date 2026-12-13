# Model card — TruthAI baseline

**Identifier:** liar-tfidf-lr-384-v1

**Data source:** William Yang Wang, LIAR (2017), https://aclanthology.org/P17-2067/; text obtained from the public mirror https://github.com/cyu0330/Fakenews-dataset via authorized repository retrieval. Data files were not redistributed. SHA-1 Git blob IDs: train.tsv `04b34a7c5eb1ee026a61a99c92512754c1dacc6b`, valid.tsv `8d1fc7a75a9e77eb197aefd81113d9f24f175c40`, test.tsv `a53fa254e1aab00e9c4d2442248bd43ff103ad90`.

## Method
- Use claim text only, not speaker, party, subject or other metadata columns. The vocabulary can still contain political names and other indirect proxies.
- Collapse false, barely-true and pants-fire into positive class; true and mostly-true into negative class. Exclude half-true. Exact deduplication is applied sequentially across train, validation and test splits after lowercasing and whitespace normalization. Near duplicates may remain.
- English word tokenizer `[a-z][a-z0-9']{1,}`, fixed stopword list; no stemming. This may discard negation and harm semantic performance.
- Select up to 384 training vocabulary terms, minimum document frequency 10, ranked by observed-vs-expected class association among documents containing each term. Use raw term frequency times smoothed IDF `log((1+N)/(1+df))+1`, then L2-normalize.
- Train logistic regression using full-batch gradient descent, 350 epochs, step size 3, L2 penalty coefficient 0.001, initialized weights and intercept to zero. Quantize IDF at 1/1000 and weights/bias at 1/4000. The portable artifact is JSON, with little-endian uint16 IDF and int16 coefficients packed as base64; no untrusted pickle is loaded.
- Actual original training and evaluation were executed on the complete retrieved TSVs using JavaScript numerical code. `train.py` reproduces this procedure with NumPy/SciPy; full Python retraining has not been verified in this restricted environment. The Python inference model is tested against expected predictions.
- Binary metrics use 0.5 threshold for all retained claims, including those with no recognized terms. The interactive screening abstains if fewer than two distinct recognized terms or if 0.4 < score < 0.6. Thresholds are heuristics, not validated calibration.

## Evaluation
| Split | N | Accuracy | Positive precision | Positive recall | Positive F1 | Macro F1 |
|---|---:|---:|---:|---:|---:|---:|
| Train | 8136 | 66.59% | 66.35% | 80.06% | 72.56% | 64.93% |
| Validation | 1031 | 67.22% | 69.74% | 79.08% | 74.12% | 64.71% |
| Test | 1013 | 62.49% | 62.99% | 76.17% | 68.95% | 60.79% |

Test: TN 211, FP 248, FN 132, TP 422. Test majority-class baseline = 554/1013 = 54.69%. Test abstention subset = 353/1013, 34.85% coverage; 250/353 = 70.82% accuracy among these selected claims. No cross-domain evaluation or calibration has been performed. Exact metrics are stored in the model artifact and shown in the interface.

## Reference layer (not benchmark accuracy)
Six static, exact-match educational examples were authored from NASA's planet and Earth fact pages. References cover planet count, Jupiter's size and Earth's natural Moon. They were not used to train the classifier and are separate from its statistical score. Unknown or non-exact claims remain unverified. No live retrieval, entity credibility scoring, semantic entailment, or current-news verification is implemented. Manual search links do not count as retrieved evidence.

## Intended use and risks
Educational screening of English text. The model is not a truth classifier for arbitrary news, not an authority on political claims, and not suitable for automatic moderation or high-stakes decisions. False positives and false negatives are frequent. Historical political vocabulary, small features, incomplete context, negation, and domain shift are major limitations. Do not treat model score as probability that an article is factually false. Source URL is unverified user context, never fetched by this application. Optional GPT is for explanation only and can be wrong; source-backed statuses are determined by the fixed reference layer.
