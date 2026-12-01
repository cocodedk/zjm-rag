# 24 — zjm no longer reads or passes a TypeSafe key

Issue: #46, follow-up to spec 23. Since spec 23 nothing in zjm calls TypeSafe: every decision request goes through
OpenRouter with `OPENROUTER_API_KEY`. The TypeSafe key is still read, passed into every online container and reported
by `doctor`, so a key that zjm never uses is handed to the container and the texts still name it.

## Behaviour

- `bin/zjm` drops `typesafe_key()`, stops setting `TYPESAFE_API_KEY`, and passes only `-e OPENROUTER_API_KEY` (plus
  `JEV_MODEL` and `JEV_MODELS` as today) into online containers. A `TYPESAFE_API_KEY` in the caller's environment is
  not passed.
- `doctor` (`zjm_rag/core.py`) drops its `typesafe_key` check; its checks are `engine`, `age` and `openrouter_key`.
  `core.py`'s docstring and `ops.py`'s doctor description stop naming `TYPESAFE_API_KEY`.
- Texts: the README's requirements line (46), its setup `export TYPESAFE_API_KEY` line (148), its `zjm doctor` comment
  (232), its key-handling bullet (431) and its `docker run` example (467), and `SECURITY.md` lines 18-19, name only
  `OPENROUTER_API_KEY` and `openrouter.ai`.

## Acceptance tests

`python3 -m unittest discover -s tests -q` runs **exactly 192 tests**: the 193 earlier ones less
`tests/test_launcher.py`'s `TypesafeKeyTest` (one test, removed with the function it tests). Only these earlier tests
change, because they assert the TypeSafe key:

- `test_launcher.py:67`: the online line holds `-e OPENROUTER_API_KEY` and no `TYPESAFE_API_KEY`, with
  `TYPESAFE_API_KEY` set in the caller's environment.
- `test_http.py:64` and `test_mcp.py:59`: the check set is `{"engine", "age", "openrouter_key"}`.
- `test_cli.py` (lines 89, 96, 119, 122): no `typesafe_key` in the doctor result or its environment.
- `test_jev.py:19`: `setUp` no longer sets `TYPESAFE_API_KEY`.

Should any other earlier test fail, the builder reports it and does not edit it.

## Not the gate

After merge: the launcher's `docker run` line for an online `find` holds no `TYPESAFE_API_KEY`, and a real
`zjm-project find` still ranks.

## Out of scope

- Model names such as `~typesafe/jev-latest` (an OpenRouter model name, which stays valid).
- Earlier specs in `docs/lean/`.
- `zjm-project` setting `JEV_MODELS`, unranked results on failure (#45), the provider's reason in the error.
