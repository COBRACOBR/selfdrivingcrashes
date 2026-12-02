"""Build the self-driving / driver-assist crash tracker from NHTSA SGO data into site/.

Usage: python build.py [--base https://selfdrivingcrashes.com] [--noindex] [--adsense ca-pub-XXXX]
"""
import collections, csv, datetime, html, json, pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent
if ROOT.name == "gen":
    ROOT = ROOT.parent
DATA, OUT = ROOT / "data", ROOT / "site"
args = sys.argv[1:]
BASE = (args[args.index("--base") + 1] if "--base" in args else "https://selfdrivingcrashes.com").rstrip("/")
ADSENSE = args[args.index("--adsense") + 1] if "--adsense" in args else ""
PREFIX = "/" + BASE.split("//", 1)[-1].split("/", 1)[1].strip("/") if BASE.count("/") > 2 else ""
NOINDEX_ALL = "--noindex" in args
SITE = "Self-Driving Crashes"
TODAY = datetime.date.today()
MON = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}
_g = {}
exec(pathlib.Path(__file__).resolve().with_name("guides_sd.py").read_text(encoding="utf-8"), _g)
GUIDES = _g["GUIDES"]

e = lambda s: html.escape(str(s or ""), quote=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-") or "x"


def plural(n, w):
    return f"{n:,} {w}{'' if n == 1 else 's'}"


# ---------------------------------------------------------------- data
SEV_ORDER = ["Fatality", "Serious injury", "Moderate injury", "Minor injury", "No injury", "Unknown"]


def sev(x):
    x = (x or "").lower()
    if "fatal" in x:
        return "Fatality"
    if "serious" in x:
        return "Serious injury"
    if "moderate" in x:
        return "Moderate injury"
    if "minor" in x:
        return "Minor injury"
    if "no inj" in x or "property damage" in x:
        return "No injury"
    return "Unknown"


COMPANY_NAMES = {"waymo llc": "Waymo", "tesla, inc.": "Tesla", "zoox, inc.": "Zoox", "cruise llc": "Cruise", "avride inc.": "Avride",
                 "may mobility": "May Mobility", "motional": "Motional", "general motors, llc": "General Motors",
                 "ford motor company": "Ford", "transdev alternative services": "Transdev", "argo ai": "Argo AI",
                 "subaru of america, inc.": "Subaru", "bmw of north america, llc": "BMW", "kia america, inc.": "Kia",
                 "honda (american honda motor co.)": "Honda", "hyundai motor america": "Hyundai", "nuro": "Nuro",
                 "aurora operations, inc.": "Aurora", "toyota motor engineering & manufacturing": "Toyota"}


def company(raw):
    k = (raw or "").strip().lower()
    if k in COMPANY_NAMES:
        return COMPANY_NAMES[k]
    return re.sub(r",?\s*(inc\.?|llc|l\.l\.c\.|corp\.?|co\.)$", "", (raw or "Unknown").strip(), flags=re.I).strip() or "Unknown"


def load():
    rows = []
    for f, kind in [("SGO_ADS_2021_2025.csv", "ADS"), ("SGO_ADS.csv", "ADS"), ("SGO_ADAS_2021_2025.csv", "ADAS"), ("SGO_ADAS.csv", "ADAS")]:
        fp = DATA / f
        if not fp.exists():
            continue
        for r in csv.DictReader(open(fp, encoding="utf-8-sig", errors="replace")):
            r["_kind"] = kind
            rows.append(r)
    best = {}
    for r in rows:
        key = r.get("Same Incident ID") or r.get("Report ID")
        try:
            ver = int(r.get("Report Version") or 0)
        except ValueError:
            ver = 0
        old = best.get(key)
        if old is None or ver > old[0]:
            best[key] = (ver, r)
    out = []
    for _, r in best.values():
        d = r.get("Incident Date", "")
        m = re.match(r"([A-Z]{3})-(\d{4})", d.upper())
        if not m or m.group(1) not in MON:
            continue
        ym = (int(m.group(2)), MON[m.group(1)])
        narr = (r.get("Narrative") or "").strip()
        if "REDACTED" in narr.upper() or len(narr) < 120:
            narr = ""
        sp = (r.get("SV Precrash Speed (MPH)") or "").strip()
        out.append({
            "id": r.get("Report ID", ""), "kind": r["_kind"], "co": company(r.get("Reporting Entity")),
            "make": (r.get("Make") or "").strip().title().replace("Jlr", "JLR"), "model": (r.get("Model") or "").strip().lstrip("\\"),
            "my": (r.get("Model Year") or "").strip(), "ym": ym, "city": (r.get("City") or "").strip().title(), "state": (r.get("State") or "").strip().upper(),
            "with": (r.get("Crash With") or "").strip(), "sev": sev(r.get("Highest Injury Severity Alleged")),
            "speed": int(sp) if sp.isdigit() and int(sp) < 150 else None, "airbag": (r.get("Any Air Bags Deployed?") or "").strip(),
            "road": (r.get("Roadway Type") or "").strip(), "narr": narr[:2500],
            "op": (r.get("Operating Entity") or "").strip(), "driver": (r.get("Driver / Operator Type") or "").strip(),
        })
    out.sort(key=lambda x: x["ym"], reverse=True)
    return out


def ymtxt(ym):
    return datetime.date(ym[0], ym[1], 1).strftime("%B %Y")


def ymslug(ym):
    return f"{ym[0]}-{ym[1]:02d}"


# ---------------------------------------------------------------- layout
CSS = """:root{--ink:#121b28;--mut:#5a6779;--line:#e2e8f0;--bg:#f4f6fa;--acc:#e8590c;--acc2:#1452cc;--navy:#0b1320}
*{box-sizing:border-box}body{margin:0;font:16.5px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--ink);background:var(--bg)}
a{color:var(--acc2);text-decoration:none}a:hover{text-decoration:underline}
header{background:var(--navy);position:sticky;top:0;z-index:10}.bar{max-width:1080px;margin:auto;padding:10px 16px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.logo{display:flex;gap:9px;align-items:center;color:#fff;font-weight:800;font-size:19px}.logo span{color:#ff922b}.logo:hover{text-decoration:none}.logo svg{width:30px;height:30px}
nav{display:flex;gap:4px;flex-wrap:wrap}nav a{color:#c9d4e5;font-weight:600;font-size:15px;padding:6px 10px;border-radius:8px}nav a:hover{background:rgba(255,255,255,.08);color:#fff;text-decoration:none}
main{max-width:1080px;margin:auto;padding:18px 16px 44px}h1{font-size:30px;line-height:1.22;margin:10px 0 8px}h2{font-size:21px;margin:30px 0 12px}
.lead{color:var(--mut);font-size:17px;margin:0 0 18px}.crumb{font-size:13.5px;color:var(--mut)}.crumb a{color:var(--mut)}
.hero{background:linear-gradient(135deg,#0b1320,#22324a);color:#fff;border-radius:18px;padding:26px 24px;margin:6px 0 20px}.hero h1{color:#fff;margin-top:0}.hero .lead{color:#c9d4e5}
.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:12px 0}.card h3{margin:0 0 6px;font-size:18px}.meta{font-size:14px;color:var(--mut)}
.stats{display:flex;gap:10px;flex-wrap:wrap}.stat{background:#fff;border:1px solid var(--line);border-radius:14px;padding:10px 16px;min-width:140px;color:var(--ink)}.stat b{display:block;font-size:24px}
.hero .stat{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.15);color:#fff}.hero .stat .meta{color:#c9d4e5}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px}.grid a{background:#fff;border:1px solid var(--line);border-radius:12px;padding:11px 13px;font-weight:600;color:var(--ink)}.grid a:hover{border-color:var(--acc2);text-decoration:none}
.grid a small{display:block;font-weight:500;color:var(--mut)}
.bars div.row{display:grid;grid-template-columns:150px 1fr 60px;gap:10px;align-items:center;margin:6px 0;font-size:15px}.bars .t{height:10px;background:#eef2f7;border-radius:6px}.bars .t i{display:block;height:10px;border-radius:6px;background:var(--acc)}
.tag{display:inline-block;font-size:12.5px;font-weight:700;padding:2px 9px;border-radius:999px;background:#eef2f7;color:#34465c;margin:0 6px 6px 0}.tag.red{background:#fdecea;color:#c62828}
.note{background:#fff8e1;border:1px solid #ffe082;border-radius:14px;padding:12px 16px;margin:14px 0}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{padding:7px 8px;border-bottom:1px solid var(--line);text-align:left}
.ad{margin:20px 0;min-height:90px}.pager a{display:inline-block;margin:4px 6px 0 0;padding:4px 10px;border:1px solid var(--line);border-radius:8px;background:#fff}
footer{background:var(--navy);color:#9fb0c7;font-size:14px}footer .bar{display:block;padding:22px 16px}footer a{color:#dbe5f3}footer b{color:#fff}
@media(max-width:700px){h1{font-size:25px}.bars div.row{grid-template-columns:110px 1fr 50px}}"""
LOGO = '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="3" y="10" width="26" height="12" rx="5" fill="#e8590c"/><circle cx="10" cy="23" r="3.2" fill="#fff"/><circle cx="22" cy="23" r="3.2" fill="#fff"/><path d="M9 10l3-5h8l3 5" fill="none" stroke="#e8590c" stroke-width="2.4"/><circle cx="16" cy="15.5" r="2.2" fill="#fff"/></svg>'
SITEMAP = []
DISCLAIMER = ("Crash reports are submitted by companies to NHTSA under its Standing General Order. A report does not mean the automated system caused the crash or was at fault, "
              "and counts are not adjusted for miles driven, fleet size or reporting differences between companies.")


def faq_html(qas):
    return "<h2>Frequently asked questions</h2>" + "".join(f'<div class="card"><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q, a in qas)


def faq_ld(qas):
    return [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qas]}]


