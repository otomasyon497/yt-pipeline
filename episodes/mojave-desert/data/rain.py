"""1991-2020 NOAA climate normals, annual precipitation (NCEI access data service, no key; public domain)."""
import requests
ST = {"USW00093134": "Los Angeles Downtown", "USW00023161": "Barstow-Daggett", "USC00042319": "Death Valley",
      "USW00023169": "Las Vegas", "USW00023179": "Needles", "USW00023182": "Lancaster", "USW00023152": "Burbank",
      "USC00049099": "Twentynine Palms", "USW00093114": "China Lake", "USW00023131": "Edwards AFB"}
u = "https://www.ncei.noaa.gov/access/services/data/v1"
for sid, name in ST.items():
    r = requests.get(u, params={"dataset": "normals-annualseasonal-1991-2020", "stations": sid,
                                "dataTypes": "ANN-PRCP-NORMAL,ANN-TMAX-NORMAL", "format": "json"}, timeout=90,
                     headers={"User-Agent": "yt-pipeline research script"})
    try: d = r.json()
    except Exception: d = []
    print(f"{sid} {name:22s}", d[0] if d else f"no data ({r.status_code})")
