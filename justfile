set shell := ["bash", "-euo", "pipefail", "-c"]

uv_run := "uv run --locked"
demo := "/tmp/template-demo"

[private]
default:
    @just --list


# Sync the template repo's dev environment
[group('deps')]
sync:
    uv sync --locked


# Render the template and run each generated project's gate; extra args pass through (just test -k cli)
[group('test')]
test *args:
    {{uv_run}} pytest -v {{args}}


# Lint, format-check and test, without modifying files
[group('quality')]
check:
    {{uv_run}} ruff format --check tests
    {{uv_run}} ruff check tests
    {{uv_run}} pytest -q

# Apply ruff fixes and formatting
[group('quality')]
fix:
    {{uv_run}} ruff check --fix tests
    {{uv_run}} ruff format tests


# Render the working tree (uncommitted changes included) into /tmp/template-demo; extra args go to copier (-d include_cli=false)
[group('template')]
demo *data:
    rm -rf {{demo}}
    uvx copier copy --trust --defaults --vcs-ref HEAD -d project_name=demo-app -d github_user=demo-user -d author_name="Demo Author" -d author_email=demo@example.com {{data}} "{{justfile_directory()}}" {{demo}}
    @echo "Rendered into {{demo}}"


# Tag the template so `copier update` in projects picks it up
[group('release')]
[confirm('Tag the current commit as a template release?')]
release version:
    test -z "$(git status --porcelain)" || { echo "working tree is not clean"; exit 1; }
    ! git rev-parse -q --verify "refs/tags/v{{version}}" >/dev/null || { echo "tag v{{version}} exists"; exit 1; }
    just check
    git tag -a "v{{version}}" -m "Template v{{version}}"
    @echo "Tagged v{{version}}. Push it if the template has a remote, then run 'copier update --trust' in each project."
