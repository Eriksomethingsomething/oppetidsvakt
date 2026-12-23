import os
import smtplib
import time
import urllib.request
from datetime import datetime
from email.message import EmailMessage


def les_env():
    sti = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(sti):
        with open(sti) as fil:
            for linje in fil:
                linje = linje.strip()
                if linje and not linje.startswith("#") and "=" in linje:
                    navn, verdi = linje.split("=", 1)
                    os.environ.setdefault(navn.strip(), verdi.strip())


les_env()
URL = os.environ.get("SJEKK_URL", "http://localhost:8082")
EMNE = os.environ["NTFY_EMNE"]
SMTP_BRUKER = os.environ.get("SMTP_BRUKER")
SMTP_PASSORD = os.environ.get("SMTP_PASSORD")
VARSEL_TIL = os.environ.get("VARSEL_TIL")
INTERVALL = 10  # sekunder mellom hver sjekk
PING_URL = os.environ.get("HEALTHCHECKS_URL")
PING_INTERVALL = 60  # sekunder mellom hvert «jeg lever»-signal


def sjekk(url):
    start = time.time()
    try:
        with urllib.request.urlopen(url, timeout=5) as svar:
            ms = round((time.time() - start) * 1000)
            return svar.status == 200, f"status {svar.status}, {ms} ms"
    except Exception as feil:
        return False, str(feil)


def send_ntfy(tittel, tekst, prioritet):
    foresporsel = urllib.request.Request(
        f"https://ntfy.sh/{EMNE}",
        data=tekst.encode("utf-8"),
        headers={"Title": tittel, "Priority": prioritet},
    )
    try:
        urllib.request.urlopen(foresporsel, timeout=10)
    except Exception as feil:
        print(f"Klarte ikke å sende ntfy-varsel: {feil}")


def send_epost(tittel, tekst):
    if not (SMTP_BRUKER and SMTP_PASSORD and VARSEL_TIL):
        return
    melding = EmailMessage()
    melding["Subject"] = tittel
    melding["From"] = SMTP_BRUKER
    melding["To"] = VARSEL_TIL
    melding.set_content(tekst)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as server:
            server.login(SMTP_BRUKER, SMTP_PASSORD)
            server.send_message(melding)
    except Exception as feil:
        print(f"Klarte ikke å sende e-post: {feil}")


def varsle(tittel, tekst, prioritet):
    send_ntfy(tittel, tekst, prioritet)
    send_epost(tittel, tekst)


def send_livstegn():
    if not PING_URL:
        return
    try:
        urllib.request.urlopen(PING_URL, timeout=10)
    except Exception as feil:
        print(f"Klarte ikke å sende livstegn: {type(feil).__name__}")


forrige = None
siste_livstegn = 0
while True:
    oppe, info = sjekk(URL)
    tid = datetime.now().strftime("%H:%M:%S")
    tekst = "OPPE" if oppe else "NEDE"
    print(f"{tid}  {tekst}  {URL}  ({info})")

    if forrige is not None and oppe != forrige:
        print(f"*** ENDRING: siden er nå {tekst} ***")
        if oppe:
            varsle("Oppetidsvakt: OPPE igjen", f"{URL} svarer igjen ({info})", "default")
        else:
            varsle("Oppetidsvakt: NEDE", f"{URL} svarer ikke ({info})", "high")

    forrige = oppe

    if time.time() - siste_livstegn >= PING_INTERVALL:
        send_livstegn()
        siste_livstegn = time.time()

    time.sleep(INTERVALL)