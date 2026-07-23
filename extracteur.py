#!/usr/bin/env python3
# EXTRACTEUR — pièce n°1 de l'usine.
# Lit un logiciel existant, sépare en 3 tas : ATELIER (jeter) / CHARPENTE (s'évapore à plat) /
# PIECE (ce qui sert vraiment), et convertit chaque PIECE en fiche ANTÉ-SHANNON :
#   plus d'appelant ni d'appelé, plus d'arguments : de la MATIERE EXIGEE sur le tableau,
#   et de la MATIERE DEPOSEE.
# Ne décide rien tout seul : il PROPOSE trois tas avec la raison. L'humain tranche.
import ast, os, sys, json

HOOKS = ('get_queryset','save_model','formfield_for_','has_add_permission','has_change_permission',
         'has_delete_permission','has_view_permission','changelist_view','change_view','get_form',
         'get_fieldsets','get_urls','get_absolute_url','ready','save_related','get_list_display',
         'get_list_filter','get_readonly_fields','response_post_save','get_changeform','lookups',
         'queryset','render','dispatch','get_context_data','setup','teardown')
ATELIER = ('test','conftest','setup','benchmark','mypy','precommit','lint','debug','main','cli',
           'parse_args','configure_logging','is_available','__repr__','__str__')
PASSE_PLAT = ('to_dict','from_dict','as_dict','serialize','deserialize','populate','clone','copy',
              'to_json','from_json','get_','set_')

def signaux(fn, src_file):
    s = {}
    s['params'] = [a.arg for a in fn.args.args if a.arg not in ('self','cls')]
    s['rend'] = any(isinstance(n, ast.Return) and n.value is not None for n in ast.walk(fn))
    corps = list(ast.walk(fn))
    s['calcul'] = sum(isinstance(n, (ast.BinOp, ast.Compare, ast.IfExp, ast.ListComp,
                                     ast.DictComp, ast.For, ast.While)) for n in corps)
    s['appels'] = sum(isinstance(n, ast.Call) for n in corps)
    s['lignes'] = (fn.end_lineno or fn.lineno) - fn.lineno + 1
    s['self'] = sum(1 for n in corps if isinstance(n, ast.Attribute)
                    and isinstance(n.value, ast.Name) and n.value.id == 'self')
    s['fichier'] = src_file
    return s

def trier(nom, s):
    f = s['fichier'].lower()
    if any(k in f for k in ('test','conftest','setup.py','docs','example')):
        return 'ATELIER', 'fichier d outillage'
    if any(nom.startswith(a) or nom == a for a in ATELIER):
        return 'ATELIER', 'nom d outillage dev'
    if any(h in nom for h in HOOKS):
        return 'CHARPENTE', 'crochet de framework (navigation/droits/vues)'
    if any(nom.startswith(p) for p in PASSE_PLAT) and s['calcul'] <= 1:
        return 'CHARPENTE', 'passe-plat / conversion de type'
    if not s['rend']:
        return 'CHARPENTE', 'ne depose rien (effet interne seulement)'
    if s['calcul'] == 0 and s['appels'] > 0:
        return 'CHARPENTE', 'delegue seulement, ne calcule rien'
    if not s['params']:
        return 'CHARPENTE', 'aucune matiere exigee (lit un etat interne)'
    if s['self'] > 3:
        return 'CHARPENTE', 'accroche a un etat d objet'
    return 'PIECE', f"calcule ({s['calcul']}) et depose, sur {len(s['params'])} matiere(s)"

def fiche_as(nom, s):
    return {'piece': nom,
            'exige': s['params'],                 # matiere qui doit etre sur le tableau
            'depose': nom.lstrip('_'),            # matiere posee en retour
            'pur': s['self'] == 0,
            'poids': s['lignes']}

def lire(racine):
    out = []
    for dp, _, fs in os.walk(racine):
        if '/.git' in dp: continue
        for f in fs:
            if not f.endswith('.py'): continue
            p = os.path.join(dp, f)
            try: arbre = ast.parse(open(p, encoding='utf-8', errors='ignore').read())
            except Exception: continue
            for n in ast.walk(arbre):
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    s = signaux(n, p)
                    tas, raison = trier(n.name, s)
                    out.append((tas, n.name, raison, s))
    return out

if __name__ == '__main__':
    racine = sys.argv[1]
    res = lire(racine)
    tas = {'ATELIER': [], 'CHARPENTE': [], 'PIECE': []}
    for t, nom, raison, s in res: tas[t].append((nom, raison, s))
    total = len(res)
    print(f"=== {racine} : {total} fonctions lues ===\n")
    for t in ('ATELIER', 'CHARPENTE', 'PIECE'):
        n = len(tas[t]); print(f"{t:10} {n:4}  ({100*n/total:.0f} %)")
    print(f"\n--- JETE : {100*(len(tas['ATELIER'])+len(tas['CHARPENTE']))/total:.0f} % ---")
    print("\nExemples de ce qu on JETTE (charpente) :")
    for nom, raison, s in tas['CHARPENTE'][:6]: print(f"   x {nom:28} {raison}")
    print("\nCE QUI SERT VRAIMENT, en fiches ANTE-SHANNON :")
    for nom, raison, s in sorted(tas['PIECE'], key=lambda x: -x[2]['calcul'])[:10]:
        f = fiche_as(nom, s)
        pur = 'pure' if f['pur'] else 'accrochee'
        print(f"   . {f['piece']:26} exige {f['exige']}  ->  depose '{f['depose']}'   ({pur})")
    json.dump([fiche_as(n, s) for n, r, s in tas['PIECE']], open('pieces-as.json', 'w'), indent=1)
    print(f"\n{len(tas['PIECE'])} fiches ecrites dans pieces-as.json")
