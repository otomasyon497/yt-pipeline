"""1991-2020 NOAA climate normals around the Salton Sea (NCEI access data service, no key; public domain)."""
import requests
ST = {"USW00003104": "Thermal airport", "USW00003144": "Imperial airport", "USC00042713": "El Centro",
      "USC00044259": "Indio", "USC00046635": "Palm Springs", "USC00046172": "Niland", "USC00041048": "Brawley",
      "USW00093134": "Los Angeles Downtown", "USW00023188": "San Diego"}
u = "https://www.ncei.noaa.gov/access/services/data/v1"
for sid, name in ST.items():
    r = requests.get(u, params={"dataset": "normals-annualseasonal-1991-2020", "stations": sid,
                                "dataTypes": "ANN-PRCP-NORMAL,ANN-TMAX-NORMAL,JUL-TMAX-NORMAL", "format": "json"}, timeout=90,
                     headers={"User-Agent": "yt-pipeline research script"})
    try: d = r.json()
    except Exception: d = []
    print(f"{sid} {name:22s}", d[0] if d else f"no data ({r.status_code})")
