#!/usr/bin/env python3
"""Freeze the DC panel from the candidate lists. Blocked shops stay in; exclusions carry a reason."""
import csv, sys
from urllib.parse import urlparse
S = sys.argv[1]
DROP = {"Peelhaus":"clinic, not a shop","Red Onion Records":"moved to Hyattsville, Maryland","Fantom Comics":"site gone","PLNTR":"no working site found",
"Chocolate Moose":"old domain now leads to a gambling site","Meeps":"old domain now leads to a gambling site","Lettie Gooch":"store unavailable (404)",
"Undone Chocolate":"domain now an unrelated blog","National Geographic shop":"redirects to a Disney store","A Ma Maniere":"Atlanta company with a DC store",
"Skincando":"Bethesda, Maryland","Tabletop":"now in Takoma Park, Maryland","Appointed":"moved production and fulfilment to New York state; DC base not confirmed",
"Metro Mutts":"now pet services only","Apothekary":"DC base not confirmed","Boskk":"site gone","Barz Soap Co":"site gone","Snap Collar":"site gone","Sullivan's Toys":"no working site found",
"Aviary":"blank site, DC base not confirmed","7DrumCity":"music lessons, not a shop","Union Kitchen":"commercial kitchen, not a shop","Pecandy":"DC base not confirmed",
"Plants and Whatknot":"DC base not confirmed","Little Chompions":"DC base not confirmed","Chiboo Bakery":"DC base not confirmed"}
MOVE = {"Black Squirrel":"https://www.blacksquirrelcompany.com","Tuckernuck":"https://tnuck.com","Hill's Kitchen":"https://www.hillskitchen.com","I'm So DC":"https://imsodconline.com"}
SEG = {"8 Myles":"food"}
rows, out = [], []
for f in ("cands.txt","cands2.txt"):
    for l in open(f"{S}/{f}"):
        l=l.strip()
        if not l or l[0]=="#": continue
        src,seg,url,name=l.split("|")
        if name in DROP: out.append([name,url,src,DROP[name]]); continue
        u=urlparse(MOVE.get(name,url)); host=u.hostname
        rows.append([host.removeprefix("www."),"dc_based" if src=="dcbased" else "dc_independent",SEG.get(name,seg),f"https://{host}",name,src])
assert len({r[0] for r in rows})==len(rows)
w=csv.writer(open("data/panel.csv","w",newline="")); w.writerow("site,panel,segment,origin,name,source".split(",")); w.writerows(rows)
w=csv.writer(open("data/excluded.csv","w",newline="")); w.writerow("name,url,source,reason".split(",")); w.writerows(out)
for i in range(4):
    w=csv.writer(open(f"data/origins-{i}.csv","w",newline="")); w.writerow(["origin","panel"]); w.writerows([r[3],r[1]] for r in rows[i::4])
from collections import Counter; print(len(rows),Counter(r[1] for r in rows),len(out),Counter(r[5] for r in rows))
