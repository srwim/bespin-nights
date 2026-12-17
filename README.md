# Bespin Nights

A simulated Core3 population feed for private testing of the r/swg tracker and SWG Unified Launchpad. There is no playable game world.

## Deployment

Push to main or run Deploy Bespin Nights manually. Set FTP_SERVER to the cPanel FTP endpoint without a URL scheme, FTP_USERNAME and FTP_PASSWORD to a dedicated FTPS account rooted at the site's bespin-nights folder. The workflow sets FTP_TLS_NAME to the cPanel server name for TLS verification on both control and data connections. Update this value if the hosting account moves. Explicit FTPS defaults to port 21. Set the optional FTP_PORT secret only if the provider specifies a different explicit FTPS port. The workflow tests the feed, uploads six public files, then checks the HTTPS site. Apache must allow mod_rewrite and PHP. The static status.json is a local fixture only.

## Private playtest

- Name the submission Bespin Nights (test).
- Use https://arok.ai/bespin-nights/ and https://arok.ai/bespin-nights/status.json.
- Choose Core3 and Pre-CU. Use banner.png for the banner.
- Keep simulated counts out of production listings.

The PHP endpoint samples a daily curve each minute and reports the maximum for the trailing 24 hours. The separate Python simulator serves XML on port 44455. Run `python core3_status_server.py --host 127.0.0.1` to test it locally.
