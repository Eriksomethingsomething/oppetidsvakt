import os
import subprocess

KATEGORIER = {"ny": "Nytt", "fiks": "Feilrettinger", "docs": "Dokumentasjon"}
REKKEFOLGE = ["Nytt", "Feilrettinger", "Dokumentasjon", "Annet"]
HOPP_OVER = "Oppdater endringslogg"

# Hent alle commits: dato | kort id | melding
utdata = subprocess.run(
    ["git", "log", "--pretty=format:%ad|%h|%s", "--date=short"],
    capture_output=True, text=True, check=True,
).stdout

dager = {}
for linje in utdata.splitlines():
    dato, kort_id, melding = linje.split("|", 2)
    if HOPP_OVER in melding:
        continue

    kategori = "Annet"
    if ":" in melding:
        merkelapp, resten = melding.split(":", 1)
        if merkelapp.strip().lower() in KATEGORIER:
            kategori = KATEGORIER[merkelapp.strip().lower()]
            melding = resten.strip()

    dager.setdefault(dato, {}).setdefault(kategori, []).append(
        f"{melding} (`{kort_id}`)"
    )

linjer = [
    "# Endringslogg",
    "",
    "Denne filen lages automatisk ut fra commit-meldingene. Ikke endre den for hånd.",
    "",
]
for dato, kategorier in dager.items():
    linjer += [f"## {dato}", ""]
    for kategori in REKKEFOLGE:
        if kategori in kategorier:
            linjer.append(f"### {kategori}")
            linjer += [f"- {m}" for m in kategorier[kategori]]
            linjer.append("")

os.makedirs("docs", exist_ok=True)
with open("docs/ENDRINGSLOGG.md", "w") as fil:
    fil.write("\n".join(linjer))

print("Endringslogg oppdatert: docs/ENDRINGSLOGG.md")
