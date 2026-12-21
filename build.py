#!/usr/bin/env python3
"""Rebuild the order pages from the Google Drive data feed.

Runs on GitHub's servers (see .github/workflows/refresh.yml), triggered by
Matthew's Apps Script when a new data file lands in "Order Page Data".
For each program (dc, fpb, pom, vc, bep, ds, go, fl, ol, mum, fb, cf, pc, fa, wf, pj, hrs) it fetches the latest data JSON
from the Apps Script endpoint and injects it into the matching template. If the
fetch fails or there is no data yet, the existing page is left untouched.
"""
import json, urllib.request

BASE = "https://script.google.com/macros/s/AKfycbwFt2hW6uRMtnIo3JDeoOkjscGIGNosE2g6i-TE1Tj2QyFZoNNtDXV3lc7r4aRRKNtT/exec"
PAGES = [
    ("dc", "dc_template.html", "dc.html"),
    ("fpb", "fpb_template.html", "fpb.html"),
    ("pom", "pom_template.html", "pom.html"),
    ("vc", "vc_template.html", "vc.html"),    # DSD Vendor Change Report (approvals)
    ("bep", "bep_template.html", "bep.html"),
    ("ds", "ds_template.html", "ds.html"),    # 3 Day Sale
    ("go", "go_template.html", "go.html"),    # Grand Opening, Food King Odessa 37
    ("fl", "fl_template.html", "fl.html"),    # Floral holidays (Valentine's, Easter, Mothers Day, Poinsettias)
    ("ol", "ol_template.html", "ol.html"),    # Our Lady of Guadalupe prebook (one-off, added 9/14/26)
    ("mum", "mum_template.html", "mum.html"),  # 10in Fall Mums, AFI seasonal buy (one-off, added 9/16/26)
    ("fb", "fb_template.html", "fb.html"),    # Fresh Bites new items, AFI first order wk of 10/03/26 (one-off, added 9/24/26)
    ("cf", "cf_template.html", "cf.html"),    # Cut Fruit & Mealtime weekly pricing approvals (added 10/6/26)
    ("pc", "pc_template.html", "pc.html"),    # Price Comp - supervisors submit competitor shelf prices (added 10/14/26)
    ("fa", "fa_template.html", "fa.html"),    # Free Avocado - special-cost coupon allocation for a few stores (added 11/2/26)
    ("wf", "wf_template.html", "wf.html"),    # Food Show (Winterfest 2027) produce - vendor tabs, ship-week rows, POST submit (added 11/4/26)
    ("pj", "pj_template.html", "pj.html"),    # POM Wonderful 100% Juice, ad 12/28/26, $1.25 scan back (one-off, added 12/8/26)
    ("hrs", "hrs_template.html", "hrs.html"), # Produce Hours Calculator - DVH and fixed hours per store, refreshed weekly (added 12/21/26)
]

for param, tpl_name, out in PAGES:
    try:
        tpl = open(tpl_name, encoding="utf-8").read()
    except FileNotFoundError:
        print(param, "- no template, skipped")
        continue
    try:
        with urllib.request.urlopen(BASE + "?p=" + param, timeout=90) as r:
            cfg = json.loads(r.read().decode("utf-8"))
        if cfg.get("error"):
            print(param, "- no data yet, skipped")
            continue
    except Exception as e:
        print(param, "- fetch failed, page left as-is:", e)
        continue
    page = (tpl.replace("__CFG__", json.dumps(cfg))
               .replace("__WEEK__", str(cfg.get("week", cfg.get("meta", {}).get("week", ""))))
               .replace("__DUE__", str(cfg.get("due", "")))
               .replace("__DEMO__", ""))
    open(out, "w", encoding="utf-8").write(page)
    print(param, "- built", out,
          "(week %s, ordered as of %s)" % (cfg.get("week", cfg.get("meta", {}).get("week")), cfg.get("orderedAsOf", "-")))
