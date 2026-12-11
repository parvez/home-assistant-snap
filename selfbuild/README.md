# Self-built snap, one rolling stream

`.github/workflows/self-build.yml` checks twice a day for a new stable Home
Assistant release. When there is one, it builds this snap for arm64 and amd64,
checks that `import orjson` inside the snap loads the patched meteorjson fork,
and publishes the files as this repo's **latest** release. There are no
monthly channels: the Pi always installs whatever is latest.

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

sudo snap save home-assistant-snap      # backup before the first switch
sudo ha-snap-update                     # first install, run by hand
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
