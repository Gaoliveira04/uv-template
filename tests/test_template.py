"""Render the template with copier and check that the generated project works."""

import json
import shutil
import subprocess
import zipfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml
from copier import run_copy, run_update

ROOT: Path = Path(__file__).resolve().parents[1]

GATE: tuple[str, ...] = ("just", "check")
DOCS_GATE: tuple[str, ...] = ("uv", "run", "--locked", "zensical", "build", "--clean")

REQUIRED: list[str] = [
    "src/demo_app/py.typed",
    "CLAUDE.md",
    "AGENTS.md",
    "CITATION.cff",
    "LICENSE",
    ".editorconfig",
    ".claude/rules/superpowers.md",
    ".github/labels.json",
    ".github/ISSUE_TEMPLATE/task.yml",
    ".github/rulesets/dev.json",
    ".github/rulesets/main.json",
    ".github/rulesets/release-tags.json",
    ".github/workflows/template-update.yml",
    "docs/index.md",
    "zensical.toml",
]

FLIPPED: dict[str, object] = {
    "include_cli": False,
    "visibility": "public",
    "branch_model": "trunk",
    "python_min": "3.12",
    "license": "Apache-2.0",
    "include_docs": False,
    "include_claude": False,
    "include_project_board": False,
}

NO_CLI: dict[str, object] = {"include_cli": False}


def generate(dst: Path, overwrite: bool = False, **data: object) -> None:
    """Render the template into `dst` with demo answers, overridden by `data`."""
    run_copy(
        src_path=str(object=ROOT),
        dst_path=dst,
        data={
            "project_name": "demo-app",
            "github_user": "demo-user",
            "author_name": "Demo Author",
            "author_email": "demo@example.com",
            **data,
        },
        defaults=True,
        overwrite=overwrite,
        vcs_ref="HEAD",
        unsafe=True,
        quiet=True,
    )


