import { test } from "node:test";
import assert from "node:assert/strict";
import { structuredData } from "./schema.ts";

test("authorship is the team, not one person", () => {
  const d = structuredData();
  assert.equal(d["@type"], "SoftwareSourceCode");
  assert.equal(d.name, "Tsukcord");
  assert.equal(d.codeRepository, undefined);
  assert.equal(d.isBasedOn, "https://github.com/Nanda070/phoecord");
});
