# deepseek-code

Production-grade project scaffold focused on reliability, maintainability, and fast onboarding.

[![CI](https://img.shields.io/github/actions/workflow/status/yksanjo/deepseek-code/ci.yml?branch=main&label=ci)](https://github.com/yksanjo/deepseek-code/actions)
![License](https://img.shields.io/github/license/yksanjo/deepseek-code)
![Last Commit](https://img.shields.io/github/last-commit/yksanjo/deepseek-code)
![Repo Size](https://img.shields.io/github/repo-size/yksanjo/deepseek-code)

## Detailed Description

deepseek-code is maintained as an industry-grade software project with production-ready engineering practices.  
This repository includes documented setup, quality gates, operational guidance, and governance standards so contributors can safely build, test, and ship changes with confidence.

## Problem Statement

Describe the user or business problem this project solves, the target users, and expected outcomes.

## Solution Overview

Summarize the architecture, core modules, and runtime behavior at a high level.

## Key Features

- Clear project scope and intended use.
- Reproducible local development workflow.
- Test coverage and CI quality gates.
- Security and contribution policies.
- Deployment-ready repository structure.

## Repository Structure

```text
.
|-- src/                  # Core implementation
|-- tests/                # Automated test suites
|-- docs/                 # Design notes and operational docs
|-- .github/workflows/    # CI pipelines
|-- README.md
|-- LICENSE
|-- CONTRIBUTING.md
|-- SECURITY.md
|-- CODE_OF_CONDUCT.md
```

## Getting Started

### Prerequisites

- Git
- Project runtime/toolchain for this repo

### Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # or: pip install -e .[dev]
pytest
```

## Usage

### Set your API key

Get a key from https://platform.deepseek.com/ and store it once:

```bash
deepseek-code login    # prompts for your key and saves it to ~/.deepseek-code/config.json
deepseek-code logout   # removes the stored key
```

Alternatively, set the `DEEPSEEK_API_KEY` environment variable (it takes priority
over the stored key).

### Run

```bash
deepseek-code run                       # interactive mode
deepseek-code run "Fix the bug in auth.py"
deepseek-code run --trust "Run the tests"
deepseek-code run --yolo "Refactor the codebase"
```

## Quality Standards

- CI must pass before merge.
- Changes require tests for critical behavior.
- Security-sensitive changes should include risk notes.
- Keep pull requests focused and reviewable.

## Security

See `SECURITY.md` for responsible disclosure and handling guidelines.

## Contributing

See `CONTRIBUTING.md` for branching, commit, and pull request expectations.

## Roadmap

Track upcoming milestones, technical debt, and planned feature work.

## Support

Open a GitHub issue for bugs, feature requests, or documentation gaps.

## License

This project is released under the MIT License.
