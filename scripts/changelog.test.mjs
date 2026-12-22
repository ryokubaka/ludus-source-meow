import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, it } from "node:test";
import {
  featureTitles,
  isProductPath,
  joinPrTitles,
  lintChangelog,
  prSummaryFromChangelog,
} from "./changelog-lib.mjs";

const HISTORY = `# Changelog

## [Unreleased]

## [1.2.23] - 2026-11-18

- [Fix] **\`ludus_securityonion\` 1.2.24** — Enslave the sniff NIC.

## [1.2.22] - 2026-11-18

- Plain shipped bullet.
- [Fix] Security Onion labs.
`;

describe("pull request summary", () => {
  it("falls back to the newest titled section when Unreleased is empty", () => {
    const summary = prSummaryFromChangelog(HISTORY, { branch: "feat/changelog" });
    assert.equal(summary.skip, false);
    assert.equal(summary.title, "v1.2.23 - `ludus_securityonion` 1.2.24");
    assert.match(summary.body, /^## Summary\n\n- \*\*`ludus_securityonion` 1\.2\.24\*\*/);
    assert.match(summary.body, /<!-- meow-pr-summary -->/);
  });

  it("prefers Unreleased notes, then a branch version", () => {
    const draft = HISTORY.replace(
      "## [Unreleased]\n",
      "## [Unreleased]\n\n- [Add] **Pull request summary** — Fill the title from CHANGELOG.md.\n",
    );
    const unreleased = prSummaryFromChangelog(draft, { branch: "feat/draft" });
    assert.equal(unreleased.title, "Unreleased - Pull request summary");
    const pinned = prSummaryFromChangelog(draft, { branch: "v1.2.23" });
    assert.equal(pinned.title, "v1.2.23 - `ludus_securityonion` 1.2.24");
    const untitled = prSummaryFromChangelog(draft, { branch: "v1.2.22" });
    assert.equal(untitled.skip, true);
  });

  it("uses three titles and drops repeats", () => {
    const titles = featureTitles([
      "- [Add] **One** — a",
      "- [Add] **One** — again",
      "- [Fix] **Two** — b",
      "- [Docs] **Three** — c",
      "- [Docs] **Four** — d",
    ]);
    assert.deepEqual(titles, ["One", "Two", "Three"]);
    assert.equal(joinPrTitles(titles), "One, Two, and Three");
    assert.equal(joinPrTitles(["Only"]), "Only");
    assert.equal(joinPrTitles(["Left", "Right"]), "Left and Right");
  });
});

describe("changelog lint", () => {
  it("accepts shipped bullets that predate the title format", () => {
    assert.deepEqual(lintChangelog({ text: HISTORY }), []);
  });

  it("requires the newest and Unreleased bullets to carry a tag and title", () => {
    const newest = "## [1.2.23] - 2026-11-18\n\n- [Fix] missing title\n";
    assert.ok(lintChangelog({ text: newest }).some((problem) => problem.includes('"- [Tag] **Title**"')));
    const draft = HISTORY.replace("## [Unreleased]\n", "## [Unreleased]\n\n- [Fix] missing title\n");
    assert.ok(lintChangelog({ text: draft }).some((problem) => problem.includes('"- [Tag] **Title**"')));
  });

  it("rejects tag order, duplicate titles, unknown tags, and copies", () => {
    const text = `## [Unreleased]

- [Fix] **Same** — first
- [Add] **Same** — out of order
- [Enhance] **Other** — unknown

## [1.2.23] - 2026-11-18

- [Fix] **Same** — first

## [1.2.22] - 2026-11-18

- [Fix] **Same** — first
`;
    const problems = lintChangelog({ text });
    assert.ok(problems.some((problem) => problem.includes("comes after")));
    assert.ok(problems.some((problem) => problem.includes("already used")));
    assert.ok(problems.some((problem) => problem.includes("unknown tag")));
    assert.ok(problems.some((problem) => problem.includes("copied from an older release")));
  });

  it("requires a tagged Unreleased bullet when the product changes", () => {
    const missing = lintChangelog({
      text: HISTORY,
      productFiles: ["ansible/roles/ludus_securityonion/tasks/main.yml"],
      addedLines: [],
    });
    assert.ok(missing.some((problem) => problem.includes("adds no tagged CHANGELOG.md bullet under [Unreleased]")));
    const present = lintChangelog({
      text: HISTORY.replace(
        "## [Unreleased]\n",
        "## [Unreleased]\n\n- [Fix] **Sniff NIC** — Keep the bond enslaved.\n",
      ),
      productFiles: ["ansible/roles/ludus_securityonion/tasks/main.yml"],
      addedLines: ["+- [Fix] **Sniff NIC** — Keep the bond enslaved."],
    });
    assert.deepEqual(present, []);
  });

  it("treats source, docs, and workflow paths as product changes", () => {
    assert.equal(isProductPath("blueprints/starter-lab/blueprint.yml"), true);
    assert.equal(isProductPath("ansible/roles/ludus_sysmon/tasks/main.yml"), true);
    assert.equal(isProductPath("templates/securityonion-3.3/scripts/install-qemu-guest-agent.sh"), true);
    assert.equal(isProductPath("docs/templates-for-dummies.md"), true);
    assert.equal(isProductPath("scripts/release.mjs"), true);
    assert.equal(isProductPath(".github/workflows/pr-summary.yml"), true);
    assert.equal(isProductPath("scripts/changelog.test.mjs"), false);
    assert.equal(isProductPath("CHANGELOG.md"), false);
  });
});

describe("changelog commands", () => {
  it("prints a skip or a title and writes the notes file", () => {
    const empty = writeFixture(HISTORY);
    const skipped = execFileSync("node", [script("changelog-pr.mjs")], {
      cwd: empty,
      encoding: "utf8",
      env: { ...process.env, MEOW_PR_BRANCH: "feat/example", MEOW_PR_BODY: join(empty, "pr.md") },
    });
    assert.match(skipped, /^skip=0\n/);
    assert.match(skipped, /^title=v1\.2\.23 - `ludus_securityonion` 1\.2\.24$/m);

    const draft = HISTORY.replace(
      "## [Unreleased]\n",
      "## [Unreleased]\n\n- [Add] **Pull request summary** — Fill the title from CHANGELOG.md.\n",
    );
    const root = writeFixture(draft);
    const notes = join(root, "pr.md");
    const parsed = execFileSync("node", [script("changelog-pr.mjs")], {
      cwd: root,
      encoding: "utf8",
      env: { ...process.env, MEOW_PR_BRANCH: "feat/example", MEOW_PR_BODY: notes },
    });
    assert.match(parsed, /^skip=0\n/);
    assert.match(parsed, /^title=Unreleased - Pull request summary$/m);
    assert.match(readFileSync(notes, "utf8"), /meow-pr-summary/);
    const ok = execFileSync("node", [script("check-changelog.mjs")], { cwd: root, encoding: "utf8" });
    assert.match(ok, /Changelog: ok \(2 releases, newest 1\.2\.23\)/);
  });

  it("requires a new Unreleased bullet on a product diff", () => {
    const root = writeFixture(HISTORY);
    const git = (args) =>
      execFileSync(
        "git",
        ["-c", "user.name=seed", "-c", "user.email=seed@example.com", "-c", "commit.gpgsign=false", ...args],
        {
          cwd: root,
          encoding: "utf8",
          stdio: ["ignore", "pipe", "pipe"],
        },
      );
    execFileSync("git", ["init"], { cwd: root, stdio: "ignore" });
    git(["add", "."]);
    git(["commit", "-m", "base"]);
    const base = execFileSync("git", ["rev-parse", "HEAD"], { cwd: root, encoding: "utf8" }).trim();
    writeFileSync(join(root, "README.md"), "changed\n");
    git(["add", "README.md"]);
    git(["commit", "-m", "product"]);
    assert.throws(
      () =>
        execFileSync("node", [script("check-changelog.mjs")], {
          cwd: root,
          encoding: "utf8",
          stdio: ["ignore", "pipe", "pipe"],
          env: { ...process.env, MEOW_CI_DIFF_BASE: base },
        }),
      /adds no tagged CHANGELOG\.md bullet under \[Unreleased\]/,
    );
  });

  it("replaces marked or template bodies and keeps a hand-edited summary", () => {
    const scriptPath = script("pr-summary-should-replace.sh");
    const run = (body) => {
      try {
        execFileSync("bash", [scriptPath], { input: body, encoding: "utf8" });
        return 0;
      } catch (error) {
        return /** @type {{ status?: number }} */ (error).status ?? 1;
      }
    };
    assert.equal(run(""), 0);
    assert.equal(run("<!-- meow-pr-summary -->\n"), 0);
    assert.equal(run("## Summary\n\nHand written.\n"), 1);
    assert.equal(run("Freeform notes without a summary heading.\n"), 0);
  });
});

function script(name) {
  return join(import.meta.dirname, name);
}

function writeFixture(changelog) {
  const root = mkdtempSync(join(tmpdir(), "meow-changelog-"));
  writeFileSync(join(root, "CHANGELOG.md"), changelog);
  writeFileSync(join(root, "README.md"), "fixture\n");
  return root;
}
