import os
import re

import collecte
from Corpus import Corpus, CorpusUnique
from SearchEngine import SearchEngine

DOSSIER = os.path.dirname(os.path.abspath(__file__))
FICHIER = os.path.join(DOSSIER, "data", "corpus.csv")
THEME = "climate"
NOMBRE = 250

MENU = """
1. Infos sur le corpus
2. Documents triés par date
3. Documents triés par titre
4. Afficher un document
5. Statistiques d'un auteur
6. Sauvegarder puis recharger le corpus
7. Chercher un mot dans les textes
8. Concordancier
9. Mots les plus fréquents
10. Moteur de recherche
0. Quitter"""


def infos(corpus):
    textes = [d.texte for d in corpus.id2doc.values()]
    mots = sum(len(t.split(" ")) for t in textes) / len(textes)
    phrases = sum(len(t.split(".")) for t in textes) / len(textes)
    print(corpus)
    print(f"En moyenne {mots:.0f} mots et {phrases:.1f} phrases par document")
    print("Taille de tous les textes réunis :", len(corpus.texte_complet()), "caractères")


def stats_auteur(corpus):
    nom = input("Nom de l'auteur : ").strip()
    if nom not in corpus.authors:
        print("Auteur inconnu")
        return
    auteur = corpus.authors[nom]
    print(auteur)
    print(f"Taille moyenne : {auteur.taille_moyenne():.0f} mots")
    for doc in auteur.production.values():
        print("-", doc)


def afficher_document(corpus):
    choix = input(f"Numéro du document (0 à {corpus.ndoc - 1}) : ").strip()
    if choix.isdigit() and int(choix) in corpus.id2doc:
        corpus.id2doc[int(choix)].afficher()
    else:
        print("Numéro invalide")


def sauvegarder_recharger(corpus):
    chemin = os.path.join(DOSSIER, "data", "copie.csv")
    corpus.save(chemin)
    copie = Corpus(corpus.nom)
    copie.load(chemin)
    os.remove(chemin)
    print("Rechargé :", copie)


def chercher(corpus):
    passages = corpus.search(input("Mot : ").strip())
    print(len(passages), "passages trouvés")
    for passage in passages[:10]:
        print("...", passage, "...")


def concordancier(corpus):
    try:
        resultats = corpus.concorde(input("Expression : ").strip())
    except re.error:
        print("Expression invalide")
        return
    print(len(resultats), "résultats")
    print(resultats.head(10).to_string(index=False))


def moteur_de_recherche(moteur):
    resultats = moteur.search(input("Mots-clefs : "), 10)
    if resultats.empty:
        print("Aucun résultat")
    for _, ligne in resultats.iterrows():
        print(f"{ligne['score']:.3f}  n°{ligne['id']}  [{ligne['type']}] {ligne['titre']}")


def main():
    if not os.path.exists(FICHIER):
        print("Téléchargement des documents...")
        collecte.collecter(THEME, NOMBRE).to_csv(FICHIER, sep="\t", index=False)
    corpus = CorpusUnique(THEME)
    corpus.load(FICHIER)
    moteur = SearchEngine(corpus)

    while True:
        print(MENU)
        match input("Choix : ").strip():
            case "1":
                infos(corpus)
            case "2":
                corpus.show_par_date(10)
            case "3":
                corpus.show_par_titre(10)
            case "4":
                afficher_document(corpus)
            case "5":
                stats_auteur(corpus)
            case "6":
                sauvegarder_recharger(corpus)
            case "7":
                chercher(corpus)
            case "8":
                concordancier(corpus)
            case "9":
                corpus.stats(10)
            case "10":
                moteur_de_recherche(moteur)
            case "0":
                break
            case _:
                print("Choix invalide")


if __name__ == "__main__":
    main()
