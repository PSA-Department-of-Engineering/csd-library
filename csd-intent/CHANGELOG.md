# Changelog

All notable changes to this project will be documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v1.0.0...csd-intent-v1.1.0) (2026-11-30)


### Features

* **csd-intent:** read @Intent markers from Java test sources ([110f124](https://github.com/PSA-Department-of-Engineering/csd-library/commit/110f1246af344a090dfc23d1d452d772691ba354))

## [1.0.0](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.7.0...csd-intent-v1.0.0) (2026-10-15)


### ⚠ BREAKING CHANGES

* **csd-intent:** a review record is exactly {claim, verdict}, and a record carrying commit is refused. read_review takes the claim alone. ReviewResult and the JSON summary's review object carry claim, the digest.

### Features

* **csd-intent:** a review names the digest of the claim it judged ([#37](https://github.com/PSA-Department-of-Engineering/csd-library/issues/37)) ([2aa948f](https://github.com/PSA-Department-of-Engineering/csd-library/commit/2aa948f2b8f1c1708063b1b6aa537ee6e7ed9972))


### Documentation

* **csd-intent:** describe claim-digest review records ([#37](https://github.com/PSA-Department-of-Engineering/csd-library/issues/37)) ([7f1c560](https://github.com/PSA-Department-of-Engineering/csd-library/commit/7f1c56037584bb7685cf2ee6eb208a19047947a9))

## [0.7.0](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.6.0...csd-intent-v0.7.0) (2026-10-05)


### Features

* validate repository-owned claim reviews ([#34](https://github.com/PSA-Department-of-Engineering/csd-library/issues/34)) ([b253531](https://github.com/PSA-Department-of-Engineering/csd-library/commit/b2535314df4dd05d770966d87b7af443ce3b99c7))


### Bug Fixes

* compare complete specification content for review freshness ([#34](https://github.com/PSA-Department-of-Engineering/csd-library/issues/34)) ([f3b32c7](https://github.com/PSA-Department-of-Engineering/csd-library/commit/f3b32c77084276033974c26c5d67d5a23f125469))


### Documentation

* describe repository review attestation ([#34](https://github.com/PSA-Department-of-Engineering/csd-library/issues/34)) ([6d8494e](https://github.com/PSA-Department-of-Engineering/csd-library/commit/6d8494eb23b6e29d1a78c47c7907122b6147b493))

## [0.6.0](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.5.1...csd-intent-v0.6.0) (2026-09-22)


### Features

* **csd-intent:** the claim audit emits a machine-readable summary with --json ([#30](https://github.com/PSA-Department-of-Engineering/csd-library/issues/30)) ([6fca82f](https://github.com/PSA-Department-of-Engineering/csd-library/commit/6fca82f1b1aa05c9db24bc2f1cfa3b87a5fc1cdc))


### Bug Fixes

* **csd-intent:** the JSON summary survives unparseable YAML and keeps nested claims apart ([#30](https://github.com/PSA-Department-of-Engineering/csd-library/issues/30)) ([fce533f](https://github.com/PSA-Department-of-Engineering/csd-library/commit/fce533fa25c10250252ac4c588f75d5504e2e73a))

## [0.5.1](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.5.0...csd-intent-v0.5.1) (2026-09-16)


### Bug Fixes

* **docs:** ship the Copper identity addition ([f5634ad](https://github.com/PSA-Department-of-Engineering/csd-library/commit/f5634add86a45da3e5d0f1236a69b39f636993ed))

## [0.5.0](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.4.0...csd-intent-v0.5.0) (2026-08-31)


### Features

* **csd-intent:** accept `llm` scope and attest it without a marker ([f40996e](https://github.com/PSA-Department-of-Engineering/csd-library/commit/f40996e35a1ce72af484141e829cf562177c3e48))


### Bug Fixes

* **csd-intent:** guard the scope read and refuse a marker on an llm claim ([83fb9d7](https://github.com/PSA-Department-of-Engineering/csd-library/commit/83fb9d738e23608f0c01442968e1fc6550814a74))


### Documentation

* **csd-intent:** name llm in the README's scope comment ([5cd8060](https://github.com/PSA-Department-of-Engineering/csd-library/commit/5cd8060040f84e0024034e1b6bc6faf797e4167f))

## [0.4.0](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.3.4...csd-intent-v0.4.0) (2026-08-29)


### Features

* **csd-intent:** install from PyPI ([39ae48a](https://github.com/PSA-Department-of-Engineering/csd-library/commit/39ae48ad65a21513398eb0a962224b44aec97eba))

## [0.3.4](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.3.3...csd-intent-v0.3.4) (2026-08-20)


### Bug Fixes

* csd-intent refuses a duplicate claim id at parse time ([#12](https://github.com/PSA-Department-of-Engineering/csd-library/issues/12)) ([65e15d2](https://github.com/PSA-Department-of-Engineering/csd-library/commit/65e15d2d32b513ec1d3e3b6bbba563598d37c5a7))

## [0.3.3](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.3.2...csd-intent-v0.3.3) (2026-08-09)


### Bug Fixes

* **csd-intent:** pin the install example to the current tag ([bddac48](https://github.com/PSA-Department-of-Engineering/csd-library/commit/bddac48e1015eb18963f93eac400ab768d85710c))

## [0.3.2](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.3.1...csd-intent-v0.3.2) (2026-07-27)


### Bug Fixes

* csd-intent flags a zero-claim intent.yaml as a schema violation ([#5](https://github.com/PSA-Department-of-Engineering/csd-library/issues/5)) ([50e8c8e](https://github.com/PSA-Department-of-Engineering/csd-library/commit/50e8c8eb7745796670e4e02436457ff5cb850688))

## [0.3.1](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.3.0...csd-intent-v0.3.1) (2026-07-10)


### Bug Fixes

* **csd-intent:** anchor relative --intent and --tests-dir to PROJECT_DIR ([f016883](https://github.com/PSA-Department-of-Engineering/csd-library/commit/f016883eca1bec4266fd80d2208233953bae28a6))

## [0.3.0](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.2.0...csd-intent-v0.3.0) (2026-06-14)


### Features

* **csd-intent:** audit nested intent projects independently ([d9ac08a](https://github.com/PSA-Department-of-Engineering/csd-library/commit/d9ac08a3ab285eb6411fe8cd0dcb2ef5226ec4f2))

## [0.2.0](https://github.com/PSA-Department-of-Engineering/csd-library/compare/csd-intent-v0.1.0...csd-intent-v0.2.0) (2026-06-13)


### Features

* publish intent testing packages ([7fba066](https://github.com/PSA-Department-of-Engineering/csd-library/commit/7fba06654169102e072398eca1b025abe13b0b42))

## [Unreleased]

### Added
- Nested-project awareness. A subdirectory that carries its own `intent.yaml` is now
  treated as a separate project boundary: the outer marker scan no longer descends into
  it, so a nested project's `intent()` / `@intent` markers no longer orphan against the
  outer project's claims. `csd-intent <dir>` discovers nested intent projects and audits
  each as its own project (each `intent.yaml` against the markers in its own subtree,
  bounded by any still-deeper nested projects), prints a per-project summary, and exits
  non-zero if any project has violations.
- Public API: `audit_tree(project_dir) -> list[AuditReport]` and
  `find_nested_intent_projects(root) -> list[Path]`.

### Changed
- `collect_attestations` gained a `respect_nested_projects` parameter (default `True`)
  that enables the project-boundary walk. Passing `--intent` or `--tests-dir` keeps the
  explicit single-project behaviour (no auto-discovery). A repo with no nested
  `intent.yaml` behaves exactly as before, including output format and exit codes.

## [0.1.0] - 2026-05-26

### Added
- `csd-intent` CLI: `csd-intent [PROJECT_DIR] [--intent PATH] [--tests-dir DIR]... [--fail-on KIND] [--quiet]`.
- Schema validation against [CSD-INTENT-01](https://github.com/rafael-pires/csd) §4.1 - required fields, valid enums, semver version, INT-* id pattern.
- Backwards-compat acceptance of the legacy flat `scope:` layout alongside the canonical `test: {scope, component, type}` block.
- Orphan-ref detection - flags any `@intent / intent()` marker that references a claim not declared in `intent.yaml`.
- Coverage check - reports unattested claims, except those with `status: deprecated` (no test expected) or `status: draft` (pre-implementation placeholder).
- Multi-runtime walker: Python via AST (`@intent("INT-NNN")` decorators on functions starting with `test_`); JS/TS via regex (`intent('INT-NNN', name, fn)` calls in `*.test.{ts,tsx,js,jsx,mts,cts}` or `*.spec.{ts,...}` files).
- Standard exclude-dirs: `node_modules`, `.venv`, `dist`, `build`, `.git`, `__pycache__`, `.pytest_cache`, etc.
- `--fail-on schema|orphan|unattested|any|none` exit-code policy.
- Public Python API: `audit()`, `parse_intent_yaml()`, `check_schema()`, `collect_attestations()`, `AuditReport`, `AuditViolation`.
