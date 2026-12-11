# Self-built snap, one rolling stream

`.github/workflows/self-build.yml` checks twice a day for a new stable Home
Assistant release. When there is one, it builds this snap for arm64 and amd64,
checks that `import orjson` inside the snap loads the patched meteorjson fork,
and publishes the files as this repo's **latest** release. There are no
monthly channels: the Pi always installs whatever is latest.

## Stepping up one release at a time

To catch problems release by release, each month's last patch release can be
built from the recipe the snap maintainer used for it, then installed one at a
time with `sudo ha-snap-update --version <version>`. Only 2026.12.2 and later
have the orjson fix; the earlier builds are for stepping only.

| Step | Version | Build from `recipe_ref` | Notes |
|---|---|---|---|
| 1 | 2025.11.1 | none: Snap Store `2025.11/stable` | |
| 2 | 2025.12.5 | `7bc823b1c68e7ed4507e5e12b0dc0182485bce74` | |
| 3 | 2026.1.3 | `bd08861a3e6f2e9e4b48e955a1c7ff962c56ffd1` | |
| 4 | 2026.2.3 | `1eb8e1df4f10714964588483956e41cbe195f99a` | |
| 5 | 2026.3.4 | `4b7cb27ae2ce5d3d61f8215939f3d41390f63e4c` | Python 3.13 → 3.14 |
| 6 | 2026.4.4 | `71e8b885d15322d8397b9be2c69bad70f2a8a0c9` | |
| 7 | 2026.5.4 | `c90f652640c7277d8cfeb95a0e2416a17eb5dd14` | |
| 8 | 2026.6.4 | `4048694d3d3e21387615f991cd19b1e5030c31b8` | |
| 9 | 2026.7.4 | `4e70744d677ce937d0b15c36a0c94fc5ea8457b9` | Snap base core24 → core26 |
| 10 | 2026.8.3 | `c1c0af8222621b1a9afbdd3d672623ba54ee2482` | |
| 11 | 2026.9.4 | `1da3e47a45d2b13af285b1190aeca21c13173cc7` | |
| 12 | 2026.10.4 | `73996768710d91c675b19718430b2160b25ff8e5` | |
| 13 | 2026.11.3 | `dffe3194acd32855b731c8e3026a581baa605f7b` | Marketplace replaces HACS |
| 14 | 2026.12.2 | none: this branch | orjson fix |

Build a step: Actions → "Self-build snap (rolling)" → Run workflow, with
`recipe_ref` set to the commit above and `arm64_only` ticked. Older builds are
never marked "latest", so they can't move the Pi backwards.

At each step on the Pi:

1. Read the release's "Backward-incompatible changes" for integrations you use.
2. `sudo ha-snap-update --version <version>`
3. When it's back up: Settings → System → **Repairs**. Fix everything listed
   before the next step: these are the warnings about things that a later
   release removes.
4. Settings → System → **Logs**, then check your devices and a few automations.
5. If something broke: `sudo snap revert home-assistant-snap` returns to the
   previous step with its data as it was before the upgrade.

Keep the timer off until you reach the last step.

## Set up the Pi (once)

```bash
sudo curl -fsSL -o /usr/local/sbin/ha-snap-update \
  https://raw.githubusercontent.com/parvez/home-assistant-snap/master/selfbuild/ha-snap-update
sudo chmod 755 /usr/local/sbin/ha-snap-update
for u in ha-snap-update.service ha-snap-update.timer; do
  sudo curl -fsSL -o /etc/systemd/system/$u \
    https://raw.githubusercontent.com/parvez/home-assistant-snap/master/selfbuild/$u
done
sudo systemctl daemon-reload
```

When you're on the newest release, turn on automatic updates:

```bash
sudo systemctl enable --now ha-snap-update.timer
```

## Day to day

- `sudo ha-snap-update --check` shows whether a newer release exists.
- `journalctl -u ha-snap-update` shows what the timer installed.
- `sudo snap revert home-assistant-snap` undoes the last install.
- Build a specific version: Actions → "Self-build snap (rolling)" →
  Run workflow, and enter the version.

If a build fails (for example, when Home Assistant needs a newer Python),
nothing is published and the Pi stays where it is. Use **Sync fork** on GitHub
to pull in the upstream recipe fixes, and the next run builds again.
