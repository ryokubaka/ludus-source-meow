// Changelog is the version. Feature branches write notes under [Unreleased].
// After merge to main, CI promotes that section and tags vX.Y.Z.
//
// Same pull-request summary flow as ludus-ux scripts/changelog-pr.sh, adapted
// to this source's [Unreleased] headings and Add / Improve / Fix / Docs tags.

import { execFileSync } from "node:child_process";

export const TAGS = ["Add", "Improve", "Fix", "Docs"];

export const PR_SUMMARY_MARKER = "meow-pr-summary";

const ADDED_BULLET = /^\+\s*- \[(?:Add|Improve|Fix|Docs)\] \*\*/;

/**
 * @param {string} markdown
 */
export function parseChangelog(markdown) {
  const lines = String(markdown).replace(/\r\n/g, "\n").replace(/\r/g, "\n").split("\n");
  /** @type {string[]} */
  const problems = [];
  /** @type {ChangelogRelease[]} */
  const releases = [];
  /** @type {ChangelogRelease | null} */
  let unreleased = null;
  /** @type {ChangelogRelease | null} */
  let current = null;
  let sectionStart = 0;

  const finish = (end) => {
    if (!current) return;
    current.raw = trimTrailingBlank(lines.slice(sectionStart, end)).join("\n");
  };

  lines.forEach((line, i) => {
    const header = /^## \[(\d+\.\d+\.\d+)\](?: [-—] (\d{4}-\d{2}-\d{2}))?\s*$/.exec(line);
    if (header) {
      finish(i);
      current = { version: header[1], date: header[2] || "", line: i + 1, bullets: [], group: "", raw: "" };
      releases.push(current);
      sectionStart = i;
      return;
    }
    if (/^## (?:\[Unreleased\]|Unreleased)\s*$/.test(line)) {
      finish(i);
      unreleased = { version: "", date: "", line: i + 1, bullets: [], group: "", raw: "" };
      current = unreleased;
      sectionStart = i;
      return;
    }
    if (/^## /.test(line)) {
      finish(i);
      problems.push(`CHANGELOG.md:${i + 1}: header must be "## [X.Y.Z] - YYYY-MM-DD" or "## [Unreleased]"`);
      current = null;
      return;
    }
    if (!current) return;
    const group = /^\*\*(.+)\*\*\s*$/.exec(line);
    if (group) {
      current.group = group[1];
      return;
    }
    if (/^- /.test(line)) {
      current.bullets.push({ text: line, line: i + 1, group: current.group });
    }
  });
  finish(lines.length);
  return { releases, unreleased, problems };
}

/**
 * @param {string[]} lines
 */
function trimTrailingBlank(lines) {
  let end = lines.length;
  while (end > 0 && lines[end - 1].trim() === "") end -= 1;
  return lines.slice(0, end);
}

/**
 * @param {string} version
 */
function semver(version) {
  return version.split(".").map(Number);
}

/**
 * @param {string} a
 * @param {string} b
 */
function newer(a, b) {
  const [x, y] = [semver(a), semver(b)];
  for (let i = 0; i < 3; i += 1) if (x[i] !== y[i]) return x[i] > y[i];
  return false;
}

/**
 * Up to three distinct **Title** values, in order.
 * @param {Array<{ text: string } | string>} bullets
 * @param {number} [limit]
 */
export function featureTitles(bullets, limit = 3) {
  /** @type {string[]} */
  const titles = [];
  const seen = new Set();
  for (const bullet of bullets) {
    const text = typeof bullet === "string" ? bullet : bullet.text;
    const match = /^- (?:\[[A-Za-z]+\] )?\*\*([^*]*)\*\*/.exec(text);
    if (!match) continue;
    const title = match[1].replace(/\s+$/, "");
    if (!title || seen.has(title)) continue;
    seen.add(title);
    titles.push(title);
    if (titles.length === limit) break;
  }
  return titles;
}

/**
 * Pull request title join: "A", "A and B", "A, B, and C".
 * @param {string[]} titles
 */
export function joinPrTitles(titles) {
  if (titles.length <= 1) return titles[0] ?? "";
  if (titles.length === 2) return `${titles[0]} and ${titles[1]}`;
  return `${titles[0]}, ${titles[1]}, and ${titles[2]}`;
}

