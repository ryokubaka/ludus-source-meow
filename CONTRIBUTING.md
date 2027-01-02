# Contributing

This repo is a [Ludus source](https://docs.ludus.cloud/docs/using-ludus/sources) — a versioned bundle of blueprints (and optionally templates / Ansible) that users add with `ludus source add`.

## Source Layout

```text
blueprints/
└── starter-lab/             each: blueprint.yml, range-config.yml, requirements.yml?, README.md
docs/                        Dummy-friendly Packer / template notes (see docs/README.md)
templates/                   Packer templates (one dir per template)
ansible/
├── roles/                   Roles (dirs or git submodules pinned to tags)
└── collections/             Collections (dirs with galaxy.yml, or submodules)
source.yml                   Source metadata
scripts/                     release.mjs (changelog → tag / GitHub Release); changelog-pr.mjs (PR title / summary)
.gitattributes               Shell script line endings (LF) and related git attrs
.gitmodules                  Submodule definitions (absolute upstream URLs)
```

## How to Add a Blueprint

1. Create `blueprints/<id>/` (`id`: lowercase, dashes)
2. Add required files (below)
3. Deploy end-to-end before merging
4. Document in the root `README.md` blueprints table

## Blueprint Directory Layout

```text
blueprints/my-ad-lab/
├── blueprint.yml          Required — display metadata
├── range-config.yml       Required — Ludus range configuration
├── requirements.yml       Optional — Galaxy / off-Galaxy roles & collections
├── README.md              Required — diagram, VMs, credentials, attack paths
└── exercise-manifest.yml  Required for blueprints tagged `exercise` — see docs/exercise-manifest.md
```

## `blueprint.yml` Required Fields

```yaml
manifest_version: 1
id: my-ad-lab
name: "My AD Lab"
description: "..."
version: 0.1.0
config: range-config.yml

tags:
  - active-directory

min_ludus_version: "2.0.0"
```

## `requirements.yml` Format

Standard `ansible-galaxy` requirements. Declare every role/collection used in `range-config.yml` that is **not** vendored under this source's `ansible/`:

```yaml
roles:
  - name: badsectorlabs.ludus_adcs
    src: https://github.com/badsectorlabs/ludus_adcs
    version: main

collections:
  - name: badsectorlabs.ludus_windows_utils
    version: ">=1.1.35"
```

Vendored copies under `ansible/roles/` or `ansible/collections/` win — Ludus installs those pins and skips Galaxy for matching names.

## Range Config Rules

### Must Have

- `{{ range_id }}` prefix on every `vm_name`
- `{{ range_second_octet }}` for any IP references inside `role_vars` that belong to **this** range. A URL that points at another range may use an operator-replaced placeholder (for example `http://10.CTRL.99.10:8888`) when that range number is unknown at authoring time. `ludus_caldera_agent` installs the agent and leaves it stopped while that placeholder remains
- Templates from a built Ludus template list
- Ludus provisions the router. A `router.iptables_commands` list is allowed when a blueprint must admit traffic that default WAN or inter-VLAN rules would drop
- Deploys successfully end-to-end

### Should Have

- Theme-consistent hostnames
- Attacker VMs: `testing.snapshot: false` + `testing.block_internet: true` (both required if `testing:` is set; never `false`)
- DCs: `sysprep: false`; member servers: `sysprep: true`

### Must NOT Have

- Hardcoded IPs / range IDs, except an operator-replaced cross-range placeholder such as `10.CTRL.99.10`
- Real credentials or secrets

## Ansible Roles (vendored)

```text
ansible/roles/my_helper/
├── README.md                # required — what / why / task flow / variables
├── tasks/main.yml
├── defaults/main.yml
├── handlers/main.yml
├── meta/main.yml            # galaxy_info.description → Ludus catalog
└── meta/version.yml         # optional display version override
```

Every vendored role README should cover:

1. **What** the role does (one short paragraph)
2. **Why** it exists (the Ludus/SO/Adaptix failure mode it prevents)
3. **Task flow** or numbered steps
4. **Variables** table with defaults
5. Blueprint wiring / ordering notes when the role depends on another

Also list the role in the root [`README.md`](./README.md) high-level table and [`ansible/README.md`](./ansible/README.md).

Reference by directory name under `roles:` in range configs (Ludus source roles appear as `ryokubaka.<dirname>` when installed from this source).

Prefer git submodules with absolute URLs in `.gitmodules`, pinned to release tags:

```ini
[submodule "ansible/roles/ludus_example"]
  path = ansible/roles/ludus_example
  url = https://github.com/you/ludus_example.git
```

## Ansible Collections (vendored)

```text
ansible/collections/my_namespace.my_collection/
├── galaxy.yml               # namespace, name, version, description
├── roles/
└── plugins/
```

Identity comes from `galaxy.yml` (`namespace.name`), not the directory name.

## Packer Templates

```text
templates/my-debian-base/
├── my-debian-base.pkr.hcl   # include description + icon_path variables
├── icon.png                 # optional catalog icon
├── scripts/                 # shell-local helpers (must be +x in git)
├── http/                    # Linux preseed / kickstart
└── Autounattend.xml         # Windows only
```

```hcl
variable "description" {
  type    = string
  default = "Debian 12 minimal base image."
}

variable "icon_path" {
  type    = string
  default = "icon.png"
}
```

Template catalog key = `*-template` name inside the `.pkr.hcl`.

Scripts that Packer or operators run as programs must be executable **in git** (Windows `core.filemode=false` will not notice a local `chmod`):

```bash
git update-index --chmod=+x templates/my-debian-base/scripts/*.sh
```

Prefer `execute_command` that invokes `bash {{.Script}}` so a lost `+x` cannot fail the bake. Keep `*.sh` line endings LF (see `.gitattributes`); CRLF breaks shebangs on the Ludus / Packer host. Walkthrough: [docs/templates-for-dummies.md](./docs/templates-for-dummies.md).

## Local Dev Loop

```bash
ludus source add -d . --id meow --all
# edit files...
ludus source update meow -d .
ludus blueprint apply meow/starter-lab
ludus range deploy
```

When ready: push remote, `ludus source rm meow`, then `ludus source add https://github.com/ryokubaka/ludus-source-meow`.

## Changelog

Put user-facing notes under `CHANGELOG.md` **`[Unreleased]`**. Each bullet is `- [Tag] **Title** — …` with one of `[Add]`, `[Improve]`, `[Fix]`, `[Docs]`. Do not add a `## [X.Y.Z]` heading on a feature branch.

When a pull request opens, [`.github/workflows/pr-summary.yml`](./.github/workflows/pr-summary.yml) sets the title to `Unreleased - Title, title, and title` and writes `## Summary` from those bullets. Delete `<!-- meow-pr-summary -->` in the description to keep a hand-edited body.

After merge to `main`, [`.github/workflows/ci.yml`](./.github/workflows/ci.yml) runs `node scripts/release.mjs ci`:

1. If the newest versioned heading is not tagged yet, tag and publish that version, then continue in the same job.
2. Promote `[Unreleased]` to the next **patch** (`v1.1.2` → `v1.1.3`), commit `chore(release): vX.Y.Z`, tag, and create the GitHub Release.
3. For a minor or major bump, put `<!-- release: minor -->` or `<!-- release: major -->` in Unreleased.

Local check: `node --test scripts/release.test.mjs scripts/changelog.test.mjs`, `node scripts/release.mjs plan`, and `node scripts/check-changelog.mjs`. Exercise manifests: `python3 scripts/check-exercise-manifests.py` (needs PyYAML).

## Blueprint README

Every blueprint README should include a Mermaid diagram (`graph TB`), VLAN subgraphs, `10.X.*` IPs, VM table, and credentials. No emoji in Mermaid node labels.

## Questions?

[Ludus documentation](https://docs.ludus.cloud) · [BSL source (reference implementation)](https://github.com/badsectorlabs/ludus-source-bsl)
