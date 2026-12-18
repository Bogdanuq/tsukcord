# Security

Tsukcord runs between your Discord client and Discord's servers and decrypts intercepted API and Gateway traffic locally. The security bar is high. This workspace has no Tsukcord release repository or signing key; this document describes the source build, not a published release.

| Build | Status |
|:---|:---|
| Source build from this checkout | For local testing |
| Release packages | None configured |

## The local CA certificate

To read API and Gateway traffic, Tsukcord terminates TLS itself and shows the client a certificate from its own certificate authority (CA). How it works:

| | |
|:---|:---|
| **Where it is created** | On your computer, on first run (`tsukcord setup`). There are no prebuilt keys in the repository or in releases |
| **Where it is sent** | Nowhere. Neither the key nor the certificate ever leaves your machine: no network, no telemetry, no developers. Tsukcord has no telemetry |
| **Uniqueness** | Every install has its own CA. A leak of one affects no one else |
| **What it can sign** | Only `discord.com`, `discordapp.com`, `discord.gg` and their subdomains, enforced by an X.509 name constraint. Even a leaked key cannot impersonate your bank, your mail or any other site |
| **Where it lives** | `ca.pem` and `ca.key` in Tsukcord's data folder. `ca.key` is written readable by its owner only |
| **Lifetime** | 10 years; delete and recreate it at any time |
| **How to remove it** | `tsukcord untrust` removes the CA from the trust stores, then delete the data folder |

All other traffic (CDN, media, voice, other sites) goes through a plain tunnel: Tsukcord does not decrypt it. The proxy accepts connections from `127.0.0.1` only and refuses everything else.

## The loader (UI layer)

The loader in this source build can run inside Discord Phoenix on Windows. `tsukcord launch --channel phoenix` starts the client and injects it (the early-access Phoenix is never changed on disk); for an older client that loads a `version.dll`, setup puts it beside the client only on an explicit user command and `tsukcord uninstall` removes it. On Linux, `tsukcord launch` preloads the native loader (`LD_PRELOAD`): it acts only inside `discord-phoenix`, reports to the proxy over a per-user Unix socket (folder `0700`, peer uid checked), and hooks the client's UI functions; the network stays with the proxy. The loader loads only plugins installed in Tsukcord's own folder, never downloads code from the network, and has no function that reads the token.

