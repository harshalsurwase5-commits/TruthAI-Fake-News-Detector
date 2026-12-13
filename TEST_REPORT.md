# Execution and verification report

## Executed
- 68 Python `unittest` backend / workflow / HTTP tests passed. See `test-run.txt` for the actual run. Tests cover input validation, evidence matches, abstention, model inference, API errors, safe URL handling, prompt-injection-like input, mocked GPT responses and fallback, static assets and path traversal rejection.
- Actual HTTP server started; health, model metadata, static page and real analysis requests succeeded. The test suite uses a real local threaded HTTP server.
- JavaScript syntax checked using Node.
- Chromium UI harness executed 11 grouped checks using the same frontend source and actual HTTP API responses through a test bridge. It checked form validation, graph interaction, zoom, verification links, term contributions, model card, theme, responsive width and absence of page exceptions. The saved-summary history test used a storage shim because the bridge renders an inline page rather than a real localhost origin. See `browser-test-run.txt`.
- Actual application screenshots from the bridged Chromium run are in `screenshots/`.
- The model was trained and evaluated on separate actual LIAR splits. See `MODEL_CARD.md` and `data/model.json`.

## Not fully verified
- Direct browser navigation to localhost failed with `net::ERR_BLOCKED_BY_ADMINISTRATOR` in the build environment. Use `tests/browser_smoke.py` without `--bridge` on a laptop to test the normal browser origin and storage.
- Flask / Waitress adapter and cloud deployment require package installation, which was blocked by the build environment's network restrictions. The default stdlib server requires no packages.
- No live GPT API key was supplied; only simulated success, failure and no-key behaviors were tested.
- Full Python retraining against the raw TSVs not executed here; actual model training was executed via JavaScript with the retrieved data.
- Export download not verified in a real local browser, and Windows .cmd file not executed in Windows. The Python startup path is portable and tested.

The application is a working educational local prototype, not a production-grade misinformation detection service.
