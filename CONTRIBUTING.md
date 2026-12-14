# Contributing

Start with the [local setup](README.md#quick-start). Explain the design problem,
a synthetic example, and the expected result. For a rule change, name its
source and scope. Prefer configurable limits to hard-coded marketplace policy.

1. Branch from main. Keep examples synthetic; do not include brand artwork,
   real decks, client screenshots, fonts, private paths or credentials.
2. Add a regression test that exercises the user-visible result. Check both
   sides of a threshold. Reopen exported images to verify their contents.
3. Run `python -m unittest discover -s tests -v` and `git diff --check`.
   Check both READMEs and the relevant skill example. Update CHANGELOG.md.
4. Review `git status --short --ignored`, `git diff --cached --check` and
   `git diff --cached`. Check the commit identity before committing. The ignore
   rules are guardrails, not a confidentiality boundary. Keep local reports
   and any unapproved samples outside the checkout. State platform, Python version,
   observed results, remaining limitations and any license impact in the PR.

Contribute only material you can license under [MIT](LICENSE). Disclose
third-party dependencies and their licenses; do not vendor sample assets.
For private reports see [SECURITY.md](SECURITY.md).
