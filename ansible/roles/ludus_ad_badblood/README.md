# ryokubaka.ludus_ad_badblood

Populates a Ludus Active Directory Domain Controller with hundreds of synthetic domain users, nested security groups, organizational units, corporate GPOs, and ACL paths using upstream [BadBlood](https://github.com/davidprowe/BadBlood) (downloaded directly as an archive with no Git client required), plus a deterministic `OU=EmulatedUsers` pool for CMU SEI GHOSTS workstation user emulation.

Generated content is seeded, so every range built from the same blueprint gets the same directory. The range's own domain-joined computers are left out of the generated permissions.

## Key variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_badblood_seed` | `2026` | Seed for generated content |
| `ludus_badblood_zip_url` | pinned commit `b3c6325` | Upstream archive |
| `ludus_badblood_user_count` | `350` | Number of synthetic domain users to populate |
| `ludus_badblood_group_count` | `60` | Number of synthetic security groups |
| `ludus_badblood_create_random_gpos` | `true` | Create and link realistic corporate GPOs to domain OUs |
| `ludus_badblood_random_gpo_count` | `12` | Number of corporate GPOs to create |
| `ludus_badblood_npc_ou` | `EmulatedUsers` | OU holding deterministic accounts for GHOSTS AutoLogon |
| `ludus_badblood_npc_password` | `WaterOps2026!` | Password for deterministic emulated-user accounts |
| `ludus_badblood_force` | `false` | Re-run even if `C:\ProgramData\ludus_ad_badblood.done` exists |