@pytest.fixture(scope="module")
def project(tmp_path_factory) -> Callable[..., Path]:
    """Render once per distinct answers; shared, so tests may only add git-ignored files."""
    renders: dict[tuple[tuple[str, Any], ...], Path] = {}

    def _project(**data: object) -> Path:
        key: tuple[tuple[str, object], ...] = tuple(sorted(data.items()))
        if key not in renders:
            renders[key] = tmp_path_factory.mktemp("project")
            generate(dst=renders[key], overwrite=False, **data)
        return renders[key]

    return _project


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run git in `cwd` and return the result, even on failure."""
    return subprocess.run(
        args=["git", *args], cwd=cwd, capture_output=True, text=True, check=False
    )


def run(cwd: Path, *args: str) -> None:
    """Run a command in `cwd`; fail the test with its output if it exits non-zero."""
    result: subprocess.CompletedProcess[str] = subprocess.run(
        args=args, cwd=cwd, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, " ".join(args) + "\n" + result.stdout + result.stderr


def job_names(workflows: Path) -> set[str]:
    """Job display names as GitHub reports them, with the test matrix expanded."""
    names: set[str] = set()
    for wf in workflows.glob(pattern="*.yml"):
        for job in yaml.safe_load(stream=wf.read_text())["jobs"].values():
            versions = job.get("strategy", {}).get("matrix", {}).get("python-version")
            names |= (
                {
                    job["name"].replace("${{ matrix.python-version }}", v)
                    for v in versions
                }
                if versions
                else {job["name"]}
            )
    return names


@pytest.mark.parametrize(argnames="data", argvalues=[{}, NO_CLI], ids=["cli", "no-cli"])
def test_generated_project_works(project, data):
    """Both CLI variants are locked, pass `just check` and build their docs."""
    dst: Path = project(**data)
    assert (dst / "uv.lock").exists()
    assert (dst / "src/demo_app/cli").exists() is data.get("include_cli", True)
    run(dst, *GATE)
    run(dst, *DOCS_GATE)


def test_flipped_options_work(project):
    """Non-default answers change the right files and still pass the gate.

    CodeQL is added, the Python floor rises, and docs, Claude files, the
    `dev` ruleset and the `dev` branch are dropped.
    """
    dst: Path = project(**FLIPPED)
    assert (dst / ".github/workflows/codeql.yml").is_file()
    assert (
        '["3.12", "3.13", "3.14"]' in (dst / ".github/workflows/test.yml").read_text()
    )

    for path in [
        "docs",
        "zensical.toml",
        ".github/workflows/docs.yml",
        ".claude",
        "CLAUDE.md",
        "AGENTS.md",
    ]:
        assert not (dst / path).exists(), path

    rulesets: list[str] = sorted(p.name for p in (dst / ".github/rulesets").iterdir())
    assert rulesets == ["main.json", "release-tags.json"]
    assert git(dst, "rev-parse", "-q", "--verify", "refs/heads/dev").returncode != 0
    run(dst, *GATE)


def test_defaults_and_license_none_drop_their_files(project):
    """Private repos get no CodeQL workflow and `license=none` gets no LICENSE."""
    assert not (project() / ".github/workflows/codeql.yml").exists()
    assert not (project(license="none") / "LICENSE").exists()


def test_minimal_preset_flips_defaults(project):
    """`preset=minimal` defaults the CLI, docs and project board off, but keeps Claude files."""
    dst: Path = project(preset="minimal")
    answers: Any = yaml.safe_load(stream=(dst / ".copier-answers.yml").read_text())
    for key in ["include_cli", "include_docs", "include_project_board"]:
        assert answers[key] is False, key
    assert answers["include_claude"] is True
    assert not (dst / "docs").exists()


@pytest.mark.parametrize(argnames="data", argvalues=[{}, NO_CLI], ids=["cli", "no-cli"])
def test_wheel_has_typed_marker_and_entry_point(project, data):
    """The wheel ships `py.typed`, plus a console script only with the CLI."""
    dst: Path = project(**data)
    run(dst, "uv", "build", "--wheel", "--out-dir", "dist")
    (wheel,) = (dst / "dist").glob("*.whl")
    with zipfile.ZipFile(file=wheel) as zf:
        names: set[str] = set(zf.namelist())
        assert "demo_app/py.typed" in names
        if data.get("include_cli", True):
            entry_points: str = zf.read(
                name="demo_app-0.1.0.dist-info/entry_points.txt"
            ).decode()
            assert "demo_app = demo_app.cli:main" in entry_points
        else:
            assert "demo_app-0.1.0.dist-info/entry_points.txt" not in names


@pytest.mark.parametrize(
    argnames="data", argvalues=[{}, FLIPPED], ids=["default", "flipped"]
)
def test_rendered_workflows_pass_zizmor(project, data):
    """zizmor passes the workflows rendered from default and flipped answers."""
    run(project(**data), "uvx", "zizmor==1.32.0", ".github/workflows")


@pytest.mark.parametrize(
    argnames=("option", "value", "message"),
    argvalues=[
        *(
            ("package_name", name, "lowercase Python identifier")
            for name in ["Bad-Name", "1abc", "has space", "class", "import"]
        ),
        ("project_name", "My App", "valid distribution name"),
        ("project_name", "my-app-", "valid distribution name"),
        ("description", 'A "fast" tool', "Must not contain"),
        ("author_name", "A\\B", "Must not contain"),
    ],
)
def test_invalid_answers_are_rejected(tmp_path, option, value, message):
    """Copier refuses bad names and quotes or backslashes in free-text answers."""
    with pytest.raises(expected_exception=ValueError, match=message):
        generate(dst=tmp_path, **{option: value})


def test_generated_repo_layout(project):
    """A fresh render has the required files and a clean git setup.

    One commit on `main`, `dev` at the same commit, nothing uncommitted,
    superpowers plans ignored, and the base labels defined.
    """
    dst: Path = project()
    for path in REQUIRED:
        assert (dst / path).is_file(), path
    assert git(dst, "branch", "--show-current").stdout.strip() == "main"
    assert git(dst, "rev-list", "--count", "HEAD").stdout.strip() == "1"
    assert git(dst, "rev-parse", "dev").stdout == git(dst, "rev-parse", "HEAD").stdout
    assert git(dst, "status", "--porcelain").stdout == ""
    plan = "docs/superpowers/plans/x.md"
    assert git(dst, "check-ignore", "-q", plan).returncode == 0
    labels: Any = json.loads(s=(dst / ".github/labels.json").read_text())
    assert {"bug", "epic", "docs"} <= {label["name"] for label in labels}


@pytest.mark.parametrize(
    argnames=("data", "merge_methods"),
    argvalues=[
        ({}, {"dev": "squash", "main": "merge"}),
        (FLIPPED, {"main": "squash"}),
    ],
)
def test_rulesets_match_workflows_and_branch_model(project, data, merge_methods):
    """Required checks name real workflow jobs; merge methods match the branch model."""
    dst: Path = project(**data)
    jobs: set[str] = job_names(workflows=dst / ".github/workflows")
    for name, method in merge_methods.items():
        ruleset: Any = json.loads(s=(dst / f".github/rulesets/{name}.json").read_text())
        rules: dict[str, Any] = {
            r["type"]: r.get("parameters") for r in ruleset["rules"]
        }
        checks: set[Any] = {
            check["context"]
            for check in rules["required_status_checks"]["required_status_checks"]
        }
        assert checks, name
        assert checks <= jobs, f"{name}: {checks - jobs} are not workflow jobs"
        assert rules["pull_request"]["allowed_merge_methods"] == [method], name


def test_copy_over_existing_repo_keeps_user_files(tmp_path):
    """`copy --overwrite` keeps user-owned files and replaces template-managed ones."""
    generate(dst=tmp_path)
    init = tmp_path / "src/demo_app/__init__.py"
    readme = tmp_path / "README.md"
    init.write_text('"""Mine."""\n')
    readme.write_text("# Mine\n")
    (tmp_path / "justfile").write_text("stale:\n    true\n")
    generate(dst=tmp_path, overwrite=True)
    assert init.read_text() == '"""Mine."""\n'
    assert readme.read_text() == "# Mine\n"
    assert "ship:" in (tmp_path / "justfile").read_text()


def test_changelog_ends_with_one_newline(tmp_path):
    """git-cliff pads the file; the end-of-file-fixer hook would otherwise fail release-prepare."""
    generate(dst=tmp_path)
    commit = (
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@t",
        "commit",
        "-qn",
        "--allow-empty",
    )
    for message in ("feat: x", "Merge pull request #1 from a/b", "loose words"):
        assert git(tmp_path, *commit, "-m", message).returncode == 0
    result = subprocess.run(
        args=["just", "changelog"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    text = (tmp_path / "CHANGELOG.md").read_text()
    assert text.endswith("\n") and not text.endswith("\n\n")
    assert "feat" not in text and "X" in text
    assert "Merge pull request" not in text and "oose words" not in text
    assert "parse error" not in result.stderr


IDENT: tuple[str, ...] = ("-c", "user.name=t", "-c", "user.email=t@t")


def commit_all(cwd: Path, message: str) -> None:
    """Stage everything and commit without hooks (the generated repo blocks commits on main)."""
    assert git(cwd, "add", "-A").returncode == 0
    assert git(cwd, *IDENT, "commit", "-qn", "-m", message).returncode == 0


@pytest.mark.parametrize(
    argnames="data", argvalues=[{}, FLIPPED], ids=["default", "flipped"]
)
def test_copier_update_applies_template_changes(tmp_path, data):
    """A new template tag reaches an existing project and keeps the project's own edits."""
    tpl, proj = tmp_path / "tpl", tmp_path / "proj"
    ignore = shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache")
    shutil.copytree(src=ROOT, dst=tpl, ignore=ignore)
    assert git(tpl, "init", "-q").returncode == 0
    commit_all(tpl, "v1")
    assert git(tpl, "tag", "v0.1.0").returncode == 0

    run_copy(
        src_path=str(object=tpl),
        dst_path=proj,
        data={
            "project_name": "demo-app",
            "github_user": "demo-user",
            "author_name": "Demo Author",
            "author_email": "demo@example.com",
            **data,
        },
        defaults=True,
        vcs_ref="v0.1.0",
        unsafe=True,
        quiet=True,
    )
    (proj / "README.md").write_text("# Mine\n")
    commit_all(proj, "local edit")

    with (tpl / "template/CONTRIBUTING.md.jinja").open(mode="a") as f:
        f.write("\nUPDATE-MARKER\n")
    commit_all(tpl, "v2")
    assert git(tpl, "tag", "v0.1.1").returncode == 0
    run_update(dst_path=proj, overwrite=True, unsafe=True, defaults=True, quiet=True)

    assert "UPDATE-MARKER" in (proj / "CONTRIBUTING.md").read_text()
    assert (proj / "README.md").read_text() == "# Mine\n"
    answers = yaml.safe_load(stream=(proj / ".copier-answers.yml").read_text())
    assert answers["_commit"] == "v0.1.1"
    assert answers["_src_path"] == str(tpl)