/**
 * @param {string} raw
 */
function summaryBullets(raw) {
  return raw
    .split("\n")
    .filter((line) => /^- \[[A-Za-z]+\] /.test(line))
    .map((line) => line.replace(/^- \[[A-Za-z]+\] /, "- "));
}

/**
 * @param {string} markdown
 * @param {{ branch?: string, version?: string }} [options]
 */
export function prSummaryFromChangelog(markdown, options = {}) {
  const { releases, unreleased } = parseChangelog(markdown);
  const branch = options.branch ?? "";
  let version = options.version ?? "";
  if (!version) {
    const fromBranch = /^v(\d+\.\d+\.\d+)$/.exec(branch);
    if (fromBranch) version = fromBranch[1];
  }

  /** @type {ChangelogRelease | null} */
  let section = null;
  let prefix = "";
  if (version) {
    section = releases.find((release) => release.version === version) ?? null;
    prefix = `v${version}`;
  }
  if (!section || summaryBullets(section.raw).length === 0) {
    if (unreleased && summaryBullets(unreleased.raw).length > 0) {
      section = unreleased;
      prefix = "Unreleased";
    }
  }
  if ((!section || summaryBullets(section.raw).length === 0) && releases[0]) {
    section = releases[0];
    prefix = `v${releases[0].version}`;
  }

  const bullets = section ? summaryBullets(section.raw) : [];
  const titles = featureTitles(bullets);
  if (bullets.length === 0 || !prefix || titles.length === 0) return { skip: true, title: "", body: "" };

  const body = `## Summary\n\n${bullets.join("\n")}\n\n<!-- ${PR_SUMMARY_MARKER} -->\n`;
  return { skip: false, title: `${prefix} - ${joinPrTitles(titles)}`, body };
}

/**
 * @param {string} file
 */
