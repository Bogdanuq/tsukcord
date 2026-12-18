import { defineConfig } from "astro/config";

  // Static site for Tsukcord, deployed to GitHub Pages.
export default defineConfig({
  site: "https://tsukcord.dev",
  trailingSlash: "ignore",
  build: { format: "directory" },
});
