# Projet Python : moteur de recherche Hacker News et Arxiv

Projet de Programmation de spécialité (Python), 2026-2027.
Binôme : MECHERI Souleiman (2232870) et MOSOMONI Jason (2223042).

Version 2 (tag `v2`, TD 3 à 7) : on récupère des documents sur le thème « climate »
depuis Hacker News et Arxiv, on les range dans un corpus, puis on peut y chercher
des mots, voir les mots les plus fréquents et lancer un moteur de recherche TF-IDF.
La version 1 (tag `v1`) s'arrêtait au TD 4.

Le rapport se trouve dans `rapport/rapport_MECHERI_MOSOMONI.pdf`.

## Installation

Python 3.10 ou plus récent :

```
pip install -r requirements.txt
```

## Utilisation

```
python main.py
```

Le corpus est lu dans `data/corpus.csv`. Si ce fichier n'existe pas, le programme
interroge les API puis le crée. Le menu propose 10 choix : infos, tris, affichage
d'un document, statistiques d'un auteur, sauvegarde, recherche d'un mot,
concordancier, mots fréquents et moteur de recherche.

## Tests

```
python -m unittest -v
```

## Fichiers

```
main.py          menu texte
collecte.py      TD 3 : récupération des documents
Document.py      TD 4 et 5 : Document, classes filles et DocumentFactory
Author.py        TD 4 : classe Author
Corpus.py        TD 4 à 6 : Corpus, CorpusUnique (singleton), recherche et statistiques
SearchEngine.py  TD 7 : moteur de recherche
test_projet.py   tests unitaires
data/corpus.csv  documents récupérés (séparés par des tabulations)
```
