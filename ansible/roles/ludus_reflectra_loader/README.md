# ryokubaka.ludus_reflectra_loader (1.1.0)

Installs [Reflectra](https://github.com/k1ng0fn0th1ng/reflectra), a Crystal Palace User-Defined Reflective Loader (UDRL), on Kali for the LUX Red Infrastructure payload workflow.

## What it provides

- Build toolchain: `mingw-w64`, `nasm`, `xxd`, `make`, `gcc`, `git`, `curl`, `default-jre-headless`, `qemu-guest-agent`
- Upstream Reflectra cloned to `/opt/reflectra`, with `install.sh` fetching Crystal Palace (`crystalpalace/crystalpalace.jar`) and the Tradecraft Garden source it builds into `libtcg`
- `dist/link`, the Crystal Palace linker `build.sh` calls, recreated as a Java launcher over the bundled `crystalpalace.jar` (current Crystal Palace ships no `dist/link`)
- `/usr/local/bin/lux-reflectra <dll_path> <output_dir>` — serialized (`flock`) wrapper that runs Reflectra's `build.sh` and writes `out.x64.bin`, `rules.yar`, and `stub.exe`
- `/opt/lux-reflectra-artifacts/` for per-slot generated payload manifests and files read by LUX

## Notes

- `install.sh` needs Internet access during range deploy to fetch Crystal Palace and the Tradecraft Garden source. If Testing Mode is enabled first or downloads are blocked, the role warns and keeps deploying; rerun `/opt/reflectra/install.sh` on `kali01` once Internet is available, then redeploy so `dist/link` is recreated.
- Reflectra builds x64 Windows payloads from an Adaptix `DLL` beacon (`format: "DLL"`, `arch: "x64"`). `stub.exe` is the self-contained loader delivered to targets.
