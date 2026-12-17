# Private host handoff

This unit supervises an existing operator-supplied Linux runtime. It does not build a game, provision accounts, initialize a database or change gameplay. Use a separate Linux machine with systemd. The FTPS job publishes only the demo website.

## Starter Blue Frog

The optional creation hook uses the server's registered character builder. It grants one per new character before the tutorial choice, including alternate characters. Existing characters receive nothing on login. It adds no privilege flags or replacement on deletion. The terminal inherits the server's menus and access settings. Review these for ordinary players before enabling it.

Run `python hosting/bluefrog.py /path/to/MMOCoreORB` on your private source checkout. The default is a read-only compatibility check. Append `--apply` to install, review the resulting diff, then rebuild and deploy your private runtime. Check the effective CharacterBuilderEnabled setting, including local overrides. The installer does not change server-wide permissions. Reference layout: swgemu/Core3 403893d9b9f8e6fa712fbb3cb1fcd8f0fe45bb79.

If the inventory or grant fails, creation stops before client attachment. Test first on a disposable database. Verify normal and tutorial starts, use the item on a non-admin character, finish the tutorial, then reconnect and verify exactly one item. Check for custom grants outside the common starter list on modified forks. Neither runtime compatibility nor actual inventory interaction has been verified in a running game.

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

## Free buffs

Run `python hosting/buffs.py /path/to/MMOCoreORB` to check compatibility, then repeat with `--apply` on a clean private checkout. Review both the terminal Lua and SUI handler changes, rebuild and deploy together. The starter grant is installed separately. All character builder terminals sharing the template get this menu. It preserves the existing Enhance Character action.

The Bespin Nights preset lasts eight hours. Edit hosting/buffs.inc before applying for a different balance. Doctor uses a custom Janta-style +2800 per stat on Health, Strength, Constitution, Action, Quickness and Stamina. Dancer adds 1100 Mind. Musician adds 1100 each to Focus and Willpower. Stronger existing effects stay intact, equal effects refresh without shortening longer timers and weaker ones are replaced individually. No credits or consumables are taken.

Squad Leader grants solo players +15 terrain movement, +15 burst run, +10 group melee defense and +10 group ranged defense in Core3's squadleader slot. Grouped users skip this preset. All buffs combines the eligible choices in one click. These are custom values, not a claim about stock consumable stats. Verify with a normal character on your private host, including joining and leaving a group, reconnecting and checking that real leader bonuses replace the solo effect.
