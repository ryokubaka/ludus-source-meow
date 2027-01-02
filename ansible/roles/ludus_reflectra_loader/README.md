# ryokubaka.ludus_reflectra_loader (1.1.0)

Installs [Reflectra](https://github.com/k1ng0fn0th1ng/reflectra), a Crystal Palace User-Defined Reflective Loader (UDRL), on Kali for the LUX Red Infrastructure payload workflow.

## What it provides

- Build toolchain: `mingw-w64`, `nasm`, `xxd`, `make`, `gcc`, `git`, `curl`, `default-jre-headless`, `qemu-guest-agent`
- Upstream Reflectra cloned to `/opt/reflectra`. `install.sh` fetches the Tradecraft Garden source and builds `libtcg`. The Crystal Palace jar is already bundled at `crystalpalace/crystalpalace.jar`
- `dist/link`, the Crystal Palace linker `build.sh` calls, recreated as a Java launcher over the bundled `crystalpalace.jar` (current Crystal Palace ships no `dist/link`)
- Loader Makefile inlines string operations (`-minline-all-stringops`) so gcc 16 does not emit external `memcpy` calls the position-independent loader cannot relocate
- `/usr/local/bin/lux-reflectra <dll_path> <output_dir>` — serialized (`flock`) wrapper that runs Reflectra's `build.sh` and writes `out.x64.bin`, `rules.yar`, and `stub.exe`
- `/opt/lux-reflectra-artifacts/` for per-slot generated payload manifests and files read by LUX

## Notes

- `install.sh` needs Internet access during range deploy to fetch the Tradecraft Garden source. If Testing Mode is enabled first or downloads are blocked, the role warns and keeps deploying; rerun `/opt/reflectra/install.sh` on `kali01` once Internet is available. The role recreates `dist/link` from the bundled jar on each deploy.
- Reflectra builds x64 Windows payloads from an Adaptix `DLL` beacon (`format: "DLL"`, `arch: "x64"`). `stub.exe` is the self-contained loader delivered to targets.
