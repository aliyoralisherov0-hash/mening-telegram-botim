"""
AudD.io orqali audio fayldan qo'shiq nomi va ijrochisini aniqlaydi,
so'ng lyrics.ovh orqali (bepul, ochiq lyrics bazasi) original tildagi
to'liq matnni oladi.

ESLATMA: lyrics.ovh - ochiq, bepul lyrics agregatori. AI bu yerda lyrics
matnini O'ZI YOZMAYDI (bu noaniq/xato bo'lishi va mualliflik huquqini
buzishi mumkin edi) - faqat tayyor bazadan oladi.
"""
import requests
from config import AUDD_API_KEY

AUDD_URL = "https://api.audd.io/"
LYRICS_OVH_URL = "https://api.lyrics.ovh/v1/{artist}/{title}"


def recognize_song(file_path: str):
    """Audio fayldan qo'shiq nomi va ijrochisini aniqlaydi.
    Qaytaradi: (artist, title) yoki (None, None) agar topilmasa."""
    with open(file_path, "rb") as f:
        files = {"file": f}
        data = {
            "api_token": AUDD_API_KEY,
            "return": "apple_music,spotify",
        }
        resp = requests.post(AUDD_URL, data=data, files=files, timeout=60)

    resp.raise_for_status()
    result = resp.json()

    if result.get("status") == "success" and result.get("result"):
        song = result["result"]
        return song.get("artist"), song.get("title")
    return None, None


def get_lyrics(artist: str, title: str):
    """lyrics.ovh orqali to'liq, original tildagi lyrics oladi."""
    try:
        url = LYRICS_OVH_URL.format(artist=requests.utils.quote(artist), title=requests.utils.quote(title))
        resp = requests.get(url, timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            lyrics = data.get("lyrics", "").strip()
            return lyrics if lyrics else None
        return None
    except requests.RequestException:
        return None
