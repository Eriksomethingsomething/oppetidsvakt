# Oppetidsvakt

[![Gitleaks](https://github.com/Eriksomethingsomething/oppetidsvakt/actions/workflows/gitleaks.yml/badge.svg)](https://github.com/Eriksomethingsomething/oppetidsvakt/actions/workflows/gitleaks.yml)

Oppetidsvakt ("uptime guard") is a lightweight uptime monitor written in plain Python. It checks a website every 10 seconds and sends an alert by push notification (ntfy) and email when the site goes down and when it comes back up. It also sends a heartbeat to Healthchecks.io, so you are warned if the monitor itself stops running.

```mermaid
flowchart LR
    ov["oppetidsvakt.py (systemd service)"] -->|"HTTP check every 10 s"| site["Website (SJEKK_URL)"]
    ov -->|"on status change"| ntfy["ntfy push notification"]
    ov -->|"on status change, optional"| mail["Email via Gmail SMTP"]
    ov -->|"heartbeat every 60 s, optional"| hc["Healthchecks.io"]
    hc -.->|"alerts if heartbeats stop"| you["You"]
    ntfy --> you
    mail --> you
```

## Getting Started

### Prerequisites

- Linux with Python 3 (standard library only, no packages to install)
- The [ntfy](https://ntfy.sh/) app on your phone, subscribed to a hard-to-guess topic
- Optional: a Gmail account with 2-step verification and an app password, for email alerts
- Optional: a [Healthchecks.io](https://healthchecks.io/) check, for heartbeats

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/Eriksomethingsomething/oppetidsvakt.git
   cd oppetidsvakt
   ```

2. Create a `.env` file in the same folder as `oppetidsvakt.py`:

   ```bash
   nano .env
   ```

   Example:

   ```ini
   NTFY_EMNE=your-secret-topic
   SJEKK_URL=http://localhost:8082
   SMTP_BRUKER=alert-account@gmail.com
   SMTP_PASSORD=app-password-without-spaces
   VARSEL_TIL=your-address@example.com
   HEALTHCHECKS_URL=https://hc-ping.com/your-check-id
   ```

| Variable | Required | Description |
| :--- | :--- | :--- |
| `NTFY_EMNE` | Yes | The ntfy topic to publish alerts to. Make it hard to guess |
| `SJEKK_URL` | No | The URL to check. Defaults to `http://localhost:8082` |
| `SMTP_BRUKER` | No | Gmail account that sends email alerts |
| `SMTP_PASSORD` | No | Google app password, not the regular account password |
| `VARSEL_TIL` | No | Address that receives email alerts |
| `HEALTHCHECKS_URL` | No | Healthchecks.io ping URL for the heartbeat |

Email alerts are sent only when `SMTP_BRUKER`, `SMTP_PASSORD` and `VARSEL_TIL` are all set. `.env` is listed in `.gitignore` and is never committed.

## Usage

### Run in the foreground

```bash
python3 oppetidsvakt.py
```

Each check prints one line with the time, status (`OPPE` = up, `NEDE` = down), URL, HTTP status and response time.

### Run as a service

On the production server, Oppetidsvakt runs as the systemd service `oppetidsvakt`. It starts on boot and restarts automatically if it crashes. The service is installed by the `oppetidsvakt` role in [ansible-oracle](https://github.com/Eriksomethingsomething/ansible-oracle), which also generates `.env` from Ansible Vault.

```bash
sudo systemctl status oppetidsvakt    # show status
sudo systemctl restart oppetidsvakt   # restart after changing .env
journalctl -u oppetidsvakt -f         # follow the log
```

### Test the alerts

On the server, stop and start the website container that is being monitored:

```bash
docker stop nginx-website    # wait about 15 seconds for a NEDE (down) alert
docker start nginx-website   # wait about 15 seconds for an OPPE (up) alert
```

## Technology and Features

### Features

- Checks the target URL every 10 seconds with a 5-second timeout. Only HTTP status `200` counts as up.
- Alerts only when the status changes, never on every check.
- Push notifications through ntfy, with high priority for down alerts.
- Optional email alerts through Gmail SMTP over SSL.
- Optional heartbeat to Healthchecks.io every 60 seconds.
- Configuration from `.env` or environment variables. Environment variables take precedence.
- Automatic changelog: on every push to `main`, GitHub Actions regenerates `docs/ENDRINGSLOGG.md` from the commit messages.
- Gitleaks scans the full Git history on every push and pull request to `main`, and can run locally as a pre-commit hook.

### Technologies

| Area | Tools |
| :--- | :--- |
| Language | Python 3 (standard library: `urllib`, `smtplib`) |
| Alerts | ntfy, Gmail SMTP |
| Heartbeat | Healthchecks.io |
| Service | systemd |
| CI | GitHub Actions, Gitleaks, pre-commit |

### Project structure

```text
.
├── oppetidsvakt.py            # The monitor
├── scripts/endringslogg.py    # Changelog generator
├── docs/ENDRINGSLOGG.md       # Generated changelog (do not edit)
└── .github/workflows/         # gitleaks.yml, endringslogg.yml
```

### Related projects

| Project | Role |
| :--- | :--- |
| [ansible-oracle](https://github.com/Eriksomethingsomething/ansible-oracle) | Provisions and hardens the server with Ansible, and creates a test server with Terraform |
| [docker-web-cicd](https://github.com/Eriksomethingsomething/docker-web-cicd) | Builds, tests and deploys the website |
| **oppetidsvakt** (this project) | Monitors the website and sends alerts by push notification and email |

### Known limitations

- Oppetidsvakt runs on the same server it monitors. If the whole server goes down, it cannot send alerts itself, and only the missing Healthchecks.io heartbeat reveals the outage.
- Email alerts support Gmail only (`smtp.gmail.com`, port 465).
- Only one URL can be monitored per instance.

## Contributing and License

### Contributing

Bug reports and suggestions are welcome through [GitHub Issues](https://github.com/Eriksomethingsomething/oppetidsvakt/issues).

To contribute a change:

1. Fork the repository and create a branch from `main`.
2. Install the pre-commit hook with `pre-commit install`.
3. Prefix commit messages so they are sorted correctly in the changelog:
   - `Ny:` new feature
   - `Fiks:` bug fix
   - `Docs:` documentation
4. Open a pull request against `main`.

Run `git pull` before you start working, because the changelog bot pushes its own commits to `main`. Never commit `.env`.

### License

This project does not currently include a license file. Without a license, all rights are reserved by the author.
