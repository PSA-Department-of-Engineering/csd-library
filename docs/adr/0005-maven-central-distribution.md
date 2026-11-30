# ADR-0005: Maven Central distribution for the Java package

- **adr_status:** Decided
- **Date:** 2026-11-30
- **Deciders:** Rafael Pires
- **Applies to:** `junit-intent` (and future Java packages in this repo)
- **Relates to:** [ADR-0002](0002-release-automation.md) (how a release is cut); [ADR-0003](0003-public-npm-distribution.md) and [ADR-0004](0004-public-pypi-distribution.md) (the same decision for npm and PyPI)

## Context

`junit-intent` is the Java member of the intent runtimes: the `@Intent` annotation and the JUnit extension it registers, two small classes. `csd-intent` reads `@Intent` from Java test sources from 1.1.0 on, so a Java project needs the annotation on its test classpath.

The npm and Python runtimes reach their consumers as a version constraint on a public registry, with nothing to configure and no credential (ADR-0003, ADR-0004). A Java runtime taken any other way breaks that symmetry: copying the source into each project makes every copy a hand-maintained duplicate, and a registry that needs a token to read (GitHub Packages) is the problem ADR-0003 removed.

## Decision

### Publish to Maven Central

`junit-intent` publishes to Maven Central as `io.github.psa-department-of-engineering:junit-intent`, first version 1.0.0. A Java project adds one test-scoped dependency and needs no repository entry and no credential.

- **Namespace.** `io.github.psa-department-of-engineering` is the GitHub organisation's namespace. The Central Portal verifies it once, by a public repository in the organisation named after the verification key; it needs no domain.
- **Package.** The Java package stays `csd.intent`. Central does not tie the package to the groupId, and the audit and every marked test name the annotation by that package.
- **Baseline.** Compiled for Java 17, the floor of JUnit 6. The JUnit Jupiter API is a `provided` dependency: the consumer's own JUnit 5 or 6 is the one that runs. CI tests both ends (Java 17 with JUnit 5, Java 25 with JUnit 6).
- **Artifacts.** Central requires a sources jar, a javadoc jar, an OpenPGP signature on every file, checksums and full POM metadata (name, description, url, licenses, developers, scm). Every build makes the jars; the `release` profile signs and uploads.

### Released by release-please, published by this repo's release workflow

release-please versions the package with its `maven` strategy (it sets `/project/version` in `pom.xml`) and `skip-snapshot`, so a release PR carries the release version and no snapshot PR follows. The manifest seeds the package at `0.0.0`, which release-please reads as never released, so the first release PR proposes 1.0.0.

A `publish-maven` job in `release.yml` fans out over `paths_released`, as `publish-pypi` does, and runs `./mvnw -Prelease deploy` for each directory holding a `pom.xml`. The Sonatype `central-publishing-maven-plugin` uploads the signed bundle, publishes it automatically and waits up to an hour until Central reports it published, so a green job means the version is on Central. A version Central already holds is left out of the upload, so re-running a job whose wait timed out completes it. The job runs GitHub-hosted, the same ADR-037 exception as the other publish jobs. The Maven wrapper pins Maven 3.9.x, the line the Central plugin supports.

### Credentials: a stored token and a signing key

Central Portal has no trusted publishing: it accepts only a user token. So this is the repository's one standing publish credential, unlike npm and PyPI. Four repository secrets hold it, read by `publish-maven` alone:

| Secret | What |
|---|---|
| `MAVEN_CENTRAL_USERNAME`, `MAVEN_CENTRAL_PASSWORD` | the Central Portal user token |
| `MAVEN_GPG_KEY` | the armored OpenPGP secret key that signs every file |
| `MAVEN_GPG_PASSPHRASE` | its passphrase |

The signing key's public half is uploaded to `keyserver.ubuntu.com` and `keys.openpgp.org`, where Central looks up the key to verify signatures. The release job signs in process (the gpg plugin's BouncyCastle signer), so no gpg agent or keyring is involved. The shared `library.yml` receives no secrets, since it publishes by OIDC; the token and key reach only the job that uses them.

## Consequences

- **A Java project adds one test dependency.** No repository entry, no token, no copied source.
- **The token and the key are standing credentials.** Rotate the token in the Central Portal and the key before it expires, updating the secrets. Revoke either at once if a secret leaks.
- **A published version is permanent.** Central never removes or replaces a component. The `publish-paths` dispatch input completes a release whose tag was cut but whose upload failed; it cannot reissue a published version. Otherwise a burned release stays burned, as ADR-0003 records.
- **A one-off setup comes before the first release.** Verify the namespace, upload the public key and store the four secrets before merging the first release PR that carries `junit-intent`; a release cut before then strands that version's upload until the `publish-paths` dispatch completes it.

## Alternatives considered

| Option | Why not |
|---|---|
| Copy the two source files into each project | Every copy is a hand-edited duplicate of this package, and a fix reaches no project that already copied it. |
| GitHub Packages (Maven) | Needs a token to read even a public package: the friction ADR-0003 removed for npm. |
| JitPack | Builds on a third party's infrastructure from a tag, under its own `com.github.*` coordinates, with no signature of ours. |
| A reverse-domain groupId | Needs a domain the organisation controls and a DNS proof; the GitHub namespace needs neither. |
| The publish job in the shared `library.yml` | Would need the token and key passed to a workflow every library repo calls; kept beside the one repo that holds them. |
