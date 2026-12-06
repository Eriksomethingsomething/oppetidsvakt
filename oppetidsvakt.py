import time
import urllib.request
from datetime import datetime

URL = "http://localhost:8082"
INTERVALL = 10  # sekunder mellom hver sjekk


def sjekk(url):
    start = time.time()
    try:
        with urllib.request.urlopen(url, timeout=5) as svar:
            ms = round((time.time() - start) * 1000)
            return svar.status == 200, f"status {svar.status}, {ms} ms"
    except Exception as feil:
        return False, str(feil)


forrige = None
while True:
    oppe, info = sjekk(URL)
    tid = datetime.now().strftime("%H:%M:%S")
    tekst = "OPPE" if oppe else "NEDE"
    print(f"{tid}  {tekst}  {URL}  ({info})")

    if forrige is not None and oppe != forrige:
        print(f"*** ENDRING: siden er nå {tekst} ***")

    forrige = oppe
    time.sleep(INTERVALL)
