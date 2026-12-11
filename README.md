# uv-template

[![CI](https://github.com/Gaoliveira04/uv-template/actions/workflows/ci.yml/badge.svg)](https://github.com/Gaoliveira04/uv-template/actions/workflows/ci.yml)
[![Copier](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/copier-org/copier/master/img/badge/badge-grayscale-border.json)](https://github.com/copier-org/copier)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![ty](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ty/main/assets/badge/v0.json)](https://github.com/astral-sh/ty)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-yellow.svg)](https://conventionalcommits.org)
![Python](https://img.shields.io/badge/python-3.11%20%E2%80%93%203.14-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

An opinionated [Copier](https://copier.readthedocs.io) template for uv-based Python projects.

## Contents

- [Quickstart](#quickstart)
- [Copier questions](#copier-questions)
- [What you get](#what-you-get)
- [Keeping projects in sync](#keeping-projects-in-sync)
- [Contributing](#contributing)
- [License](#license)

## Quickstart

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), [just](https://github.com/casey/just), [prek](https://prek.j178.dev) and [gh](https://cli.github.com), then:

```bash
uvx copier copy --trust gh:Gaoliveira04/uv-template my-app
cd my-app
just gh-setup
just
```

## Copier questions

`preset` sets the defaults of the `include_*` questions. Each one is still asked.

### Project

| Question | Used for |
|---|---|
| `project_name` | Distribution and repo name (`my-app`) |
| `package_name` | Import name, defaults to `project_name` in snake_case |
| `description` | One line for `pyproject.toml`, the README and `CLAUDE.md` |

### Author and license

| Question | Used for |
|---|---|
| `author_name` | `pyproject.toml`, `LICENSE`, `CITATION.cff` |
| `author_email` | `pyproject.toml`, security and code-of-conduct contact |
| `license` | `MIT` (default), `Apache-2.0` or `none` |

### GitHub

| Question | Used for |
|---|---|
| `github_user` | User or organization hosting the repo (URLs, CODEOWNERS, docs) |
| `visibility` | `private` (default) or `public`, used by `just gh-setup`; `public` also adds the CodeQL workflow |
| `branch_model` | `gitflow` (default: `main` + `dev`) or `trunk` (`main` only) |
| `include_project_board` | Whether `just gh-setup` creates a project board (default `true`) |

### Python

| Question | Used for |
|---|---|
| `python_min` | Oldest supported Python: `3.11` (default) to `3.14`; sets `requires-python` and the CI matrix |

### Features

| Question | Used for |
|---|---|
| `preset` | `full` (default) or `minimal`: sets the defaults of `include_cli`, `include_docs` and `include_project_board` |
| `include_cli` | Adds the rich-click CLI, `python -m` entry point and CLI tests |
| `include_docs` | Zensical docs site and its Pages deploy (default `true`) |
| `include_claude` | `CLAUDE.md`, an `AGENTS.md` pointing to it, and `.claude/` workflow rules for AI agents (default `true`) |

## What you get

### Tooling

| Area | Tool | Notes |
|---|---|---|
| Package manager | [uv](https://docs.astral.sh/uv/) | An extremely fast Python package and project manager, written in Rust |
| Task runner | [just](https://github.com/casey/just) | An handy way to save and run project-specific commands |
| Linting | [ruff](https://docs.astral.sh/ruff/) | An extremely fast Python linter and code formatter, written in Rust |
| Type checking | [ty](https://docs.astral.sh/ty/) | An extremely fast Python type checker and language server, written in Rust |
| Layering | [import-linter](https://import-linter.readthedocs.io/) | Impose constraints on the imports between your Python modules. |
| Testing | [pytest](https://docs.pytest.org/) + [pytest-cov](https://pytest-cov.readthedocs.io/en/latest/) | An framework that makes it easy to write small tests, yet scales to support complex functional testing |
| CLI framework | [rich-click](https://ewels.github.io/rich-click/latest/) | Richly rendered command line interfaces in click. |
| Git hooks | [prek](https://prek.j178.dev) | A fast Git hook manager written in Rust, designed as a drop-in alternative to pre-commit, reimagined. |
| Changelog | [git-cliff](https://git-cliff.org) | `A highly customizable Changelog Generator that follows Conventional Commit specifications |
| Docs | [Zensical](https://zensical.org/) + [mkdocstrings](https://mkdocstrings.github.io/) | A modern static site generator by the Material for MkDocs team |

### Project files

| Path | What it is |
|---|---|
| `src/<package>/` | Typed package (`py.typed`) with a `version` module; `cli/` and `__main__.py` with `include_cli` |
| `tests/` | pytest suite (version, plus CLI tests with `include_cli`) |
| `docs/`, `zensical.toml` | Docs site with install, usage and API pages (`include_docs`) |
| `CHANGELOG.md`, `CITATION.cff` | Changelog regenerated at release; citation metadata kept in step with the version |
| `LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | Community files, filled in from your answers |
| `CLAUDE.md`, `AGENTS.md`, `.claude/rules/` | Instructions for AI coding agents (`include_claude`) |
| `.github/` | Workflows, Dependabot, rulesets, labels, issue forms (bug, feature, task), PR template, CODEOWNERS |

### GitHub repository

`just gh-setup` runs once per project. It creates the repo if there's no `origin`, then applies:

| Setting | What it does |
|---|---|
| Merge settings | Squash and merge commits allowed, rebase off; squash commits use the PR title and body; branches deleted on merge |
| `main-protection` ruleset | PRs only, no force-push or deletion, resolved review threads, required checks; merge commits (gitflow, for `dev` → `main`) or squash (trunk) |
| `dev-protection` ruleset | Same rules, squash only (gitflow only) |
| `release-tags` ruleset | `v*` tags can't be moved or deleted |
| Labels | From `.github/labels.json`; GitHub's unused defaults are removed |
| Private vulnerability reporting | Turned on for public repos, so the link in `SECURITY.md` works |
| Project board | Linked to the repo, with a Size field (`include_project_board`) |

Rulesets are created once and skipped if they exist.

### Workflows

#### PR checks (required by the rulesets)

| Workflow | Trigger | What happens |
|---|---|---|
| CI | Push/PR to protected branches | Ruff format and lint, import contracts, ty |
| Test | Push/PR to protected branches | pytest with coverage on each Python from `python_min` to 3.14 |
| Workflow security | Push/PR to protected branches | [zizmor](https://docs.zizmor.sh) audits the workflows |
| PR title | PR | Title must be a Conventional Commit (it becomes the squash commit) |
| Docs | PR to protected branches | Builds the site (`include_docs`) |

#### Security

| Workflow | Trigger | What happens |
|---|---|---|
| CodeQL | Push/PR to protected branches, weekly | Code scanning for Python (public repos only) |
| Dependabot | Weekly | `ci(deps)` and `build(deps)` PRs into the base branch for SHA-pinned actions and uv dependencies, 7-day cooldown |

#### Release and deploy

| Workflow | Trigger | What happens |
|---|---|---|
| Release | `v*` tag | Checks the tag matches the version, builds, publishes to PyPI via [Trusted Publishing](https://docs.pypi.org/trusted-publishers/) with [attestations](https://docs.pypi.org/attestations/) (opt-in), creates a GitHub Release with git-cliff notes |
| Docs | Push to `main` | Deploys the site to GitHub Pages (`include_docs`) |

#### Maintenance

| Workflow | Trigger | What happens |
|---|---|---|
| Template update | Weekly, manual | Opens an issue when the template has a newer tag |

## Keeping projects in sync

Files you own (`README.md`, `CHANGELOG.md`, `CLAUDE.md`, `AGENTS.md`, `CITATION.cff`, `docs/*.md`, `src/**`, `tests/**`) are never overwritten. Everything else is merged.

### Updating a project

When this template gets a new tag, the Template update workflow in each project opens an issue.

```bash
git switch -c chore/template-update dev   # or main with trunk
uvx copier update --trust
```

### Adopting it in an existing project

```bash
cd existing-repo
uvx copier copy --trust --overwrite gh:Gaoliveira04/uv-template .
git diff
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the dev setup and PR guidelines. 

## License

Distributed under the MIT License. See [MIT License](LICENSE) for more information.
