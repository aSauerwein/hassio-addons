# Sheet Happens for Home Assistant

![Sheet Happens](logo.png)

[![Add the Sheet Happens app repository to Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FaSauerwein%2Fhassio-addons)

Scan to PDF and print from Home Assistant's sidebar. Connect to an existing [Sheet Happens server](https://github.com/aSauerwein/sheet-happens) to share its print queue and 24-hour scan history, or use an Ethernet printer directly.

1. Click the button above and confirm **Add** in Home Assistant.
2. Go to **Settings → Apps → Install app**. Search for **Sheet Happens** and install. The first build can take several minutes.
3. Choose a connection mode in **Configuration**, save, then start the app and enable **Show in sidebar**.

See [configuration examples and troubleshooting](DOCS.md). Requires a Home Assistant installation with Supervisor. Supports Linux amd64 and aarch64 builds.
