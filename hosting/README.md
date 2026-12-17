# Private host handoff

This unit supervises an existing operator-supplied Linux runtime. It does not build a game, provision accounts, initialize a database or change gameplay. Use a separate Linux machine with systemd. The FTPS job publishes only the demo website.

## Runtime contract

The service expects an unprivileged account named bespin, a configured database and a working runtime at /srv/bespin/runtime with an executable named core3, scripts/ and conf/config.lua. Keep the database and game data outside Git. The service can write to the runtime directory, while home directories are hidden. Give it access to its data outside /home. Back up both the runtime state and the database before changing builds.

1. Place this checkout at /opt/bespin. Run `sudo -u bespin python3 /opt/bespin/hosting/check.py /srv/bespin/runtime`. This is a layout check for literal TrePath and TreFiles settings. It neither executes Lua nor verifies archive versions.
2. After the check passes, install the unit using `sudo install -m 0644 /opt/bespin/hosting/bespin-nights.service /etc/systemd/system/`, then `sudo systemctl daemon-reload` and `sudo systemctl start bespin-nights`. Inspect startup with `journalctl -u bespin-nights -n 80`. Stop with `sudo systemctl stop bespin-nights`. Confirm your runtime's shutdown behavior before enabling unattended restarts.
3. On the Windows launcher PC, stop the simulated lab. Run `python lab.py --live game.example.org`, substituting the private hostname or IPv4 address of your server. Override --login and --status for non-default ports. Add http://127.0.0.1:8787/server.json again. The live profile has a different ID and starts no fake game listeners. It assumes a compatible client already installed as SWGEmu.exe and still serves just the test text patch.
4. Compare the launcher count with the server before login, after joining, and after logout. Check the actual login and zone transition separately. The launcher TCP probe alone cannot prove a game session. Stop the server and confirm the count becomes unavailable rather than falling back to sample data.

## Feature acceptance checklist for a supplied build

[SWGFlurry](https://github.com/Thrax989/SWGFlurry) is a reference for custom professions, housing and planets. Its sample configuration lists custom archives and comments out space zones. No assumption of playable spaceflight follows from the zone names.

- An ordinary account can select a profession at the staging terminal and enter a match without staff permissions. Repeat selection must not duplicate rewards.
- Learn beyond the original skill budget, log out, reconnect and verify the full skill list. Confirm prerequisites remain consistent with the intended rules.
- Visit each added world with a compatible client. Verify travel, collision and persistent housing after restart.
- Test cosmetic color selection with a second observer and after reconnect.
- Verify launch to space, movement, docking and return to ground separately before claiming JTL support.

These are test targets, not features implemented by the hosting unit.
