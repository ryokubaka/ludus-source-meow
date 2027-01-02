# ryokubaka.ludus_fake_internet

Deploys an isolated offline **Fake Internet** on a Debian 13 VM using upstream [Hollownet](https://github.com/simeononsecurity/Hollownet).

## What it provides
- **Catch-all DNS** (UDP/TCP 53) resolving every external domain to the Hollownet VM IP
- **Per-site HTTPS certificates** signed by an auto-generated lab Root CA (`http://<inet-ip>/_hn/root.crt`)
- **400+ predefined websites** (Hollownet's 110 built-in domains merged with 302 additional curated front pages across search, news, video, social, forums, reference, shopping, corporate, docs, government/water/ICS, finance, cloud, and travel)
- **OS connectivity check responses** (Windows NCSI, Chrome, Firefox, Ubuntu) so isolated ranges report normal connectivity without captive portal popups
- **Live custom overlays** under `/var/lib/hollownet/custom/<domain>/index.html` (including pre-seeded municipal water & SCADA advisory pages, plus live publishing from LUX's **Emulation & Fake Internet** panel)

## Variables

| Variable | Default | Purpose |
|---|---|---|
| `ludus_fake_internet_version` | `v1.0.3` | Hollownet tag |
| `ludus_fake_internet_answer_ip` | *(empty)* | Address returned for every name. Empty reads this VM's address each time the service starts |
| `ludus_fake_internet_seed` | `ironwater-2026` | Seed for generated pages |
