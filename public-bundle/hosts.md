# Hosts

The host agent is the software on a machine that takes leases. It enrolls,
heartbeats, brings up one WireGuard tunnel, and runs the jobs the control
plane assigns. Inference runs in a container that is reachable through the
host's WireGuard address. Payment and lease grants stay on the control plane.

Code, flash notes, and the installer reference are in
[hyperme-sh/hypermesh-host](https://github.com/hyperme-sh/hypermesh-host).
The public host page is [hyperme.sh/hosts](https://hyperme.sh/hosts).

## Supported classes

Guided setup completes enrollment and certification for:

| Hardware | Memory | Image |
|---|---|---|
| NVIDIA Jetson AGX Orin 64GB | 56 to 66 GiB | JetPack 7.2.1 / L4T R39.2.1. Flash notes: `deploy/agx/first-boot.md` in the host repository. |
| NVIDIA Jetson Orin NX 16GB, documented for the Seeed reComputer Super J4012 | 14 to 17 GiB | JetPack 6.2 / L4T 36.4.3, or JetPack 7.2.0 / L4T 39.2.0. Flash notes: `deploy/seeed-j4012/` in the host repository. |

Confirm the flashed image with `cat /etc/nv_tegra_release` before installing.
AGX Orin 64GB expects R39 revision 2.1. Super J4012 expects R36 revision 4.3
or R39 revision 2.0, matching the package you flashed. Power tables differ.
AGX 64GB uses the AGX table (the Dev Kit default is 30W, id 2). Super J4012
uses the Orin NX Super table. Read the ids on the box with `sudo nvpmodel -q`.

`hypermesh-host inspect` can fingerprint other hardware. That fingerprint does
not enroll the machine and does not certify it.

Published host builds today are **test** builds. The test network's hosts and
prices are for testing, and host payouts on that network are not paid.

## Install

Host setup is one guided flow on Linux with systemd. Download the release
verifier from [hyperme.sh/hosts](https://hyperme.sh/hosts). It checks the
publisher signature and the installer checksum, then writes a verified
`hypermesh-host` binary. It does not start a service.

```sh
python3 ./hypermesh-bootstrap.py --channel test
sudo ./hypermesh-host
```

The default channel is `prod`, which has no published release yet, so pass
`--channel test`. The installer checks hardware, memory, disk, and network,
shows the package and headless changes it proposes, and asks for approval.
You approve the host in a browser on any device. Enrollment happens before
machine changes, so a reboot does not require another sign-in.

`--yes` records that consent once:

```sh
sudo ./hypermesh-host --yes
```

Docker Engine with the NVIDIA container runtime must already be installed.
The installer proposes WireGuard tools, and `wireguard-go` when the kernel
module is missing. The AGX Orin image uses userspace WireGuard through
`hypermesh-wg.service`.

If setup is interrupted, `hypermesh-onboarding.timer` resumes it. Running
`sudo ./hypermesh-host` again resumes it too.

After certification, selling is controlled on the box:

```sh
sudo hypermesh-host sell status
sudo hypermesh-host sell pause
sudo hypermesh-host sell resume
```

Until certification passes, the host is not eligible to sell. `sell pause`
and `sell resume` are the owner's own controls; Hypermesh never pauses a host
itself. The full question list,
unattended flags, and stop conditions are in
[docs/first-install-guide.md](https://github.com/hyperme-sh/hypermesh-host/blob/main/docs/first-install-guide.md).

### Enroll-token path

Automation and the experimental secondary path enroll with a one-time token
from the portal (**Host enroll** on the test plane:
`https://portal.test.hyperme.sh/dashboard/hypermesh/host/enroll`) instead of
the browser device-code flow. The token is read from `HYPERMESH_ENROLL_TOKEN`
or a file. It is not a command-line argument. The manual AGX entry point is
`hypermesh-host agx`, which requires a host name. See the host repository
README for the flags and the env file.

The control-plane URL, tenant id, and state directory are the usual settings:

```bash
HYPERMESH_CONTROL_PLANE_URL=https://api.test.hyperme.sh
HYPERMESH_TENANT_ID=<tenant id from host enroll>
HYPERMESH_ENROLL_TOKEN=<one-time token>
HYPERMESH_STATE_DIR=/var/lib/hypermesh
```

After enroll, the device secret lives in `$STATE_DIR/device.json` at mode
`0600`. The enroll token itself is not stored. A wiped disk re-enrolls with
the normal first run. Re-enrolling the same host name under the same owner
retires the previous installation's credentials and WireGuard peer.

## What the agent does

The `hypermesh-agent` systemd unit loops:

1. Use the enrolled identity (`hm_dev_…` bearer token and `X-Tenant-ID`).
2. Heartbeat about every 30 seconds with build, sell state, image hash,
   thermals, loaded model hash, and uptime.
3. Apply the WireGuard session the control plane allocated. The private key
   is generated on the host and does not leave it.
4. Pull one job about every 15 seconds and post the result.
5. Optionally self-update when `HYPERMESH_UPDATE_CHANNEL` is `test` or
   `prod`. The agent verifies a signature and checksum, waits for a running
   lease to finish, and rolls back if the new binary does not heartbeat.

Job kinds and routes are listed in [Control plane API](control-plane.md).
Certification collects the image hash, uptime, and thermals and, when a local
completions endpoint is up, sends a fixed probe that must return a real
answer. A reboot since the last successful certification fails the run.
Measurements are bound to the software inventory and expire after 24 hours.
The control plane decides whether the device may take a new lease.

`lease_start` starts the inference container with `--runtime=nvidia`, waits
for health on the container and through the tunnel listener, and reports the
model file hash. The listener binds to the WireGuard interface on
`HYPERMESH_LISTEN_PORT` (default 8080). The model file is the only host mount,
and it is read-only. The container has no log driver and no core dumps. The
agent does not log prompts or completions.

`instance_check` calls the local completions endpoint and fails unless the
response contains a real message. An unsafe container configuration fails the
check before the probe is sent.

## Updates

Leave the device secret in place. On the test channel the agent can update
itself, or you can install a newly verified `hypermesh-host` / agent binary
and restart `hypermesh-agent`. A box that still has a device id and has lost
`device.json` cannot reuse the old secret. Issue a new enroll token for that
device.

Factory images that already contain the agent are not the current install
path. Flash the board, then run the installer.
