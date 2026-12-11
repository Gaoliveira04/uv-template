# Security Policy

## Reporting a Vulnerability

If you find a security vulnerability in uv-template, or in the projects it generates, please report it through [GitHub's private vulnerability reporting](https://github.com/Gaoliveira04/uv-template/security/advisories/new). This keeps the details private while we work on a fix.

Please include:

- What you found and how to reproduce it
- Which template version (tag or commit) you're using
- Any relevant logs or output (redact secrets)

## Security Measures

This repository, and every project generated from it, ships with security hardening:

- **Zizmor** audits GitHub Actions workflows for excessive permissions, unpinned actions, credential exposure, and cache poisoning risks. It runs in this repo's CI, and the tests run it on the rendered workflows too
- **Renovate** keeps this repo's action SHAs and tool pins current, including those inside the `.jinja` templates, with a 7-day minimum release age. Generated projects use **Dependabot** with a 7-day cooldown
- **All actions pinned by SHA** with version comments, not floating tags
- **Minimal workflow permissions** (read-only `contents` at the top level, write scopes granted per job)
- **`persist-credentials: false`** on checkout steps to prevent token leakage

## Response Times

This is a volunteer-maintained open source project. Security reports are taken seriously, but there are no guaranteed response times.

## Supported Versions

Security fixes are applied to the latest tag on the `main` branch. There is no backport policy for older versions. Run `copier update` in generated projects to pick them up.
