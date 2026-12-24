# Home Assistant Core (unofficial snap)

Snap packaging of [Home Assistant](https://www.home-assistant.io/) Core, the
open-source home automation platform that puts local control and privacy
first.

**Unofficial.** This snap is not made, endorsed or supported by the Home
Assistant project or the Open Home Foundation. Please report problems with the
snap [here](https://github.com/parvez/home-assistant-snap/issues), not to Home
Assistant. For Home Assistant itself, see its
[documentation](https://www.home-assistant.io/docs/) and
[community forum](https://community.home-assistant.io/).

[![Get it from the Snap Store](https://snapcraft.io/static/images/badges/en/snap-store-black.svg)](https://snapcraft.io/home-assistant-core-snap)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

## Install

```bash
sudo snap install home-assistant-core-snap
```

Then open http://localhost:8123/ (or this machine's IP address on port 8123)
and follow the onboarding. See [Installing snapd](https://snapcraft.io/docs/installing-snapd)
if your system doesn't have snap support yet.

## Updates: one channel

Every stable Home Assistant release, including the monthly feature releases,
is published to `latest/stable`, and snapd installs it automatically. Monthly
releases can contain breaking changes, so skim the
[release notes](https://www.home-assistant.io/blog/).

[Home Assistant releases and their snaps](docs/HA_RELEASES.md) lists which snap
carries which release.

```bash
sudo snap refresh --hold=7d home-assistant-core-snap   # pause updates
sudo snap revert home-assistant-core-snap               # back to the previous version and its data
```

## Connections

Some features need extra permissions, connected once:

```bash
sudo snap connect home-assistant-core-snap:<name>
```

| Connection | Needed for |
|---|---|
| `raw-usb` or `serial-port` | Zigbee, Z-Wave and other USB radios |
| `bluez` | Bluetooth devices |
| `network-control` | DHCP discovery of new devices |
| `hardware-observe` | USB discovery |
| `removable-media` | only if Home Assistant should use `/media` or `/mnt` |

Check what's connected with `snap connections home-assistant-core-snap`.

## Where things are

- Configuration: `/var/snap/home-assistant-core-snap/current` (root only).
  `current` always points at the running revision.
- Logs: `home-assistant.log` in that folder, or
  `sudo snap logs home-assistant-core-snap`.
- Custom integrations: install them from the built-in Marketplace; their
  Python packages go into the snap's data folder automatically.

## How releases are built

[`.github/workflows/self-build.yml`](.github/workflows/self-build.yml) checks
every three hours for a new stable Home Assistant release. For each one it builds the
snap for arm64 and amd64 from the official Home Assistant source, installs it
and runs checks inside it, then publishes it as a GitHub release and to the
Snap Store (`latest/stable`). A build that fails its checks is not published.
Afterwards it opens a pull request that updates the
[release table](docs/HA_RELEASES.md).

The GitHub releases carry the snap under its original package name,
`home-assistant-snap`, for machines that install from GitHub with
[`selfbuild/ha-snap-update`](selfbuild/README.md) instead of the Snap Store.

## Build from source

```bash
git clone https://github.com/parvez/home-assistant-snap.git
cd home-assistant-snap
sudo snap install lxd && sudo lxd init --auto
sudo snap install snapcraft --classic
snapcraft pack            # builds in an LXD container
sudo snap install --dangerous ./home-assistant-snap_*.snap
```

Building takes a while and needs several GB of disk space; building on a
Raspberry Pi works but is slow.

## Security

To report a security problem, please don't open an issue; see [SECURITY.md](SECURITY.md).

## Credits and license

This started as a fork of
[giaever-online-iot/home-assistant-snap](https://github.com/giaever-online-iot/home-assistant-snap)
by Joachim M. Giæver. It has two licenses:

- **Apache License 2.0** ([LICENSE.md](LICENSE.md)) covers everything from the
  original project, including the original parts of the files changed here.
- **MITNC-1.0** ([LICENSE-MITNC](LICENSE-MITNC)) covers Parvez's own work: the
  new files and the changes listed below. Section 4 of the Apache License
  allows this.

New files (MITNC-1.0):

- `.github/workflows/self-build.yml` and `.github/workflows/zizmor.yml`
- `SECURITY.md`
- `docs/HA_RELEASES.md`, `.github/scripts/update_ha_releases.py` and
  `.github/scripts/test_update_ha_releases.py`
- everything in `selfbuild/`
- `src/python/_snap_find_library.py`
- `snap/gui/home-assistant-snap.svg` and `.png` (a new icon that replaces the
  original)

Files changed from the original project (the changes are MITNC-1.0; the
original parts stay Apache 2.0):

- `.github/dependabot.yml`
- `.github/scripts/integration_fixture.py`
- `.github/workflows/test-snap-can-build.yml`
- `README.md`
- `docs/CORE26_UPGRADE.md`
- `snap/hooks/unprepare-slot-components`
- `snap/snapcraft.yaml`
- `src/config/plug-bin`

All other files are unchanged from the original project and stay Apache 2.0.
Home Assistant itself, which this snap builds and ships, keeps its own Apache
2.0 license.
