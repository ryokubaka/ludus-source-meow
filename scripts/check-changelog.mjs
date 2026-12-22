#!/usr/bin/env node
// Lint CHANGELOG.md. The newest release and [Unreleased] need one known tag
// per bullet, tags in order, and unique titles. On a pull request, a product
// change also needs a new tagged bullet under [Unreleased].

import { readFileSync } from "node:fs";
import { lintChangelog, productDiff } from "./changelog-lib.mjs";

const text = readFileSync("CHANGELOG.md", "utf8");
const diffBase = process.env.MEOW_CI_DIFF_BASE || "";
/** @type {string[]} */
let problems = [];
/** @type {string[] | undefined} */
let productFiles;
/** @type {string[] | undefined} */
let addedLines;
if (diffBase) {
  const diff = productDiff(diffBase);
  if (diff.error) problems.push(diff.error);
  else {
    productFiles = diff.productFiles;
    addedLines = diff.addedLines;
  }
}
problems = problems.concat(lintChangelog({ text, productFiles, addedLines }));

if (problems.length > 0) {
  console.error(`Changelog: ${problems.length} problem(s)\n`);
  for (const problem of problems) console.error(`  ${problem}`);
  process.exit(1);
}

const newest = /## \[(\d+\.\d+\.\d+)\]/.exec(text);
console.log(`Changelog: ok (${(text.match(/^## \[\d+\.\d+\.\d+\]/gm) || []).length} releases, newest ${newest?.[1] ?? "?"})`);
