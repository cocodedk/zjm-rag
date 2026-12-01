# 25 — Four default decision models, from the jev-bench ranking

Issue: #46, follow-up to specs 23 and 24. Since spec 23, zjm's own list has one model, so a single failed call to
Perplexity's decider fails the whole search (#45). The owner decided on 2026-12-01: "put jev and other winner models
from ../jev-bench project result as fallback. 4 models max".

The jev-bench text ranking (runs `decisions-{noul,choice,score}-all-20261130`, 150 cases) and live checks on
2026-12-01, each with zjm's own ranking request through OpenRouter:

| Model | Score | Median | zjm request (2 files) | 70,000-token request |
|---|---|---|---|---|
| `~perplexity/pplx-decider-latest` | 150/150 | 265 ms | right | (262k context) |
| `~typesafe/jev-latest` | 149/150 | 218 ms | right | (262k context) |
| `nace-ai/drex-max` | 150/150 | 745 ms | right | right |
| `morph/reflex` | 150/150 | 271 ms | right | right |
| `baseten/mammoth-1` (not chosen) | 150/150 | 267 ms | right | HTTP 422, 16,000-token cap |

## Behaviour

- `DEFAULT_MODELS` in `zjm_rag/jev.py` is, in this order: `~perplexity/pplx-decider-latest`, `~typesafe/jev-latest`,
  `nace-ai/drex-max`, `morph/reflex`. Nothing else in the selection changes; `JEV_MODELS` still replaces the list.
- README: the decision-model section lists the four, in order, with one line saying they are the jev-bench winners of
  2026-11-30; the requirements line drops the stray "(Jev)" after `OPENROUTER_API_KEY`.

## Acceptance tests

`python3 -m unittest discover -s tests -q` runs **exactly 193 tests**: the 192 earlier ones plus 1 new in
`tests/test_jev.py`: with `JEV_MODELS` unset and every call failing, `post` tries the four default models once each,
in the order above, then raises. An earlier test that assumes a one-model default changes to match, and the builder
lists each one it changed; any other failing earlier test is reported, not edited.

## Not the gate

After merge: a real `zjm-project find` still ranks with Perplexity's decider first.

## Out of scope

- `zjm-project` handing zjm jev-decisions' list.
- Unranked results when every model fails (#45), and the provider's reason in the error.
- Earlier specs in `docs/lean/`.
