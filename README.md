# playwright-qa-framework

[![CI](https://github.com/Saarbz/playwright-qa-framework/actions/workflows/ci.yml/badge.svg)](https://github.com/Saarbz/playwright-qa-framework/actions/workflows/ci.yml)
[![Nightly regression](https://github.com/Saarbz/playwright-qa-framework/actions/workflows/nightly.yml/badge.svg)](https://github.com/Saarbz/playwright-qa-framework/actions/workflows/nightly.yml)

A test automation framework in Python, Playwright and pytest, covering a web shop UI ([SauceDemo](https://www.saucedemo.com)) and a REST API ([Restful Booker](https://restful-booker.herokuapp.com)).
It is built the way I would set up automation for a real team: layered, runs in parallel, runs in CI on every push, and leaves enough evidence behind (trace, video, screenshot, report) to debug a failure without rerunning it.
Both targets are public demo apps, so anyone can clone the repo and run the suite as is.

## Architecture

```mermaid
flowchart TD
    T[tests/ui, tests/api] --> F[tests/conftest.py<br/>fixtures: settings, logged-in page,<br/>API token, booking factory]
    F --> P[pages/<br/>page objects]
    F --> A[api/<br/>BookingClient + dataclass models]
    F --> C[config/settings.py<br/>env vars with demo defaults]
    P --> PW[Playwright browser]
    A --> RQ[Playwright APIRequestContext]
    PW --> S[SauceDemo]
    RQ --> R[Restful Booker]
    T -. on failure .-> O[test-results/: trace, video, screenshot<br/>allure-results/: report data]
```

| Layer | Responsibility |
|---|---|
| `tests/` | Test scenarios and assertions only. No selectors, no raw HTTP calls. |
| `tests/conftest.py` | Fixtures and test data. API test data is created per test and deleted afterwards. |
| `pages/` | One class per screen. Exposes locators and user actions, never asserts. |
| `api/` | `BookingClient` wraps the endpoints and returns the raw response, so tests can check error codes too. Models are plain dataclasses. |
| `config/` | Reads URLs and credentials from environment variables. Defaults point at the public demo apps. |

## Running locally

Requires Python 3.12+.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
playwright install chromium
pre-commit install
```

```bash
pytest                              # everything
pytest -m smoke                     # critical path only
pytest -m ui -n auto                # UI tests in parallel
pytest -m api -n 2                  # API tests, two workers
pytest -m ui --browser firefox      # another browser
pytest -m ui --headed --slowmo 300  # watch it run
```

Markers: `smoke`, `regression`, `ui`, `api`. They combine, e.g. `pytest -m "smoke and api"`.

To override the targets or credentials, copy `.env.example` to `.env` and set the variables in your shell or CI.

### Reports and failure artifacts

Every run writes Allure results to `allure-results/`. For a failed UI test, Playwright also keeps a trace, a video and a screenshot in `test-results/`.

```bash
playwright show-trace test-results/<test-folder>/trace.zip
allure serve allure-results          # needs the Allure CLI and Java
```

Allure groups failures into categories (`allure/categories.json`): locator timeouts, backend/network errors, assertion failures and test code errors. That way you can tell a product bug from an environment problem at a glance.

## CI

- **CI** (`.github/workflows/ci.yml`), on every push and pull request: ruff lint and format check, UI smoke tests in parallel, then the API tests. Artifacts are uploaded when something fails.
- **Nightly regression** (`.github/workflows/nightly.yml`): the full UI suite on Chromium, Firefox and WebKit, plus the API suite. The results are merged into one Allure HTML report, published as a workflow artifact.

## Design decisions

**Playwright over Selenium.** It waits for elements automatically, has a trace viewer that records every step, and one install gives three browser engines. It also has an HTTP client built in, so the API layer needs no extra dependency.

**Page objects don't assert.** Pages describe the screen and what a user can do on it. Whether the result is correct belongs to the test. This keeps pages reusable across positive and negative tests.

**Locators.** SauceDemo puts `data-test` attributes on its elements, so `get_by_test_id` is configured to use them. Products are found by their visible name inside the product row, not by generated ids.

**Test data.** API tests never rely on existing bookings. The public server is shared and resets periodically, so every test creates the bookings it needs through a factory fixture, and the fixture deletes them after the test.

**Documenting the API's actual behaviour.** Restful Booker returns `201` for a successful delete, and `200` with `{"reason": "Bad credentials"}` for a failed login. The tests assert what the service actually does and comment why, instead of assuming REST conventions.

**Flaky tests.** There are no automatic retries. A test that is known to be flaky gets an explicit `@pytest.mark.flaky(reruns=1)`. The rerun then shows up in the report, and the marker is a to-do to fix the test, not a way to hide it. A retry on every test would hide real intermittent bugs.

**Rate limits.** API tests run on two workers. Running against someone else's public server with `-n auto` would be bad manners and would also produce failures that have nothing to do with the tests.

## Project layout

```
api/                  BookingClient, Booking/BookingDates models
config/settings.py    environment-based settings
pages/                login, inventory, cart, checkout page objects
tests/ui/             login, catalog and cart, checkout
tests/api/            booking CRUD, auth, response contract
allure/               failure categories for the report
.github/workflows/    CI and nightly pipelines
```

## Roadmap

- Failure analysis module: classify failures from the Allure results and traces, with an optional LLM summary, exposed as an MCP tool.
- Attach the trace and screenshot directly to the Allure report.
- Publish the nightly Allure report to GitHub Pages with run history.
- The same framework in C# with Playwright for .NET and NUnit.
