# Tsukcord

Tsukcord is a community rebrand and source derivative of [PhoeCord](https://github.com/Nanda070/phoecord), a native mod/plugin system for Discord's Phoenix client. It carries over PhoeCord's Rust/GPUI client loader, local proxy, plugin and theme system, and Vencord-inspired plugin compatibility; it is not a Vencord port or an official Discord product.

The supplied Tsukcord logo is used in the native installer UI and Windows/Linux package icons. The upstream PhoeCord copyright, GPL-3.0-or-later license, and third-party notices are preserved in [`NOTICE`](NOTICE), [`LICENSE`](LICENSE), and [`LICENSES/`](LICENSES/).

## Current status

- The workspace is a source fork; there is no Tsukcord release repository or release signing key configured.
- Upstream update keys are not trusted by Tsukcord. Automatic and manual update checks fail closed before network access until Tsukcord controls its own release key.
- The upstream package and website links are not Tsukcord downloads. Do not install upstream binaries as Tsukcord.
- The Phoenix loader and signature tables come from the PhoeCord source. The read-only `check` command can validate a local Discord build; it does not inject into or modify Discord.

## Build and inspect

Requires the Rust toolchain from the workspace MSRV (`Rust 1.88+`). From the repository root:

```bash
cargo run -p phoecord-installer-gui -- --dry-run --demo
cargo run -p phoecord-cli -- check "C:/path/to/Discord.exe" --signatures signatures --no-addresses
```

The first command opens the installer against simulated Discord installs and a simulated trust store. The second only reads the executable and reports signature/locator matches. Neither command installs into or launches the installed Discord client.

Rust crate/package identifiers retain the inherited namespace for source compatibility; shipped executables, package artifacts and default configuration/data folders use Tsukcord names.

## Project guidance

- [`docs/README.md`](docs/README.md): documentation index
- [`docs/AGENTS.md`](docs/AGENTS.md): repository engineering rules
- [`docs/CODE_MAP.md`](docs/CODE_MAP.md): source map
- [`CONTRIBUTING.md`](CONTRIBUTING.md): contribution workflow
- [`SECURITY.md`](SECURITY.md): vulnerability reporting

Tsukcord is unofficial and not affiliated with Discord Inc., Vencord, Zed Industries, or the PhoeCord maintainers. Client modification may violate Discord's Terms of Service and carries account risk. See the upstream license and notices before redistributing this derivative.
