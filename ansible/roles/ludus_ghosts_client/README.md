# ryokubaka.ludus_ghosts_client

Installs and configures the upstream [CMU SEI GHOSTS](https://github.com/cmu-sei/GHOSTS) user-emulation client (`v9.9.2`) on Windows workstations in a Ludus exercise range:

- **Real domain user logon**: Configures Windows Domain AutoLogon (`Winlogon`) for an assigned domain user from `OU=EmulatedUsers` and registers the interactive Scheduled Task `LUX-GHOSTS-Emulation`.
- **Constant Fake Internet web browsing**: Drives Google Chrome (or Edge) across the Hollownet Fake Internet catalog from [`ludus_fake_internet`](../ludus_fake_internet/README.md).
- **Word & PowerPoint document activity**: Uses native Microsoft Office COM (`Word.Application` / `PowerPoint.Application`) when MS Office is installed, or automatically falls back to LibreOffice Writer & Impress creating/opening/saving `.docx` and `.pptx` files on evaluation Windows templates.
- **LUX live management**: Writes `lux-profile.json` so LUX's **Emulation & Fake Internet** panel can inspect live status, pause/resume emulation, and swap profiles (`office_worker`, `executive`, `it_admin`, `heavy_browser`, `quiet`) over the Proxmox QEMU guest-agent.

The client runs standalone from its local `timeline.json`. LUX manages it, so no GHOSTS API server is needed.