**The IPC pipe is a local attack surface.** `tsukcord run` and `tsukcord launch` communicate with the loader over a per-user named pipe. Only the Windows user running the proxy can connect (a protected ACL with a single entry for that user's SID; no `Everyone`, `SYSTEM` or `Administrators`), and remote clients are rejected. A connected process can report the client build (logged), read and write scalar keys of the `[loader]` table in `config.toml` (nothing else in the file), and send UI events (logged, ignored). It cannot read the token, plugin settings or traffic. Every other process of the same user can do this too, as it could edit `config.toml` directly. Lines over 64 KiB, bad JSON and unknown messages drop the connection; at most 8 connections are served. Known limit: another user who creates the same pipe name first can make the loader report the build and hash to them; the loader does not trust pipe replies beyond its own settings, and the proxy reports that it could not create the pipe.

## Automatic updates

Tsukcord has no release repository or signing key configured. Automatic and manual update checks fail closed before network access, so this source build does not contact an update endpoint or download an installer. Do not treat upstream release assets as Tsukcord releases.

## Your Discord session

To let plugins call Discord's API the way the client does (`Host::rest`), the proxy keeps the `Authorization` header of your own client's latest API request **in memory only**: never written to disk or logs, never handed to a plugin (plugins get only the answer), dropped after 30 minutes without client traffic or when Discord answers 401. Calls go only to the Discord API host your client uses. Outside calls (`Host::fetch`) never carry it.

## Third-party plugins

Status: the WASM runtime works (stage 1.3). WASM plugins run in a sandbox with no access to files, network or the process, only through the host API, and only with the `rights` their `plugin.toml` lists (none by default). A plugin sees only the events its manifest subscribes to. Each event has a time limit (50 ms soft with strikes, 1 s hard) and a 32 MiB memory limit. Native plugins are code with full rights: install them only from sources you trust.


## Historical upstream PhoeCord audit (task 2.4.6)

The following audit record documents the upstream source snapshot and its remediation history; its product names and identifiers are historical.

Checked against code: `main` after PR #132, 2026-11-26. Scope: the CA, the proxy, the loader, the WASM sandbox, the updater. Each claim of this file was read against the code; the table lists what did not hold or deserves a note. Severity is for a single-user Windows or macOS desktop, PhoeCord's target.

| # | Area | Finding | Severity | Status |
|:--|:--|:--|:--|:--|
| A1 | Updates | An update is trusted if it is in a release of this repository and matches that release's `SHA256SUMS`. Both come from GitHub, so whoever controls the repository or one maintainer's account can ship code to every install with automatic updates on. | High | **Fixed** (owner's ruling, 2026-11-26): `SHA256SUMS` is signed with the owner's offline minisign (Ed25519) key, trusted comment `phoecord <version>`; the public key is compiled in (`update-key.pub`) and an update without a valid signature for its own version is refused (`update::verify_sums`). `release.yml` leaves a draft; the owner checks every file against `SHA256SUMS`, signs and publishes with `scripts/sign-release.ps1`. The key was made on the owner's computer on 2026-11-26 (key ID `CC88851881F300F5`); the public key is committed |
| A2 | CA | `ca.key` and `dev-token` are written owner-only (`0600`) on Unix. On Windows they get the ACL of the data folder in the user's profile: that user, `SYSTEM` and `Administrators`, which can read anything of the user anyway. | Medium | Accepted; documented here. Tightening the ACL needs Win32 calls outside the loader (`unsafe`), against the rules |
| A3 | CA | On Unix, `0600` was only applied when the file was created; a `ca.key` or `dev-token` already there kept its old bits. | Low | Fixed: the bits are set on every write |
| A4 | Proxy | `Host::rest` refused `..` and `%2e%2e` in a route but not `.%2e`, `%2e.` or `%2e`, so a plugin could send the user's session to a non-API path on the same Discord host. | Low | Fixed: a dot segment in any spelling is refused; tests added |
| A5 | Loader | Two `unsafe { mem::zeroed() }` in `inject.rs` had no `// SAFETY:` comment (repository rule). Both were sound. | Info | Fixed |
| A6 | Proxy | Any process on this computer can use the proxy as a `CONNECT` tunnel to any host and port, including other local services. | Low | Accepted: only loopback peers are served, and such a process can open those connections itself. Nothing is decrypted outside `intercept` |
| A7 | Proxy | JSON request bodies and `/interactions` multipart bodies are read whole without a size cap (message bodies with files: 64 MiB, then streamed). | Low | Accepted: only the local client sends them |
| A8 | Plugins | `Host::fetch` does not look at what a host resolves to, so a plugin's own listed host could resolve to `127.0.0.1`. | Info | Accepted: only `https://` on port 443, no redirects, no credentials or cookies, 5 MB answers; a local service would also need TLS on 443 |

Verified and holding:

- **CA**: key made locally with `rcgen`; the CA is `pathlen:0` with an X.509 name constraint to `discord.com`, `discordapp.com`, `discord.gg`; leaves are made only for hosts the proxy intercepts (`CONNECT` to port 443 of an `intercept` host) and live 90 days in memory; `uninstall` removes the trust entry and both files (tests in `phoecord-installer::uninstall`).
- **Proxy**: loopback peers only (test); everything outside `intercept` is a byte-for-byte tunnel (test); hop-by-hop headers are stripped both ways; the dev console needs a 256-bit random token from a file only the user can read, compared in constant time; the client's `Authorization` stays in memory, goes only to the client's own API host, never to `fetch`.
- **Loader**: the real `version.dll` is loaded by its full system path (no search-order hijack); every `unsafe` block has a `// SAFETY:` comment; the hook entry points run under the panic guard; the `send` detour reads client memory through `ReadProcessMemory`, so a wrong layout is a refused read, not a crash; `unsafe` appears in no other crate.
- **WASM**: no WASI imports are linked, only Tsukcord's host interface; every host call checks its right; events are filtered by the manifest; 50 ms soft (strikes) and 1 s hard limits by epoch interruption; 32 MiB of memory per plugin.

With A1 fixed, the secret key password-protected and backed up offline (2026-11-26), 2.4.6 is closed.

## Where to report

No Tsukcord-specific public issue tracker or security contact is configured. Do not post secrets, tokens or vulnerability details publicly. If you received a Tsukcord build from someone, contact that person privately; do not send sensitive reports to an upstream project's public tracker.

## What counts as a vulnerability

- The CA signs anything outside Discord's domains, or the name constraint can be bypassed.
- The CA key, a Discord token or traffic contents leave the computer or are readable by other users of the system.
- The proxy accepts connections from anywhere but `127.0.0.1`, or decrypts hosts outside the `intercept` list.
- A WASM plugin escapes the sandbox or receives events it did not subscribe to.
- The loader loads code the user did not install (DLL hijacking through Tsukcord).

## Team rules

- Never commit tokens, `ca.key`, `ca.pem`, traffic dumps or `.env` files. Where secrets live: [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md#secrets).
- Changes to CA and trust logic, the proxy, or the native loader are reviewed by the owners.
- A secret leaked? Contact whoever distributed your Tsukcord build through a private channel.