@pytest.mark.parametrize(
    argnames=("branch_model", "base"),
    argvalues=[("gitflow", "dev"), ("trunk", "main")],
)
def test_release_prepare_pushes_release_branch(tmp_path, branch_model, base):
    """release-prepare runs on the base branch, bumps the version, writes the changelog and pushes (to a local origin)."""
    origin, proj = tmp_path / "origin.git", tmp_path / "proj"
    assert git(tmp_path, "init", "-q", "--bare", str(origin)).returncode == 0
    generate(dst=proj, branch_model=branch_model)
    for args in (
        ("remote", "add", "origin", str(origin)),
        ("push", "-q", "origin", "main"),
        ("switch", "-q", base),
    ):
        assert git(proj, *args).returncode == 0, args
    assert (
        git(proj, *IDENT, "commit", "-qn", "--allow-empty", "-m", "feat: x").returncode
        == 0
    )
    assert git(proj, "push", "-q", "-u", "origin", base).returncode == 0

    run(proj, "just", "--yes", "release-prepare", "0.1.0")

    assert git(origin, "rev-parse", "--verify", "release/v0.1.0").returncode == 0
    assert git(proj, "status", "--porcelain").stdout == ""
    assert 'version = "0.1.0"' in (proj / "pyproject.toml").read_text()
    assert (proj / "CHANGELOG.md").read_text().endswith("- X\n")


def test_release_prepare_rejects_leading_v(project):
    """`v1.2.3` would make a `vv1.2.3` branch and changelog link; the guard runs first, so nothing changes."""
    result = subprocess.run(
        args=["just", "--yes", "release-prepare", "v0.1.0"],
        cwd=project(),
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0
    assert "no leading v" in result.stdout + result.stderr
