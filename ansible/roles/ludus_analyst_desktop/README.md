# ludus_analyst_desktop (1.0.0)

Gives an analyst host quick access to the range's defensive tools.

## Why this role exists

Defenders are told to open bookmarked tools, and nothing created those bookmarks.

## Task flow

1. Finds Security Onion, Velociraptor, OpenVAS, BloodHound, and FUXA by role in the range config.
2. Windows: adds an **Exercise tools** folder to the Edge and Chrome bookmarks bar and to the public desktop.
3. Linux: installs common investigation tools and lists the blue hosts and tool links in `/etc/motd`.

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_analyst_tools` | five tools | Role, label, and URL pattern for each tool |
| `ludus_analyst_extra_links` | `[]` | Extra `{name, url}` links |
| `ludus_analyst_folder` | `Exercise tools` | Folder name |
| `ludus_analyst_linux_packages` | see defaults | Packages for a Linux analyst host |

Links hold addresses, so run the role again after cloning a range.
