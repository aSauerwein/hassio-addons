# Sheet Happens

Open **Configuration** and choose one of the following setups. Save and restart after changing options.

## Connect an existing server

Use this mode if Sheet Happens already runs on Docker or Kubernetes. Enter the full URL reachable from Home Assistant. The following address is an example.

```yaml
mode: server
server_url: https://printer.example.org
```

This uses the existing printer, queue and history. No extra HP plug-in installation is needed. The connection must go directly to Sheet Happens without a login redirect. HTTPS certificates are verified. The server URL and internal DNS must work from the app container.

## Run directly with an HP LaserJet Pro MFP M127fn

Use the printer's fixed IPv4 address. The example uses a documentation address.

```yaml
mode: hp_m127fn
printer_ip: 192.0.2.1
scan_history: true
accept_hp_license: false
```

Before enabling this mode, review HP's HPLIP 3.22.10 plug-in license. The [OpenPrinting archive](https://www.openprinting.org/download/printdriver/auxfiles/HP/plugins/hplip-3.22.10-plugin.run) contains license.txt. You can read it without running the installer on Linux with the commands below.

```sh
curl -fLO https://www.openprinting.org/download/printdriver/auxfiles/HP/plugins/hplip-3.22.10-plugin.run
echo 'bb9648ea0626a9b3cfa29e260348d5d617f328c55b66eda346384c04f4740b1f  hplip-3.22.10-plugin.run' | sha256sum -c - &&
  tail -c 11479272 hplip-3.22.10-plugin.run | tar -xzO ./license.txt
```

Only set **Accept HP's HPLIP plug-in license** to true if you agree. The app downloads and verifies the archive on startup, extracts the matching HP libraries privately and leaves them out of the image. Allow outbound HTTPS to OpenPrinting and access to the printer on TCP 80, 8289, 9100 and UDP 161.

## Run directly with another printer

```yaml
mode: generic
printer_ip: 192.0.2.1
scan_history: false
```

Requires eSCL PDF scans on TCP 80 and IPP PCLm printing on TCP 631. Check [device compatibility](https://github.com/aSauerwein/sheet-happens#generic-printer-compatibility) before trying a job.

## Use and privacy

Open the app and click **Scan flatbed** or **Scan document feeder**. A PDF downloads automatically. Dropping or selecting a PDF prints it immediately. Print uploads are excluded from history.

If enabled, shared scan history is visible to everyone with app access for 24 hours. Standalone history is stored under /data/history and excluded from app backups. Expired links stop working even before the next cleanup. Server mode follows the remote server's policy. Downloaded copies remain on the receiving device.

Home Assistant handles access through ingress. The app publishes no host port. An existing server retains its own network access rules.

## Troubleshooting

If the app is missing, reload the app store and check the repository URL. If startup fails, check the app log for missing options, driver download errors or DNS problems. For a stalled printer check its physical queue before retrying.
