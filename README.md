# Oppetidsvakt

Oppetidsvakt sjekker om en nettside er oppe. Går siden ned, får du varsel på mobilen (ntfy) og på e-post. Du får også varsel når den kommer opp igjen.

## Ett system i tre prosjekter

Tre prosjekter drifter sammen en nettside på en Oracle Cloud-server, fra tom server til varsel på mobilen:

| Prosjekt | Rolle |
| :--- | :--- |
| [ansible-oracle](https://github.com/Eriksomethingsomething/ansible-oracle) | **Setter opp serveren.** Ansible sikrer den og setter den opp. Terraform lager en testserver |
| [docker-web-cicd](https://github.com/Eriksomethingsomething/docker-web-cicd) | **Leverer nettsiden.** Hver push til `main` blir testet, bygget og deployet automatisk, med rollback |
| **oppetidsvakt** (dette) | **Passer på.** Sjekker nettsiden hvert 10. sekund og varsler på mobil og e-post |

Diagrammet over hele systemet ligger i [docker-web-cicd](https://github.com/Eriksomethingsomething/docker-web-cicd#arkitektur).

## Slik fungerer det

1. Programmet sjekker nettsiden hvert 10. sekund.
2. Svarer siden med status 200, er den **OPPE**.
3. Svarer den ikke, er den **NEDE**.
4. Når status endres, sendes varsel med ntfy og e-post.
5. Hvert 60. sekund sender tjenesten et livstegn til Healthchecks.io, hvis `HEALTHCHECKS_URL` er satt.

## Krav

- Linux med Python 3 (bare standardbiblioteket, ingen pakker å installere)
- ntfy-appen på mobilen
- En Gmail-konto med totrinnsbekreftelse og app-passord (valgfritt)

## Installasjon

```bash
git clone git@github.com:Eriksomethingsomething/oppetidsvakt.git
cd oppetidsvakt
nano .env
```

## Innstillinger (.env)

Lag en fil som heter `.env` i samme mappe som programmet. Eksempel:

```
NTFY_EMNE=ditt-hemmelige-emne
SJEKK_URL=http://localhost:8082
SMTP_BRUKER=varselkonto@gmail.com
SMTP_PASSORD=app-passord-uten-mellomrom
VARSEL_TIL=din-adresse@gmail.com
```

| Navn | Hva det er |
|---|---|
| `NTFY_EMNE` | Emnet du abonnerer på i ntfy-appen. Gjør det vanskelig å gjette |
| `SJEKK_URL` | Nettsiden som skal sjekkes |
| `SMTP_BRUKER` | Gmail-kontoen som sender varsler |
| `SMTP_PASSORD` | App-passord fra Google, ikke vanlig passord |
| `VARSEL_TIL` | E-postadressen som skal få varslene |

`.env` står i `.gitignore` og blir aldri lastet opp til GitHub.

## Kjør programmet

For å teste:

```bash
python3 oppetidsvakt.py
```

## Kjør hele tiden (systemd)

Programmet kjører som tjenesten `oppetidsvakt`, og starter av seg selv etter omstart.

```bash
sudo systemctl status oppetidsvakt     # se status
sudo systemctl restart oppetidsvakt    # start på nytt etter endring i .env
journalctl -u oppetidsvakt -f          # se loggen
```

## På serveren

På serveren installeres den av Ansible (rollen `oppetidsvakt` i `ansible-oracle`), med `.env` fra Vault. Der sjekker den nettsiden TRAILBOUND fra `docker-web-cicd` på `http://localhost:8082`.

## Test at varsler virker

```bash
docker stop nginx-website   # vent 15 sekunder: du skal få NEDE-varsel
docker start nginx-website  # vent 15 sekunder: du skal få OPPE-varsel
```

## Endringslogg

GitHub Actions lager `docs/ENDRINGSLOGG.md` automatisk ved hver push. Start commit-meldinger med:

- `Ny:` noe nytt
- `Fiks:` en feilretting
- `Docs:` dokumentasjon

Kjør alltid `git pull` før du begynner å jobbe, fordi boten lager egne commits.
