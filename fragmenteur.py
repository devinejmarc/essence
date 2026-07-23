# FRAGMENTEUR — on descend SOUS la fonction. L'atome n'est pas la fonction :
# c'est le plus petit fragment qui resert seul (motif, table, formule).
# On ne copie rien : on releve la coordonnee pour aller le chercher chez lui.
import ast, os, sys, re, json
from collections import Counter

def fragments(racine):
    out = []
    for dp, _, fs in os.walk(racine):
        if '/.git' in dp or '/test' in dp: continue
        for f in fs:
            if not f.endswith('.py'): continue
            p = os.path.join(dp, f)
            try: src = open(p, encoding='utf-8', errors='ignore').read(); arbre = ast.parse(src)
            except Exception: continue
            rel = p.replace(racine + '/', '')
            for n in ast.walk(arbre):
                # 1. MOTIFS : les regex litterales
                if isinstance(n, ast.Constant) and isinstance(n.value, str):
                    v = n.value
                    if len(v) > 4 and re.search(r'(\\d|\\w|\\s|\[\^|\(\?|\{\d)', v):
                        out.append(('MOTIF', v[:70], rel, n.lineno))
                # 2. TABLES : dict/list de constantes = savoir tabule (taux, correspondances)
                if isinstance(n, ast.Dict) and len(n.keys) >= 3:
                    if all(isinstance(k, ast.Constant) for k in n.keys if k):
                        apercu = ', '.join(str(k.value)[:12] for k in n.keys[:4] if k)
                        out.append(('TABLE', f'{len(n.keys)} entrees : {apercu}…', rel, n.lineno))
                # 3. FORMULES : expressions arithmetiques nommees
                if isinstance(n, ast.Assign) and isinstance(n.value, ast.BinOp):
                    cible = n.targets[0]
                    if isinstance(cible, ast.Name):
                        out.append(('FORMULE', cible.id, rel, n.lineno))
    return out

if __name__ == '__main__':
    r = sys.argv[1]
    frs = fragments(r)
    c = Counter(t for t, _, _, _ in frs)
    print(f"=== {r} : {len(frs)} fragments SOUS le niveau fonction ===")
    for t, n in c.most_common(): print(f"   {t:9} {n}")
    for t in ('MOTIF', 'TABLE', 'FORMULE'):
        ex = [x for x in frs if x[0] == t][:4]
        if not ex: continue
        print(f"\n--- {t} ---")
        for _, v, f, l in ex: print(f"   {v}\n      chez {f}:{l}")
    json.dump([{'type': t, 'apercu': v, 'fichier': f, 'ligne': l} for t, v, f, l in frs],
              open('fragments.json', 'w'), indent=1)
    print(f"\n{len(frs)} fragments releves dans fragments.json (0 copie)")
