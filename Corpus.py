import re
from collections import Counter

import pandas as pd

from Author import Author
from Document import DocumentFactory


def supprimer_balises(texte):
    return re.sub(r"<[^>]+>", " ", texte)


def nettoyer_texte(texte):
    texte = supprimer_balises(texte).lower().replace("\n", " ")
    # \W prend la ponctuation, \d les chiffres, et _ compte comme une lettre pour \W donc on l'ajoute
    return re.sub(r"[\W\d_]+", " ", texte)


def singleton(cls):
    instance = [None]

    def wrapper(*args, **kwargs):
        if instance[0] is None:
            instance[0] = cls(*args, **kwargs)
        return instance[0]
    return wrapper


class Corpus:
    def __init__(self, nom):
        self.nom = nom
        self.authors = {}
        self.id2doc = {}
        self.ndoc = 0
        self.naut = 0
        self.chaine = None

    def add(self, doc):
        doc_id = self.ndoc
        self.id2doc[doc_id] = doc
        self.ndoc += 1
        self.chaine = None
        if doc.auteur not in self.authors:
            self.authors[doc.auteur] = Author(doc.auteur)
            self.naut += 1
        self.authors[doc.auteur].add(doc_id, doc)

    def show_par_date(self, n):
        docs = sorted(self.id2doc.values(), key=lambda d: d.date, reverse=True)
        for doc in docs[:n]:
            print(doc.date.date(), f"[{doc.getType()}]", doc.titre)

    def show_par_titre(self, n):
        docs = sorted(self.id2doc.values(), key=lambda d: d.titre.lower())
        for doc in docs[:n]:
            print(f"[{doc.getType()}]", doc.titre)

    def __repr__(self):
        return f"Corpus {self.nom} : {self.ndoc} documents, {self.naut} auteurs"

    def texte_complet(self):
        # gardée en mémoire pour ne pas tout recoller à chaque recherche
        if self.chaine is None:
            self.chaine = " ".join(d.texte for d in self.id2doc.values())
        return self.chaine

    def search(self, mot, taille=40):
        texte = self.texte_complet()
        return [texte[max(0, m.start() - taille):m.end() + taille]
                for m in re.finditer(re.escape(mot), texte, re.IGNORECASE)]

    def concorde(self, motif, taille=30):
        texte = self.texte_complet()
        lignes = [(texte[max(0, m.start() - taille):m.start()], m.group(), texte[m.end():m.end() + taille])
                  for m in re.finditer(motif, texte, re.IGNORECASE)]
        return pd.DataFrame(lignes, columns=["contexte gauche", "motif trouvé", "contexte droit"])

    def freq(self):
        occurrences = Counter()
        documents = Counter()
        # le set sert à ne compter un mot qu'une fois par document
        for doc in self.id2doc.values():
            mots = nettoyer_texte(doc.texte).split()
            occurrences.update(mots)
            documents.update(set(mots))
        freq = pd.DataFrame({"occurrences": occurrences, "documents": documents})
        return freq.sort_values("occurrences", ascending=False)

    def stats(self, n=10):
        freq = self.freq()
        print("Nombre de mots différents :", len(freq))
        print(freq.head(n))

    def save(self, chemin):
        lignes = [{"id": i} | d.to_dict() for i, d in self.id2doc.items()]
        # sans convert_dtypes, pandas écrit 12.0 au lieu de 12 (colonne vide pour Arxiv)
        pd.DataFrame(lignes).convert_dtypes().to_csv(chemin, sep="\t", index=False)

    def load(self, chemin):
        df = pd.read_csv(chemin, sep="\t", dtype=str, keep_default_na=False)
        for _, ligne in df.iterrows():
            self.add(DocumentFactory.creer(ligne))


# singleton sur une sous-classe, sinon impossible de faire une copie du corpus (choix 6, tests)
@singleton
class CorpusUnique(Corpus):
    pass
