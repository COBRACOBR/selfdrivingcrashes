"""Download NHTSA Standing General Order (SGO) crash reports: public U.S. government data."""
import pathlib, sys, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
if ROOT.name == "gen":
    ROOT = ROOT.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
BASE = "https://static.nhtsa.gov/odi/ffdd/sgo-2021-01/"
FILES = {
    "SGO_ADS.csv": BASE + "SGO-2021-01_Incident_Reports_ADS.csv",
    "SGO_ADAS.csv": BASE + "SGO-2021-01_Incident_Reports_ADAS.csv",
    "SGO_ADS_2021_2025.csv": BASE + "Archive-2021-2025/SGO-2021-01_Incident_Reports_ADS.csv",
    "SGO_ADAS_2021_2025.csv": BASE + "Archive-2021-2025/SGO-2021-01_Incident_Reports_ADAS.csv",
}

for name, url in FILES.items():
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "sdcrashes-site-builder/1.0"})
            with urllib.request.urlopen(req, timeout=180) as r:
                (DATA / name).write_bytes(r.read())
            print(name, (DATA / name).stat().st_size)
            break
        except Exception as e:
            if i == 3:
                raise
            print("retry", name, e, file=sys.stderr)
            time.sleep(10 * (i + 1))