export function isProductPath(file) {
  if (/\.test\.mjs$/.test(file)) return false;
  if (/^(?:blueprints|ansible|templates|docs|scripts)\//.test(file)) return true;
  return (
    file === "README.md" ||
    file === "CONTRIBUTING.md" ||
    file === "source.yml" ||
    file === ".github/workflows/README.md" ||
    file.startsWith(".github/")
  );
}

/**
 * @param {string} text
 * @param {number} line
 * @param {boolean} strict
 * @param {string[]} problems
 */
function lintBullet(text, line, strict, problems) {
  const at = `CHANGELOG.md:${line}`;
  const parsed = /^- \[(\w+)\] (?:\*\*(.+?)\*\*)?/.exec(text);
  if (!parsed || (strict && !parsed[2])) {
    problems.push(`${at}: bullet must start with ${strict ? '"- [Tag] **Title**"' : '"- [Tag]"'}`);
    return null;
  }
  const [, tag, title] = parsed;
  if (!TAGS.includes(tag)) problems.push(`${at}: unknown tag [${tag}] (use ${TAGS.join(", ")})`);
  return { tag, title: title ?? "" };
}

/**
 * @param {{
 *   text: string,
 *   productFiles?: string[],
 *   addedLines?: string[],
 * }} input
 * @returns {string[]}
 */
export function lintChangelog(input) {
  const { releases, unreleased, problems } = parseChangelog(input.text);
  if (releases.length === 0) problems.push("CHANGELOG.md: no release headers");

  const seenVersions = new Set();
  releases.forEach((release, index) => {
    if (seenVersions.has(release.version)) {
      problems.push(`CHANGELOG.md:${release.line}: ${release.version} appears twice`);
    }
    seenVersions.add(release.version);
    const next = releases[index + 1];
    if (next && !newer(release.version, next.version)) {
      problems.push(`CHANGELOG.md:${release.line}: ${release.version} is listed above ${next.version}; newest first`);
    }
    if (!release.date) problems.push(`CHANGELOG.md:${release.line}: ${release.version} has no date`);

    // Sections that already shipped stay as written. Only the newest release
    // is held to "- [Tag] **Title**", matching ludus-ux strict mode.
    if (index !== 0) return;

    const titles = new Map();
    const texts = new Set();
    let lastGroup = null;
    let lastTag = -1;
    for (const bullet of release.bullets) {
      const parsed = lintBullet(bullet.text, bullet.line, true, problems);
      if (!parsed) continue;
      if (texts.has(bullet.text)) {
        problems.push(`CHANGELOG.md:${bullet.line}: repeats an earlier bullet in ${release.version}`);
      }
      texts.add(bullet.text);
      if (bullet.group !== lastGroup) {
        lastGroup = bullet.group;
        lastTag = -1;
      }
      const order = TAGS.indexOf(parsed.tag);
      if (order >= 0 && order < lastTag) {
        problems.push(
          `CHANGELOG.md:${bullet.line}: [${parsed.tag}] comes after [${TAGS[lastTag]}]; order is ${TAGS.join(", ")}`,
        );
      }
      if (order >= 0) lastTag = Math.max(lastTag, order);
      const key = `${bullet.group}\0${parsed.title.toLowerCase()}`;
      if (parsed.title && titles.has(key)) {
        problems.push(`CHANGELOG.md:${bullet.line}: title "${parsed.title}" is already used on line ${titles.get(key)}`);
      }
      if (parsed.title) titles.set(key, bullet.line);
    }
  });

  if (releases.length > 0) {
    const older = new Set(releases.slice(1).flatMap((release) => release.bullets.map((bullet) => bullet.text)));
    for (const bullet of releases[0].bullets) {
      if (older.has(bullet.text)) problems.push(`CHANGELOG.md:${bullet.line}: copied from an older release`);
    }
  }

  if (unreleased) {
    const titles = new Map();
    let lastGroup = null;
    let lastTag = -1;
    for (const bullet of unreleased.bullets) {
      const parsed = lintBullet(bullet.text, bullet.line, true, problems);
      if (!parsed) continue;
      if (bullet.group !== lastGroup) {
        lastGroup = bullet.group;
        lastTag = -1;
      }
      const order = TAGS.indexOf(parsed.tag);
      if (order >= 0 && order < lastTag) {
        problems.push(
          `CHANGELOG.md:${bullet.line}: [${parsed.tag}] comes after [${TAGS[lastTag]}]; order is ${TAGS.join(", ")}`,
        );
      }
      if (order >= 0) lastTag = Math.max(lastTag, order);
      const key = `${bullet.group}\0${parsed.title.toLowerCase()}`;
      if (parsed.title && titles.has(key)) {
        problems.push(`CHANGELOG.md:${bullet.line}: title "${parsed.title}" is already used on line ${titles.get(key)}`);
      }
      if (parsed.title) titles.set(key, bullet.line);
    }
  }

  if (input.productFiles && input.productFiles.length > 0) {
    const unreleasedTexts = new Set((unreleased?.bullets ?? []).map((bullet) => bullet.text));
    const added = input.addedLines ?? [];
    const inUnreleased = added.some((line) => {
      if (!ADDED_BULLET.test(line)) return false;
      return unreleasedTexts.has(line.slice(1));
    });
    if (!inUnreleased) {
      problems.push("this change edits the product and adds no tagged CHANGELOG.md bullet under [Unreleased]");
    }
  }

  return problems;
}

/**
 * @param {string} diffBase
 */
export function productDiff(diffBase) {
  if (!/^[0-9a-f]{7,40}$/i.test(diffBase)) {
    return { error: "MEOW_CI_DIFF_BASE is not a commit sha", productFiles: [], addedLines: [] };
  }
  const names = execFileSync("git", ["diff", "--name-only", `${diffBase}...HEAD`], { encoding: "utf8" })
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean);
  const diff = execFileSync("git", ["diff", "-U0", `${diffBase}...HEAD`, "--", "CHANGELOG.md"], { encoding: "utf8" });
  const addedLines = diff.split("\n").filter((line) => line.startsWith("+") && !line.startsWith("+++"));
  return { error: "", productFiles: names.filter(isProductPath), addedLines };
}

/**
 * @typedef {{
 *   version: string,
 *   date: string,
 *   line: number,
 *   bullets: { text: string, line: number, group: string }[],
 *   group: string,
 *   raw: string,
 * }} ChangelogRelease
 */
