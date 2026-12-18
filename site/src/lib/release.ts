// Upstream attribution and reference documentation only; never a Tsukcord download endpoint.
export const UPSTREAM_REPO = "https://github.com/Nanda070/phoecord";

// This fork has no configured release repository, downloads or trusted update key.
export const DISTRIBUTION = {
  kind: "source-only",
  buildCommand: "cargo build --release",
} as const;
