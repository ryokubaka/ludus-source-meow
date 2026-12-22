#!/usr/bin/env node
// Build a pull request title and ## Summary from CHANGELOG.md.
// Title: Unreleased - Feature, feature, and feature
// Body: written to $MEOW_PR_BODY. Includes <!-- meow-pr-summary --> so later
// runs can refresh the description until that comment is removed.
// Prints skip=0|1 and title= when skip=0.

import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { prSummaryFromChangelog } from "./changelog-lib.mjs";

const changelogPath = process.env.MEOW_CHANGELOG || "CHANGELOG.md";
let text;
try {
  text = readFileSync(changelogPath, "utf8");
} catch {
  console.error(`CHANGELOG.md not found: ${changelogPath}`);
  process.exit(1);
}

let branch = process.env.MEOW_PR_BRANCH || process.env.GITHUB_HEAD_REF || "";
if (!branch) {
  try {
    branch = execFileSync("git", ["rev-parse", "--abbrev-ref", "HEAD"], { encoding: "utf8" }).trim();
  } catch {
    branch = "";
  }
}

const summary = prSummaryFromChangelog(text, { branch, version: process.env.MEOW_PR_VERSION || "" });
if (summary.skip) {
  process.stdout.write("skip=1\n");
  process.exit(0);
}

const bodyPath = process.env.MEOW_PR_BODY;
if (bodyPath) writeFileSync(bodyPath, summary.body);
else process.stdout.write(summary.body);
process.stdout.write("skip=0\n");
process.stdout.write(`title=${summary.title}\n`);
