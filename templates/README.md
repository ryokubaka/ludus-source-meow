# Ludus Templates

Dummy-friendly walkthrough (ISO → golden VM → range clone, plus “build destroyed the VM”): [docs/templates-for-dummies.md](../docs/templates-for-dummies.md).

| Template | Description |
|---|---|
| `securityonion-2.4-x64-template` | SO **2.4.211** (`securityonion-2.4.211-20260407.iso`). `so-setup` at range deploy. |
| `securityonion-3.3-x64-template` | SO **3.3.0** (`securityonion-3.3.0-20260911.iso`). Unattended kickstart; `so-setup` at range deploy. |
| `securityonion-3.5-x64-template` | SO **3.5.0** (`securityonion-3.5.0-20261222.iso`). Unattended kickstart; `so-setup` at range deploy. |

## Ludus template compliance

Follows [Ludus template guidance](https://docs.ludus.cloud/docs/using-ludus/templates) and [ludus-source-bsl](https://github.com/badsectorlabs/ludus-source-bsl) layout:

- Required Ludus packer variables (`proxmox_*`, `ansible_home`, `ludus_nat_interface`, …)
- Performance: `cpu_type=host`, `virtio-scsi-single`, `discard`, `io_thread`, virtio NIC on `ludus_nat_interface`
- Linux template requirements: qemu-guest-agent, SSH, python3, sudo, DHCP
- Ansible playbooks (BSL order): `ludus-linux-prereqs.yml` → `securityonion-prep.yml` → `reset-machine-id.yml` → `reset-ssh-host-keys.yml`
- Console login stays `onion:onion`. Ludus deploy SSH is `localuser:password`.
- The guest agent reports Oracle Linux id `ol`. Ludus does not ship group vars for that id, so each SO VM sets `ansible_groups: [rhel]` and uses Ludus's built-in `rhel` vars. Nothing is copied into `/opt/ludus`.

## Security Onion Packer boot

Security Onion 3.3 and 3.5 boot the vendor ISO in BIOS mode. Packer exits the ISOLINUX menu and supplies a fresh kernel command line with one `inst.ks`. Editing the default entry with Tab leaves its interactive Kickstart on the command line. That script prompts for disk erasure and starts `so-setup` at first login.

Packer attaches `http/ks.cfg` as `/ks.cfg` on a temporary CD labeled `LUDUSKS`. The directory name is historical. The installer uses local media for Kickstart and packages. It partitions only the template's SCSI disk, verifies the ISO version, copies the Security Onion payload, and enables DHCP, SSH and the QEMU guest agent. Packer uses the agent to find the guest for Ansible. Run `so-setup` at range deployment.

When changing the ISO, check the stage 2 volume label and the version in `SecurityOnion/VERSION`. A build that asks for disk confirmation has booted the wrong Kickstart. Check both CD drives and the ISOLINUX command line before retrying.

Security Onion 2.4 retains its original console sequence and shell-local provisioner.

**Shared storage note:** If Ludus `ludus` storage is CIFS/NFS, heavy concurrent VM disk I/O during packer can cause storage lock timeouts. Pause busy range VMs for the build if that happens, then resume after.

```bash
ludus templates build -n securityonion-2.4-x64-template
ludus templates build -n securityonion-3.3-x64-template
ludus templates build -n securityonion-3.5-x64-template
```

## Unit tests

Validates liburing + guest-agent RPM pairing logic (no Ludus host required):

```bash
cd templates/securityonion-2.4
bash tests/test-qemu-ga-logic.sh

cd templates/securityonion-3.3
bash tests/test-qemu-ga-logic.sh

cd templates/securityonion-3.5
bash tests/test-qemu-ga-logic.sh
```
