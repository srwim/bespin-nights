# Bespin Nights

Three simulated servers, one per engine the tracker supports. None has a playable game world.

| Server | Engine | Era | Address |
|---|---|---|---|
| Bespin Nights | Core3 | Pre-CU | https://arok.ai/bespin-nights/ |
| Echo Drift | Source | NGE | https://arok.ai/bespin-nights/echo-drift/ |
| Wroshyr Hollow | Holocore | CU | https://arok.ai/bespin-nights/wroshyr-hollow/ |

Names, engines and population curves are in `servers.json`, which `status.php`, `lab.py` and `verify.py` all read. `core3_status_server.py` has its own copy of the Bespin Nights curve. `site.css` and `status.js` are shared; each page sets its own colors and fonts. A new server needs an entry there, a folder with a page and art, and its folder name in `.htaccess`, `deploy.py` and `deploy.yml`.

A simulated Core3 population feed for private testing of the r/swg tracker and SWG Unified Launchpad. There is no playable game world.

## Test the Windows Launchpad

Double-click **Start-Lab.cmd** or run `python lab.py` with Python 3.10 or newer on the launcher PC. In Add server, paste **http://127.0.0.1:8787/server.json**. For the other two, paste **http://127.0.0.1:8787/echo-drift/server.json** and **http://127.0.0.1:8787/wroshyr-hollow/server.json**. This local HTTP origin listens only on loopback. It serves a private registry, a banner, and a single SHA-256 checked text patch. TCP 44453 accepts the launcher's liveness check, TCP 44455 returns simulated population XML (characters only, like a real Core3 server), and `/status.json` returns simulated accounts and characters, which the launcher card shows. No credentials are accepted. Stop with Ctrl+C.

With an imported base client, Install should place `bespin-lab/check.txt` in the isolated lab folder. Stop the lab and run `python lab.py --revision 2`, then update again. The test listing intentionally downloads no executable. Use the automated test below for process launch. Keep the local registry out of public listings.

### Automated verification

Run `python -m unittest discover`. The C# smoke test uses independent temporary ports. Build your .NET 8 Launchpad core library, then run `python smoke/run.py`. The default DLL path assumes a sibling **SWG Unified Launchpad** checkout. Override it with `python smoke/run.py "-p:LauncherCore=C:\path\to\SwgLaunchpad.Core.dll"`. The test starts and stops the fixture, verifies discovery, status, patching, repair and login configuration, then launches a local test process in a temporary directory. It never starts a game client.

### Private game host

See [hosting notes](hosting/README.md) for the optional Linux service and live manifest mode. No game engine, client or art archives are included. The public website continues to use simulated counts.

## Website deployment

Push to main or run Deploy Bespin Nights manually. Set FTP_SERVER to the cPanel FTP endpoint without a URL scheme, FTP_USERNAME and FTP_PASSWORD to a dedicated FTPS account rooted at the site's bespin-nights folder. The workflow sets FTP_TLS_NAME to the cPanel server name for TLS verification on both control and data connections. Update this value if the hosting account moves. Explicit FTPS defaults to port 21. Set the optional FTP_PORT secret only if the provider specifies a different explicit FTPS port. The workflow tests the feed, uploads the public files, then checks the HTTPS site. Apache must allow mod_rewrite and PHP. The static status.json is a local fixture only.

## Private playtest

- Name the submission Bespin Nights (test).
- Use https://arok.ai/bespin-nights/ and https://arok.ai/bespin-nights/status.json.
- Choose Core3 and Pre-CU. Use banner.png for the banner.
- Keep simulated counts out of production listings.

The PHP endpoint samples a daily curve each minute and reports simulated accounts and characters, plus the peak of each in the trailing 24 hours. The separate Python simulator serves XML on port 44455. Run `python core3_status_server.py --host 127.0.0.1` to test it locally.

## Game account registration

The launcher and site share https://arok.ai/bespin-nights/#register. The default page is closed. HostGator never receives player passwords. Registration uses a hosted signup page on the future account service.

After verifying a new ordinary account can log in to the correct game database, set the GitHub Actions repository variable BESPIN_REGISTRATION_URL to the HTTPS signup page including its path. Use a public page URL without credentials or query parameters. Run Deploy Bespin Nights manually and test the Create account button from the site and Launchpad. Remove the variable and redeploy to close registration. The account service must also enforce its own registration policy.
