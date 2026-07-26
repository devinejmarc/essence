# essence

**Combien, dans un logiciel, sert vraiment sa cause ?**

J'ai passé trois logiciels libres au crible. Sur **1923 fonctions lues, 283 servent** — les 1640 autres sont de l'outillage de développement et de la charpente qui n'existe que pour tenir l'architecture debout.

| logiciel | fonctions | gardées | |
|---|---|---|---|
| invoice2data | 532 | 98 | 18 % |
| ics-py | 493 | 61 | 12 % |
| dateparser | 898 | 124 | 14 % |
| **total** | **1923** | **283** | **15 %** |

Lancez-le sur votre propre dépôt. Le chiffre vous surprendra peut-être moins que ce qu'il range dans quel tas.

## Ce que ça fait

**1. Ça trie en trois tas**, avec le motif à chaque fois :

- `ATELIER` — outillage de développement (tests, lint, scripts de release). Ne tourne jamais chez l'utilisateur.
- `CHARPENTE` — crochets de framework, passe-plats, conversions de types, fonctions qui ne font que déléguer. N'existe que parce que le programme est empilé en couches.
- `PIÈCE` — ce qui calcule et rend un résultat.

**2. Ça convertit chaque pièce en fiche plate.** Une fonction a un appelant, un appelé, des arguments dans un ordre. Une fiche n'a que deux choses :

```
_match_template   exige [extracted_str, templates]  ->  dépose 'match_template'
                  chez invoice2data@4dfe859 : src/invoice2data/__main__.py:356
```

Plus de chaîne d'appels. La pièce attend sa matière, elle en dépose une autre. Deux pièces venues de deux projets différents peuvent se poser côte à côte sans adaptateur, puisqu'elles ne se connaissent pas.

**3. Ça ne copie aucun code.** La fiche porte les coordonnées — projet, version, fichier, ligne. La pièce reste chez elle, maintenue par ses auteurs.

**4. Ça descend sous la fonction.** `fragmenteur.py` relève les atomes réutilisables à l'intérieur : motifs (regex), tables de constantes, formules. Sur invoice2data : 100 fragments, dont 54 motifs. C'est souvent là que se trouve le morceau qui ressert ailleurs, pas dans la fonction qui l'enveloppe.

## Essayer

```bash
git clone <ce dépôt> && cd essence
python3 extracteur.py /chemin/vers/un/depot/python
python3 fragmenteur.py /chemin/vers/un/depot/python
python3 moissonneuse.py          # plusieurs dépôts d'affilée
```

Python 3, aucune dépendance. Sorties : `pieces-as.json`, `fragments.json`, `etagere-tags.json`.

## Ce que ça ne fait pas

- **Python uniquement.** Le lecteur est le module `ast` de Python. Pour d'autres langages il faut le remplacer (tree-sitter ferait l'affaire) ; le tri et la conversion, eux, ne dépendent pas du langage.
- **Fonctions seulement.** Le lecteur ne parcourt que les `FunctionDef` : ni les classes, ni les valeurs par défaut des paramètres. Mesuré sur Splink — tout le savoir réglé, les seuils de comparaison de noms `0.92 / 0.88 / 0.70`, vit dans des `__init__` de classes. L'extracteur ne le voit pas, et le fragmenteur non plus.
- **Le tri est une proposition, pas un verdict.** Ce sont des heuristiques, elles se trompent. « Ne dépose rien » range en charpente des fonctions qui agissent et qui sont de vraies pièces. À vous de trancher.
- **Aucune feuille de route, aucun support.** C'est un outil que j'utilise et que je partage.

## Ce que je cherche

Trois retours précis, plus utiles qu'un avis :

1. **Le tri en trois tas tient-il sur votre code ?** Où se trompe-t-il grossièrement ?
2. **La forme `exige` / `dépose` est-elle lisible** par quelqu'un qui ne l'a pas inventée ? Perd-elle quelque chose d'essentiel de la fonction d'origine ?
3. **Quel langage vous manque ?** Ça me dira quand échanger le lecteur.

Ouvrez une issue avec vos chiffres, même bruts. Un exemple de retour chiffré : [issue #1](../../issues/1).

## Licence

MIT.
