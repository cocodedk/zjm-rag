# 23 — Decision models through OpenRouter only, in an order the caller can give

Issue: #46. Measured 2026-12-01: three of zjm's four decision models fail on every call, so each ranking makes three
failing calls before `microsoft/microsoft-decision-1`, a model nobody chose, answers:
`perplexity/pplx-decider-v1.1-27b` (HTTP 404, gone from OpenRouter), `jev-1.14.0` on TypeSafe's own API (HTTP 402,
the account has no credits since 2026-11-30) and `openai/gpt-6-luna-decisions` (HTTP 404). Jev answers through
OpenRouter as `~typesafe/jev-latest` (0.19 s), and `~perplexity/pplx-decider-latest` answered zjm's own ranking
request shape through OpenRouter (0.49 s). The owner decided on 2026-12-01 that decision models go through OpenRouter.

## Behaviour

- `zjm_rag/jev.py` sends every decision request to OpenRouter's Decisions API (`URL`) with `OPENROUTER_API_KEY`.
  `TYPESAFE_URL`, `TYPESAFE_JEV` and `route()` go. A model name is sent exactly as given, a `jev-*` or
  `typesafe/jev-*` name too.
- `DEFAULT_MODELS` is `("~perplexity/pplx-decider-latest",)`.
- `JEV_MODELS`, an environment variable read at each `post`, is a comma-separated, ordered model list. When it holds at
  least one name (names stripped of whitespace, empty items dropped), it replaces `DEFAULT_MODELS` as the list;
  otherwise `DEFAULT_MODELS` is the list. Nothing else in the selection changes: the `model` argument or CLI flag, then
  the request's `model`, then `JEV_MODEL`, then the list's first; a selected model that is in the list starts at its
  place and falls through the rest of the list in order; one that is not gets one attempt.
- `bin/zjm` passes `JEV_MODELS` into online containers the way it passes `JEV_MODEL`.
- `doctor` (`zjm_rag/core.py`) counts ranking as ready only with `OPENROUTER_API_KEY`; a TypeSafe key alone no longer
  makes it ready. Its `typesafe_key` check stays, with the rest of the TypeSafe key plumbing, for the next spec.
- Every text that says ranking goes to TypeSafe, or needs a TypeSafe key, says OpenRouter instead:
  README (the "Jev ranks" step, the privacy note under setup, the decision-model section with its list and routing,
  the egress bullet, the ranking row of the services table), `SECURITY.md` (lines 6 and 13), `website/llms.txt`
  (lines 3 and 7), `zjm_rag/guide.py:40`, `skills/zjm-rag/SKILL.md:36-37`, `skills/zjm-rag/scripts/zjm-project`
  (lines 12 and 195) and `jev.py`'s docstring. The README's decision-model section names `JEV_MODELS`.

## Acceptance tests

`python3 -m unittest discover -s tests -q` runs **exactly 193 tests**: the 191 earlier ones plus 2 new. Only these
earlier tests change, because they assert the old list, TypeSafe routing or a TypeSafe-only ready state:

- `test_jev.py`: `test_order_and_actual_returned_model` (order taken from a four-name `JEV_MODELS`, every call to
  `URL` with the OpenRouter key), `test_jev_goes_to_typesafe_others_to_openrouter` (becomes: `~typesafe/jev-latest`,
  `jev-1.14.0` and `~perplexity/pplx-decider-latest` each go to `URL` with the OpenRouter key, untranslated; no
  `OPENROUTER_API_KEY` gives `OPENROUTER_API_KEY is not set`), `test_precedence_and_custom_model_single_attempt`
  and `test_exhaustion_caps_and_redaction` (their fall-through counts come from a `JEV_MODELS` list).
- `test_find.py:155`: the default model sent is `~perplexity/pplx-decider-latest`.
- `test_cli.py:119`: a TypeSafe key alone does not make ranking ready.

The 2 new tests:

1. **The list.** `JEV_MODELS=" a, ,b ,c"` makes `post` try `a`, `b`, `c` in that order, each only after the one before
   fails; `JEV_MODEL=b` with that list tries `b` then `c`; an unset or blank `JEV_MODELS` sends
   `~perplexity/pplx-decider-latest` once.
2. **The launcher** passes `-e JEV_MODELS` to an online container when it is set, and not when it is unset.

Should any other earlier test fail, the builder reports it and does not edit it.

## Not the gate

The proof, after merge: a rebuilt image and one real `zjm find` in a project whose `decision model:` line names
Perplexity's decider, with no failed call before it.

## Out of scope

- `TYPESAFE_API_KEY` itself: `bin/zjm`'s `typesafe_key()` and `-e TYPESAFE_API_KEY`, doctor's `typesafe_key` check,
  `ops.py`'s doctor text, and the README and `SECURITY.md` lines about that key (next spec).
- `zjm-project` setting `JEV_MODELS` from jev-decisions' list (a later spec).
- Returning unranked results when ranking fails (#45), and the provider's reason in the error.
- Earlier specs in `docs/lean/`: they record what was built then.
