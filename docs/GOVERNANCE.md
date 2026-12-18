# Governance, access and secrets

Checked against code: file paths and names by script on 2026-12-12 (0.10.4); the text in full at `a965f75`, 23.11.2026.

## Maintainers and upstream attribution

Tsukcord has no configured public support channels, issue tracker, release service or private reporting contact. The upstream project is led by Nanda; that role and upstream community channels do not establish maintainership or support for this fork.

Copyright holder: **Cheterin Group** (see [`NOTICE`](../NOTICE)). License: GPL-3.0-or-later ([`LICENSE`](../LICENSE)); the plugin SDK, `wit/` and templates are MIT.

## Who decides what

- Repository maintainers decide architecture, the Plugin API, task priorities, reviews, merges and repository access. No Tsukcord release authority is configured.
- **Contributors** work through branches and Pull Requests ([`CONTRIBUTING.md`](../CONTRIBUTING.md)); plugins, tests, fixtures, docs and research are open to everyone. Upstream ownership and assignment automation does not establish a Tsukcord review service.
- Disputed technical questions are decided by the repository maintainers, recorded as a `Ruling:` line in the plan's ledger ([`_template/ruling.md`](_template/ruling.md)) and collected in [`DECISIONS.md`](DECISIONS.md).
- Changes to the CA, TLS, trust stores, the proxy and the loader always need the owner's review ([`SECURITY.md`](../SECURITY.md)).
- Record reproducible problems locally until this fork publishes an issue tracker. For leaked personal data, secrets or vulnerabilities, follow [`SECURITY.md`](../SECURITY.md); do not publish sensitive details or assume upstream contacts accept reports about this fork.

## Secrets

**Values never go here.** A new key, access or storage place is added to this table in the same commit.

| Secret | Where | Who holds it | Who uses it |
|:---|:---|:---|:---|
| Local CA key (`ca.key`) of each user | The user's own Tsukcord data folder, owner-only permissions | Each user, never the project | The user's proxy |
| Dev console token (`dev-token`) | The user's own Tsukcord data folder, new at every proxy start, owner-only permissions on Unix | Each user, never the project | `tsukcord dev console` against the user's own proxy (loopback only) |
| Repository administration | The hosting account for this checkout | Repository owner | Repository settings and access |
| The user's Discord session header (`Authorization`) | In the proxy's memory only, never on disk | Each user, never the project | `Host::rest` (30 min TTL, dropped on 401) |
| Other GitHub Actions secrets | Hosting repository settings, when configured | Repository owner | CI |

The project never needs a Discord token: tests do not log in, and `selftest` runs without an account. A user's CA belongs to that user: the project never generates, collects or ships one. No Tsukcord release channel or update signing key is configured.

A secret that reached the repository, a chat, a log or a screenshot counts as leaked: rotate it, do not just delete it.

| Leaked | What to do |
|:---|:---|
| A user's `ca.key` | `tsukcord untrust`, delete the data folder, run again: a new CA is created. Only Discord domains were ever at risk |
| GitHub access | Revoke the token or remove the collaborator, review recent pushes and releases |

Notify the repository owner privately through a verified route if one is available. Access is managed by the repository owner; revoke access when a collaborator leaves.

## Releases

- **Current status.** Tsukcord has no configured release repository, automatic-update service or trusted update signing key. The inherited packaging and signing tooling is not a published release channel.
- **Before the tag.** `[workspace.package] version` in `Cargo.toml` equals the tag without `v` (the release run stops otherwise, because installer names and `tsukcord --version` come from it), and the release notes exist: `docs/releases/<version>.md` (a short, user-facing text; since 0.10.2) or, without it, a `## [<version>]` section in `docs/CHANGELOG.md`; the release run takes the first one it finds and links the full CHANGELOG.
- **What CI does.** `.github/workflows/release.yml` builds the CLI for Linux, Windows and macOS (Apple Silicon only since 0.10.1) and the loader `version.dll` on Windows, packs each with `LICENSE`, `NOTICE`, `LICENSES/` and the terms, adds the installers from `package.yml`, writes one `SHA256SUMS` over every file and leaves the GitHub release as a draft with the unsigned-build note. The Windows archive `tsukcord-<tag>-windows-x86_64.zip` (built by `scripts/package/windows-zip.sh`: `tsukcord.exe`, `tsukcord-installer.exe`, `loader\version.dll`, licenses, no top folder) is a portable deployment package without an installer. `release.yml` checks the archive contents and requires the Tsukcord-named zip in `SHA256SUMS`; `scripts/sign-release.ps1` requires every asset to be listed in `SHA256SUMS`, so the owner's signature of `SHA256SUMS` covers the zip. To check a release: `minisign -Vm SHA256SUMS -p update-key.pub`, then `sha256sum -c SHA256SUMS --ignore-missing`, then `unzip -l tsukcord-<tag>-windows-x86_64.zip` must show `tsukcord.exe` and `loader/version.dll` at the root. It uses only `GITHUB_TOKEN`; no secrets. A tag fails if `crates/phoecord-installer/update-key.pub` holds no key.
- **When to tag.** Tag once the release commit is on `main` and the required checks (rustfmt, generated docs, check / clippy / test on Ubuntu, Windows and macOS, MSRV) are green; do not wait for checks that are not required, such as a slow installer build: the tag run builds every installer again (owner, 2026-12-08). A push to main warms the release caches (`release.yml` without publishing), so the tag run is incremental.
- **Signing and publishing.** The inherited `scripts/sign-release.ps1` tooling requires a configured destination and trusted signing key. No such Tsukcord service or key is configured. Never treat an upstream key as authority for this fork; keep any future private signing key offline and backed up.
- **Announcements.** No Tsukcord community channel or announcement service is configured.
- **Signatures.** A checksum only detects changes relative to that checksum. A minisign signature authenticates it only against a separately trusted key; it is not publisher code signing.

