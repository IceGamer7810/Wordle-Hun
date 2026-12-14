import requests
import re
from bs4 import BeautifulSoup


def validate(word):
    url = "https://helyesiras.mta.hu/helyesiras/default/suggest"

    response = requests.get(
        url,
        params={"q": word},
        headers={
            "User-Agent": "Mozilla/5.0"
        },
        timeout=15
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    page_text = soup.get_text(" ", strip=True)

    # A vizsgált szóhoz tartozó eredmény keresése
    pattern = (
        rf"[„\"]{re.escape(word)}[”\"]\s*:\s*(helyes|ismeretlen)"
    )

    match = re.search(pattern, page_text, re.IGNORECASE)

    if match is None:
        raise RuntimeError(
            f"Nem sikerült feldolgozni a szerver válaszát!\n"
            f"HTTP: {response.status_code}\n"
            f"Válasz: {page_text}"
        )

    return match.group(1).lower() == "helyes"