def page(path, title, desc, body, crumbs=None, ld=None, noindex=False):
    url = BASE + path
    ads = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(ADSENSE)}" crossorigin="anonymous"></script>' if ADSENSE else ""
    ch = ""
    if crumbs:
        ch = '<div class="crumb">' + " › ".join(f'<a href="{e(u)}">{e(t)}</a>' if u else e(t) for t, u in crumbs) + "</div>"
        ld = (ld or []) + [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t, **({"item": BASE + u} if u else {})} for i, (t, u) in enumerate(crumbs)]}]
    ldh = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc[:300])}"><link rel="canonical" href="{e(url)}">{'<meta name="robots" content="noindex">' if (noindex or NOINDEX_ALL) else ''}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc[:300])}"><meta property="og:url" content="{e(url)}"><meta property="og:type" content="website">
<style>{CSS}</style>{ads}{ldh}</head><body>
<header><div class="bar"><a class="logo" href="/">{LOGO}Self-Driving <span>Crashes</span></a><nav><a href="/robotaxi/">Robotaxis</a><a href="/driver-assist/">Autopilot &amp; driver assist</a><a href="/cities/">Cities</a><a href="/months/">Monthly reports</a><a href="/guides/">Guides</a></nav></div></header>
<main>{ch}{body}</main>
<footer><div class="bar"><p><b>{SITE}</b> tracks official crash reports involving self-driving cars, robotaxis and driver-assistance systems such as Autopilot, using public data from the U.S. National Highway Traffic Safety Administration (NHTSA). We are independent and not affiliated with NHTSA or any company.</p>
<p><a href="/guides/">Guides</a> · <a href="/guides/about-the-data/">About the data</a> · <a href="/about/">About</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · <a href="/contact/">Contact</a></p></div></footer></body></html>"""
    if PREFIX:
        doc = doc.replace('href="/', f'href="{PREFIX}/')
    f = OUT / path.lstrip("/") / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc, encoding="utf-8", newline="\n")
    if not noindex:
        SITEMAP.append(path)


# ---------------------------------------------------------------- widgets
def bars(counter, top=10, link=None):
    items = counter.most_common(top)
    if not items:
        return ""
    mx = items[0][1]
    rows = "".join(f'<div class="row"><span>{(f"<a href=\"{link(k)}\">{e(k)}</a>" if link and link(k) else e(k))}</span><span class="t"><i style="width:{max(2, int(100 * v / mx))}%"></i></span><b>{v:,}</b></div>' for k, v in items)
    return f'<div class="card bars">{rows}</div>'


def sev_tags(lst):
    c = collections.Counter(x["sev"] for x in lst)
    return "".join(f'<span class="tag {"red" if s in ("Fatality", "Serious injury") and c[s] else ""}">{s}: {c[s]:,}</span>' for s in SEV_ORDER if c[s])


def incident_card(x, link=True):
    where = ", ".join(p for p in [x["city"], x["state"]] if p) or "Location not given"
    veh = " ".join(p for p in [x["my"], x["make"], x["model"]] if p and p.lower() != "unknown")
    title = f'{x["co"]} {"self-driving" if x["kind"] == "ADS" else "driver-assist"} crash in {where}'
    t = f'<a href="/incident/{slug(x["id"])}/">{e(title)}</a>' if link and x["narr"] else e(title)
    extra = []
    if x["with"]:
        extra.append(f"Crash with: {e(x['with'])}")
    if x["speed"] is not None:
        extra.append(f"Speed before crash: {x['speed']} mph")
    nar = f'<p>{e(x["narr"][:420])}{"…" if len(x["narr"]) > 420 else ""}</p>' if x["narr"] else ""
    return (f'<div class="card"><h3>{t}</h3><div class="meta">{ymtxt(x["ym"])} · {e(veh)}</div>'
            f'<div><span class="tag {"red" if x["sev"] in ("Fatality", "Serious injury") else ""}">{x["sev"]}</span></div>'
            f'<div class="meta">{" · ".join(extra)}</div>{nar}</div>')


def summary_stats(lst):
    c = collections.Counter(x["sev"] for x in lst)
    inj = sum(c[s] for s in ("Fatality", "Serious injury", "Moderate injury", "Minor injury"))
    return (f'<div class="stats"><div class="stat"><span class="meta">Crash reports</span><b>{len(lst):,}</b></div>'
            f'<div class="stat"><span class="meta">Reports with injuries</span><b>{inj:,}</b></div>'
            f'<div class="stat"><span class="meta">Reports with a fatality</span><b>{c["Fatality"]:,}</b></div>'
            f'<div class="stat"><span class="meta">Latest report</span><b>{ymtxt(lst[0]["ym"]) if lst else "-"}</b></div></div>')


def by_month_bars(lst, months=12):
    c = collections.Counter(x["ym"] for x in lst)
    keys = sorted(c)[-months:]
    if not keys:
        return ""
    mx = max(c[k] for k in keys)
    rows = "".join(f'<div class="row"><span><a href="/months/{ymslug(k)}/">{ymtxt(k)}</a></span><span class="t"><i style="width:{max(2, int(100 * c[k] / mx))}%"></i></span><b>{c[k]}</b></div>' for k in reversed(keys))
    return f'<div class="card bars">{rows}</div>'


# ---------------------------------------------------------------- pages
def build(items):
    ads_ = [x for x in items if x["kind"] == "ADS"]
    adas = [x for x in items if x["kind"] == "ADAS"]
    by_co = collections.defaultdict(list)
    for x in items:
        by_co[(x["kind"], x["co"])].append(x)
    by_city = collections.defaultdict(list)
    for x in items:
        if x["city"] and x["state"]:
            by_city[(x["city"], x["state"])].append(x)
    by_month = collections.defaultdict(list)
    for x in items:
        by_month[x["ym"]].append(x)
    by_model = collections.defaultdict(list)
    for x in adas:
        if x["make"] and x["model"] and x["model"].lower() not in ("unknown", ""):
            by_model[(x["make"], x["model"])].append(x)

    co_url = lambda kind, co: f'/{"robotaxi" if kind == "ADS" else "driver-assist"}/{slug(co)}/'
    city_url = lambda c, s: f"/cities/{slug(c)}-{slug(s)}/"
    cities_ok = {k for k, v in by_city.items() if len(v) >= 5}
    cos_ok = {k for k, v in by_co.items() if len(v) >= 5}

    # incident pages (only with a real narrative)
    for x in items:
        if not x["narr"]:
            continue
        where = ", ".join(p for p in [x["city"], x["state"]] if p) or "an undisclosed location"
        veh = " ".join(p for p in [x["my"], x["make"], x["model"]] if p and p.lower() != "unknown") or "Vehicle not specified"
        kind_txt = "automated driving system (self-driving)" if x["kind"] == "ADS" else "driver-assistance system (such as Autopilot)"
        rows = [("Company", x["co"]), ("Month", ymtxt(x["ym"])), ("Location", where), ("Vehicle", veh), ("System type", kind_txt),
                ("Crash with", x["with"] or "Not given"), ("Highest injury reported", x["sev"]),
                ("Speed before crash", f'{x["speed"]} mph' if x["speed"] is not None else "Not given"), ("Air bags deployed", x["airbag"] or "Not given"),
                ("Road type", x["road"] or "Not given"), ("Operating company", x["op"] or "Not given"), ("NHTSA report ID", x["id"])]
        table = "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in rows)
        links = []
        if (x["kind"], x["co"]) in cos_ok:
            links.append(f'<a href="{co_url(x["kind"], x["co"])}">All {e(x["co"])} crash reports</a>')
        if (x["city"], x["state"]) in cities_ok:
            links.append(f'<a href="{city_url(x["city"], x["state"])}">All crashes in {e(x["city"])}</a>')
        links.append(f'<a href="/months/{ymslug(x["ym"])}/">All reports from {ymtxt(x["ym"])}</a>')
        body = (f'<h1>{e(x["co"])} crash in {e(where)} ({ymtxt(x["ym"])})</h1><p class="lead">Official crash report submitted to NHTSA by {e(x["co"])} involving its {e(kind_txt)}.</p>'
                f'<div class="card"><table>{table}</table></div><h2>What the company reported</h2><div class="card"><p>{e(x["narr"])}</p></div>'
                f'<div class="ad"></div><div class="note">{DISCLAIMER} Details in brackets were withheld by the company.</div><div class="grid">{"".join(links)}</div>')
        page(f'/incident/{slug(x["id"])}/', f'{x["co"]} Crash in {where} – {ymtxt(x["ym"])}'[:70],
             f'{x["co"]} {("self-driving" if x["kind"] == "ADS" else "driver-assist")} crash report, {ymtxt(x["ym"])}, {where}: {x["narr"][:160]}', body,
             crumbs=[("Home", "/"), ("Robotaxis" if x["kind"] == "ADS" else "Driver assist", "/robotaxi/" if x["kind"] == "ADS" else "/driver-assist/"), (f'Report {x["id"]}', None)])

    # company pages
    for (kind, co), lst in by_co.items():
        if (kind, co) not in cos_ok:
            continue
        cities = collections.Counter(f'{x["city"]}, {x["state"]}' for x in lst if x["city"])
        withc = collections.Counter(x["with"] for x in lst if x["with"])
        yrs = collections.Counter(x["ym"][0] for x in lst)
        sev_c = collections.Counter(x["sev"] for x in lst)
        sysname = "self-driving (automated driving system)" if kind == "ADS" else "driver-assistance (Level 2, such as Autopilot)"
        qas = [(f"How many {co} crashes have been reported?", f"{co} has submitted {len(lst):,} crash reports for its {sysname} vehicles to NHTSA since 2021 in the data we track, most recently for {ymtxt(lst[0]['ym'])}."),
               (f"How many {co} crashes involved injuries?", f"{sum(sev_c[s] for s in ('Fatality', 'Serious injury', 'Moderate injury', 'Minor injury')):,} reports list an injury and {sev_c['Fatality']:,} list a fatality. Many reports involve property damage only."),
               (f"Does a report mean the {co} vehicle caused the crash?", "No. Companies must report crashes when their system was engaged around the time of the crash, no matter who was at fault. Many reports describe the automated vehicle being hit by another car."),
               (f"Where do most {co} crashes happen?", f"The most reported locations are {', '.join(k for k, _ in cities.most_common(3)) or 'not disclosed'}, which are also where the company operates the most vehicles.")]
        city_link = lambda k: city_url(*k.rsplit(", ", 1)) if tuple(k.rsplit(", ", 1)) in cities_ok else None
        body = (f'<div class="hero"><h1>{e(co)} Crash Reports</h1><p class="lead">Every crash {e(co)} has reported to NHTSA for its {e(sysname)} vehicles. Updated from official data.</p>{summary_stats(lst)}</div>'
                f'<div>{sev_tags(lst)}</div><h2>Reports by month</h2>{by_month_bars(lst)}<div class="ad"></div>'
                f'<h2>Where the crashes happened</h2>{bars(cities, 10, city_link)}<h2>What the vehicle collided with</h2>{bars(withc, 8)}'
                f'<h2>Reports by year</h2><div class="card"><table><tr><th>Year</th><th>Reports</th></tr>{"".join(f"<tr><td>{y}</td><td>{n:,}</td></tr>" for y, n in sorted(yrs.items(), reverse=True))}</table></div>'
                f'<h2>Latest {e(co)} crash reports</h2>{"".join(incident_card(x) for x in lst[:25])}'
                f'<div class="note">{DISCLAIMER}</div>{faq_html(qas)}')
        page(co_url(kind, co), f"{co} Crash Reports ({len(lst):,}) – {'Robotaxi' if kind == 'ADS' else 'Driver Assist'} Crashes"[:70],
             f"All {len(lst):,} {co} crash reports filed with NHTSA: injuries, cities, what the car hit and the latest incidents.", body,
             crumbs=[("Home", "/"), ("Robotaxis" if kind == "ADS" else "Driver assist", "/robotaxi/" if kind == "ADS" else "/driver-assist/"), (co, None)], ld=faq_ld(qas))

    # section pages
    for kind, path, title, lst in [("ADS", "/robotaxi/", "Robotaxi and Self-Driving Car Crashes", ads_), ("ADAS", "/driver-assist/", "Autopilot and Driver-Assist Crashes", adas)]:
        cos = collections.Counter(x["co"] for x in lst)
        grid = "".join(f'<a href="{co_url(kind, c)}">{e(c)}<small>{plural(n, "report")}</small></a>' for c, n in cos.most_common() if (kind, c) in cos_ok)
        expl = ("Robotaxis and other vehicles that drive themselves with no human driver needed (Level 3-5), such as Waymo, Zoox and Tesla Robotaxi."
                if kind == "ADS" else "Cars with Level 2 driver assistance, such as Tesla Autopilot and Full Self-Driving (Supervised), GM Super Cruise and Ford BlueCruise, where the driver must stay in control.")
        models = ""
        if kind == "ADAS":
            mc = sorted(((k, len(v)) for k, v in by_model.items() if len(v) >= 10), key=lambda kv: -kv[1])
            models = "<h2>By car model</h2><div class=\"grid\">" + "".join(f'<a href="/driver-assist/model/{slug(mk + " " + md)}/">{e(mk)} {e(md)}<small>{plural(n, "report")}</small></a>' for (mk, md), n in mc) + "</div>"
        body = (f'<div class="hero"><h1>{title}</h1><p class="lead">{e(expl)}</p>{summary_stats(lst)}</div><h2>By company</h2><div class="grid">{grid}</div>{models}'
                f'<div class="ad"></div><h2>Reports by month</h2>{by_month_bars(lst)}<h2>Latest reports</h2>{"".join(incident_card(x) for x in lst[:20])}<div class="note">{DISCLAIMER}</div>')
        page(path, f"{title} – Official NHTSA Reports", f"{len(lst):,} official crash reports for {title.lower()}, by company, city and month.", body, crumbs=[("Home", "/"), (title, None)])

    # model pages (driver assist)
    for (mk, md), lst in by_model.items():
        if len(lst) < 10:
            continue
        sev_c = collections.Counter(x["sev"] for x in lst)
        withc = collections.Counter(x["with"] for x in lst if x["with"])
        yrs = collections.Counter(x["my"] for x in lst if x["my"].isdigit())
        nm = f"{mk} {md}"
        qas = [(f"How many {nm} driver-assist crashes are reported?", f"{len(lst):,} crash reports for the {nm} with a Level 2 driver-assistance system engaged have been filed with NHTSA in the data we track."),
               (f"Were any {nm} driver-assist crashes fatal?", f"{sev_c['Fatality']:,} reports list a fatality. Many reports do not state the injury level.")]
        body = (f'<div class="hero"><h1>{e(nm)} Autopilot / Driver-Assist Crash Reports</h1><p class="lead">Crash reports for the {e(nm)} where a driver-assistance system was in use, from NHTSA data.</p>{summary_stats(lst)}</div>'
                f'<div>{sev_tags(lst)}</div><h2>Reports by month</h2>{by_month_bars(lst)}<div class="ad"></div><h2>What the car collided with</h2>{bars(withc, 8)}'
                f'<h2>By model year</h2>{bars(yrs, 12)}<h2>Latest reports</h2>{"".join(incident_card(x) for x in lst[:20])}<div class="note">{DISCLAIMER}</div>{faq_html(qas)}')
        page(f"/driver-assist/model/{slug(nm)}/", f"{nm} Autopilot & Driver-Assist Crashes ({len(lst):,})"[:70],
             f"{len(lst):,} {nm} driver-assist crash reports from NHTSA: injuries, fatalities, what the car hit, by model year.", body,
             crumbs=[("Home", "/"), ("Driver assist", "/driver-assist/"), (nm, None)], ld=faq_ld(qas))

    # city pages
    for (c, s), lst in by_city.items():
        if (c, s) not in cities_ok:
            continue
        cos = collections.Counter(f'{x["co"]}|{x["kind"]}' for x in lst)
        cl = lambda k: co_url(k.split("|")[1], k.split("|")[0]) if (k.split("|")[1], k.split("|")[0]) in cos_ok else None
        cos_named = collections.Counter({k: v for k, v in cos.items()})
        bar_html = bars(cos_named, 10, cl).replace("|ADS", " (self-driving)").replace("|ADAS", " (driver assist)")
        qas = [(f"How many self-driving car crashes have happened in {c}?", f"{len(lst):,} crash reports involving self-driving or driver-assist vehicles in {c}, {s} have been filed with NHTSA in the data we track."),
               (f"Which companies report the most crashes in {c}?", ", ".join(k.split("|")[0] for k, _ in cos.most_common(3)) + " report the most crashes here, mostly because they run the most vehicles in the area.")]
        body = (f'<div class="hero"><h1>Self-Driving Car Crashes in {e(c)}, {e(s)}</h1><p class="lead">Robotaxi and driver-assist crash reports in {e(c)} from official NHTSA data.</p>{summary_stats(lst)}</div>'
                f'<div>{sev_tags(lst)}</div><h2>By company</h2>{bar_html}<div class="ad"></div><h2>Reports by month</h2>{by_month_bars(lst)}'
                f'<h2>Latest reports in {e(c)}</h2>{"".join(incident_card(x) for x in lst[:25])}<div class="note">{DISCLAIMER}</div>{faq_html(qas)}')
        page(city_url(c, s), f"Self-Driving & Robotaxi Crashes in {c}, {s} ({len(lst):,})"[:70],
             f"{len(lst):,} robotaxi and driver-assist crash reports in {c}, {s}: companies, injuries and the latest incidents.", body,
             crumbs=[("Home", "/"), ("Cities", "/cities/"), (f"{c}, {s}", None)], ld=faq_ld(qas))
    top_cities = sorted(cities_ok, key=lambda k: -len(by_city[k]))
    page("/cities/", "Self-Driving Car Crashes by City", "Robotaxi and driver-assist crash reports by U.S. city, from NHTSA data.",
         '<h1>Self-Driving Car Crashes by City</h1><p class="lead">Pick a city to see every reported robotaxi and driver-assist crash there.</p><div class="grid">' +
         "".join(f'<a href="{city_url(c, s)}">{e(c)}, {e(s)}<small>{plural(len(by_city[(c, s)]), "report")}</small></a>' for c, s in top_cities) + "</div>",
         crumbs=[("Home", "/"), ("Cities", None)])

    # monthly reports
    months = sorted(by_month, reverse=True)
    for i, ym in enumerate(months):
        lst = by_month[ym]
        cos = collections.Counter(x["co"] for x in lst)
        prev = by_month.get(months[i + 1]) if i + 1 < len(months) else None
        cmp_ = ""
        if prev:
            d = len(lst) - len(prev)
            cmp_ = f"<p>That is {abs(d)} {'more' if d > 0 else 'fewer'} reports than {ymtxt(months[i + 1])} ({len(prev)}).</p>" if d else f"<p>The same number of reports as {ymtxt(months[i + 1])}.</p>"
        recent_note = '<div class="note">Reports for recent months keep arriving for several weeks, so this month\'s total may still grow.</div>' if (TODAY.year * 12 + TODAY.month) - (ym[0] * 12 + ym[1]) <= 2 else ""
        body = (f'<h1>Self-Driving and Autopilot Crash Reports: {ymtxt(ym)}</h1><p class="lead">All crash reports involving self-driving cars, robotaxis and driver-assist systems for incidents in {ymtxt(ym)}.</p>'
                f'{summary_stats(lst)}{cmp_}{recent_note}<h2>By company</h2>{bars(cos, 12)}<div class="ad"></div>'
                f'<h2>Reports</h2>{"".join(incident_card(x) for x in lst[:60])}<div class="note">{DISCLAIMER}</div>')
        page(f"/months/{ymslug(ym)}/", f"Self-Driving & Autopilot Crashes in {ymtxt(ym)} ({len(lst)})", f"{len(lst)} crash reports for self-driving cars, robotaxis and Autopilot-style systems in {ymtxt(ym)}, by company.", body,
             crumbs=[("Home", "/"), ("Monthly reports", "/months/"), (ymtxt(ym), None)])
    page("/months/", "Monthly Self-Driving Crash Reports", "Self-driving and driver-assist crash reports month by month.",
         '<h1>Monthly Crash Reports</h1><p class="lead">Every month of self-driving and driver-assist crash reports since 2021.</p><div class="grid">' +
         "".join(f'<a href="/months/{ymslug(m)}/">{ymtxt(m)}<small>{plural(len(by_month[m]), "report")}</small></a>' for m in months) + "</div>",
         crumbs=[("Home", "/"), ("Monthly reports", None)])

    # guides
    for g in GUIDES:
        others = "".join(f'<a href="/guides/{o["slug"]}/">{e(o["title"])}</a>' for o in GUIDES if o["slug"] != g["slug"])
        page(f'/guides/{g["slug"]}/', g["title"][:70], g["desc"],
             f'<h1>{e(g["title"])}</h1><p class="lead">{e(g["desc"])}</p><article class="card" style="padding:20px 24px">{g["body"]}</article><div class="ad"></div>{faq_html(g["faq"])}<h2>More guides</h2><div class="grid">{others}</div>',
             crumbs=[("Home", "/"), ("Guides", "/guides/"), (g["title"][:40], None)], ld=faq_ld(g["faq"]))
    page("/guides/", "Guides: Self-Driving Cars, Robotaxis and Autopilot Safety", "Plain-English guides about self-driving car safety, robotaxis, Autopilot and the official crash data.",
         '<h1>Guides</h1><p class="lead">Plain-English explainers about self-driving cars, robotaxis and driver assistance.</p>' +
         "".join(f'<div class="card"><h3><a href="/guides/{g["slug"]}/">{e(g["title"])}</a></h3><p>{e(g["desc"])}</p></div>' for g in GUIDES), crumbs=[("Home", "/"), ("Guides", None)])

    # home
    last = months[0] if months else None
    co_all = collections.Counter(f'{x["co"]}|{x["kind"]}' for x in items if (TODAY.year * 12 + TODAY.month) - (x["ym"][0] * 12 + x["ym"][1]) <= 12)
    cl = lambda k: co_url(k.split("|")[1], k.split("|")[0]) if (k.split("|")[1], k.split("|")[0]) in cos_ok else None
    body = (f'<div class="hero"><h1>Self-Driving Car and Autopilot Crash Tracker</h1><p class="lead">Every crash involving robotaxis, self-driving cars and driver-assist systems like Autopilot that companies report to the U.S. government, organized by company, city and month.</p>{summary_stats(items)}</div>'
            f'<div class="grid"><a href="/robotaxi/">🚕 Robotaxi &amp; self-driving crashes<small>{plural(len(ads_), "report")}</small></a><a href="/driver-assist/">🚗 Autopilot &amp; driver-assist crashes<small>{plural(len(adas), "report")}</small></a>'
            f'<a href="/cities/">📍 Crashes by city</a>{f"<a href=/months/{ymslug(last)}/>🗓️ Latest month: {ymtxt(last)}</a>" if last else ""}</div>'
            f'<h2>Most reports in the last 12 months</h2>{bars(co_all, 10, cl).replace("|ADS", " (self-driving)").replace("|ADAS", " (driver assist)")}<div class="ad"></div>'
            f'<h2>Reports by month</h2>{by_month_bars(items)}<h2>Latest crash reports</h2>{"".join(incident_card(x) for x in items[:12])}'
            f'<h2>Guides</h2><div class="grid">{"".join(f"<a href=/guides/{g["slug"]}/>{e(g["title"])}</a>" for g in GUIDES)}</div><div class="note">{DISCLAIMER}</div>')
    page("/", "Self-Driving Car & Autopilot Crash Tracker – Robotaxi Crash Reports", "Track every reported crash involving Waymo, Tesla Autopilot and Robotaxi, Zoox and other self-driving cars, by company, city and month. Official NHTSA data.", body,
         ld=[{"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE + "/"}])
    return len(items)


def statics():
    pages = {
        "/about/": ("About", f"<h1>About {SITE}</h1><p>{SITE} makes the U.S. government's crash reports about self-driving cars, robotaxis and driver-assistance systems easy to read. Since 2021, NHTSA has required companies to report crashes involving these systems. The data is public, but it comes as large spreadsheets. We turn it into clear pages by company, city, car model and month, and we update it automatically when NHTSA publishes new reports.</p><p>We do not take sides. A crash report does not prove that an automated system caused a crash. Please read our <a href=\"/guides/about-the-data/\">notes about the data</a>.</p><p>We are independent and not affiliated with NHTSA, Waymo, Tesla, Zoox or any other company.</p>"),
        "/privacy/": ("Privacy Policy", f"<h1>Privacy Policy</h1><p>{SITE} does not require an account and does not ask for personal information.</p><h2>Advertising and cookies</h2><p>We use Google AdSense to show ads. Google and its partners use cookies to serve ads based on your prior visits to this and other websites. You can opt out of personalized advertising at <a href=\"https://www.google.com/settings/ads\" rel=\"nofollow noopener\">Google Ads Settings</a> or <a href=\"https://www.aboutads.info/choices/\" rel=\"nofollow noopener\">aboutads.info</a>. See <a href=\"https://policies.google.com/technologies/partner-sites\" rel=\"nofollow noopener\">how Google uses information from sites that use its services</a>.</p><h2>Logs</h2><p>Our hosting provider may keep standard server logs for security and performance.</p>"),
        "/terms/": ("Terms of Use", f"<h1>Terms of Use</h1><p>The information on {SITE} is for general information only. It is based on public NHTSA data, which is submitted by companies and may be incomplete, redacted or changed later. It is not legal or professional advice, and it does not establish fault for any crash. Always check the official source.</p>"),
        "/contact/": ("Contact", f"<h1>Contact</h1><p>Questions or corrections? Email <b>contact@{BASE.split('//')[-1].split('/')[0]}</b>.</p>"),
    }
    for p, (t, b) in pages.items():
        page(p, f"{t} | {SITE}", t, b, crumbs=[("Home", "/"), (t, None)])
    (OUT / "404.html").write_text(f'<!doctype html><meta charset="utf-8"><title>Not found</title><p style="font-family:sans-serif">Page not found. <a href="{PREFIX}/">Go to {SITE}</a>.</p>', encoding="utf-8")
    # IndexNow (Bing, Yandex...): key file + hub pages (and newest months), pinged by the workflow after deploy
    (OUT / "01b6609af1d4efe88d581c7bdc406071.txt").write_text("01b6609af1d4efe88d581c7bdc406071", encoding="utf-8")
    hubs = ["/", "/robotaxi/", "/driver-assist/", "/cities/", "/months/"] + sorted((x for x in SITEMAP if x.startswith("/months/") and x != "/months/"), reverse=True)[:2]
    (OUT / "indexnow-urls.txt").write_text("\n".join(BASE + x for x in dict.fromkeys(hubs)) + "\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if ADSENSE:
        (OUT / "ads.txt").write_text(f"google.com, {ADSENSE.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                     "".join(f"<url><loc>{e(BASE + p)}</loc></url>\n" for p in SITEMAP) + "</urlset>\n", encoding="utf-8")


if __name__ == "__main__":
    if OUT.exists():
        for p in OUT.iterdir():
            if p.name in {".git", "CNAME"}:
                continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    OUT.mkdir(exist_ok=True)
    n = build(load())
    statics()
    print("incidents", n, "pages", len(SITEMAP))
