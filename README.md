# model-card-check

[![CI](https://github.com/Edemckb/model-card-check/actions/workflows/ci.yml/badge.svg)](https://github.com/Edemckb/model-card-check/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

`model-card-check` is a small, dependency-free CLI for reviewing Hugging Face model cards before publication.

It catches missing metadata, incomplete documentation sections, placeholder text, and common discoverability issues. The output is designed for both local use and continuous integration.

This is an independent community project and is not affiliated with or endorsed by Hugging Face.

## Why this exists

Model cards are part documentation, part operational contract. It is easy to publish a model while leaving out its license, limitations, intended uses, or evaluation context. This tool makes those omissions visible without uploading content or calling an external service.

## Install

```bash
python -m pip install .
```

## Usage

```bash
model-card-check README.md
model-card-check --strict README.md
model-card-check --json models/*/README.md
```

`--strict` returns a non-zero status for warnings as well as errors, making it useful in CI.

## Checks

- YAML front matter exists and is closed
- a license is declared
- language, tags, and pipeline metadata are present
- model details, intended uses, limitations, and evaluation are documented
- placeholder text has been removed
- an author, maintainer, or contact path is available

## Example output

```text
PASS examples/README.md (0 errors, 0 warnings)
```

## Design choices

- standard-library-only runtime
- no model uploads and no network access
- explainable findings with stable rule identifiers
- JSON output for automation

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
model-card-check --strict examples/README.md
```

## Roadmap

- configurable rule profiles
- SARIF output for code-scanning interfaces
- richer YAML parsing while preserving an offline mode

## License

MIT
