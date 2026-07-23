# MOISSONNEUSE : passe l'extracteur sur PLUSIEURS logiciels d'affilee.
# On ne garde AUCUN code. On pose un TAG sur les bouts qui servent : ils restent chez eux.
import subprocess, os, json, sys, importlib.util
ICI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ex", os.path.join(ICI, "extracteur.py"))
ex = importlib.util.module_from_spec(spec); spec.loader.exec_module(ex)

DEPOTS = [
  ("invoice2data", "https://github.com/invoice-x/invoice2data.git"),
  ("ics-py",       "https://github.com/ics-py/ics-py.git"),
  ("dateparser",   "https://github.com/scrapinghub/dateparser.git"),
]
etagere, stats = [], []
for nom, url in DEPOTS:
    d = os.path.join(ICI, "_depots", nom)
    if not os.path.isdir(d):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        subprocess.run(["git","clone","--depth","1","-q",url,d], capture_output=True)
    ver = subprocess.run(["git","-C",d,"rev-parse","--short","HEAD"],
                         capture_output=True, text=True).stdout.strip()
    res = ex.lire(d)
    tas = {'ATELIER':0,'CHARPENTE':0,'PIECE':0}
    for t,n,r,s in res:
        tas[t]+=1
        if t=='PIECE':
            origine = {'projet':nom,'version':ver,
                       'fichier':s['fichier'].replace(d+'/',''),'ligne':s['ligne']}
            etagere.append(ex.fiche_as(n,s,origine))
    stats.append((nom, len(res), tas, ver))

print("=== MOISSON — on ne garde aucun code, on pose des tags ===\n")
tot=gard=0
for nom,n,tas,ver in stats:
    tot+=n; gard+=tas['PIECE']
    print(f"{nom:14} {n:5} fonctions -> {tas['PIECE']:4} pieces gardees "
          f"({100*tas['PIECE']/n:.0f} %)   [{ver}]")
print(f"\nTOTAL {tot} fonctions lues, {gard} pieces taguees ({100*gard/tot:.0f} %), "
      f"{tot-gard} jetees.")
print("\nExemples de TAGS (la piece reste chez elle) :")
for f in etagere[:5]:
    o=f['chez']
    print(f"   . {f['piece']:20} exige {str(f['exige'])[:38]:40} -> depose '{f['depose']}'")
    print(f"     chez {o['projet']}@{o['version']} : {o['fichier']}:{o['ligne']}")
json.dump(etagere, open(os.path.join(ICI,'etagere-tags.json'),'w'), indent=1)
print(f"\n{len(etagere)} tags ecrits dans etagere-tags.json  (0 ligne de code copiee)")
