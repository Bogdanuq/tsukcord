// Structured metadata does not claim upstream people or services as Tsukcord's own.

const SITE = "https://tsukcord.dev";

/** The GitHub profile of a member, if they have one. */
export function githubOf(m: { links: { label: string; href: string }[] }): string | undefined {
  return m.links.find((l) => l.label === "GitHub")?.href;
}

export function structuredData() {
  return {
    "@context": "https://schema.org",
    "@type": "SoftwareSourceCode",
    name: "Tsukcord",
    codeRepository: undefined,
    programmingLanguage: "Rust",
    license: "https://www.gnu.org/licenses/gpl-3.0.html",
    isBasedOn: "https://github.com/Nanda070/phoecord",
  };
}
