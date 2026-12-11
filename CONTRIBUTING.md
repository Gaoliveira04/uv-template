# Contributing

Contributions are welcome, and they are greatly appreciated! Every little bit helps, and credit will always be given.

You can contribute in many ways:

## Types of Contributions

### Report Bugs

Report bugs at https://github.com/Gaoliveira04/uv-template/issues.

If you are reporting a bug, please include:

- The template version (`_commit` in the generated project's `.copier-answers.yml`) and your Copier version.
- The answers that matter (an excerpt of `.copier-answers.yml`).
- Detailed steps to reproduce the bug, and what the rendered project did.

### Fix Bugs

Look through the GitHub issues for bugs (label `bug`).

### Implement Features

Look through the GitHub issues for features (label `enhancement`). A new Copier question or generated file needs a test in `tests/test_template.py` and a line in the README.

### Submit Feedback

The best way to send feedback is to file an issue at https://github.com/Gaoliveira04/uv-template/issues.

If you are proposing a feature:

- Explain in detail how it would work.
- Keep the scope as narrow as possible, to make it easier to implement.
- Remember that this is a volunteer-driven project, and that contributions are welcome :)

## Get Started!

Ready to contribute? Here's how to set up the template for local development. You need [uv](https://docs.astral.sh/uv/) and [just](https://github.com/casey/just).

1. Fork the `uv-template` repo on GitHub.
2. Clone your fork locally:

   ```sh
   git clone git@github.com:your_name_here/uv-template.git
   ```

3. Install the dev environment:

   ```sh
   cd uv-template/
   just sync
   ```

4. Create a branch off `main`, named `<type>/<issue>-<slug>` (or `<type>/<slug>` without an issue):

   ```sh
   git switch main && git switch -c feat/12-short-description
   ```

   Now you can make your changes. Template files live in `template/`, the questions in `copier.yml`.

5. Render your working tree and look at the result:

   ```sh
   just demo                       # renders into /tmp/template-demo
   just demo -d include_cli=false  # extra args go to copier
   ```

6. Check that your changes pass linting and the tests. The tests render the template with default and flipped answers and run each generated project's own gate:

   ```sh
   just check
   ```

   Or run a subset of tests:

   ```sh
   just test -k zizmor
   ```

7. Commit with a [Conventional Commit](https://www.conventionalcommits.org) message:

   ```sh
   git add <files>
   git commit -m "feat(copier): add a python_max question"
   ```

8. Push your branch and open a pull request into `main`.

## Pull Request Guidelines

Before you submit a pull request, check that it meets these guidelines:

1. The pull request should include tests in `tests/test_template.py`.
2. If the pull request adds or changes a question, workflow or recipe, the README should be updated.
3. `just check` should pass. CI runs the same on every pull request.

## Releasing a New Version

On a clean, up-to-date `main`, run `just release X.Y.Z`. It runs `just check`, then tags `vX.Y.Z`. Push the tag. Each generated project's Template update workflow then opens an issue, and `copier update` picks it up.

## Code of Conduct

Please note that this project is released with a [Contributor Code of Conduct](CODE_OF_CONDUCT.md). By participating in this project you agree to abide by its terms.
