from collections import Counter

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from Corpus import nettoyer_texte


class SearchEngine:
    def __init__(self, corpus):
        self.corpus = corpus
        self.ids = list(corpus.id2doc)
        textes = [nettoyer_texte(corpus.id2doc[i].texte).split() for i in self.ids]

        mots = sorted({mot for texte in textes for mot in texte})
        self.vocab = {mot: {"id": j} for j, mot in enumerate(mots)}

        # presque toutes les cases valent 0, donc on ne donne à csr_matrix que les autres
        lignes, colonnes, valeurs = [], [], []
        for i, texte in enumerate(textes):
            for mot, nb in Counter(texte).items():
                lignes.append(i)
                colonnes.append(self.vocab[mot]["id"])
                valeurs.append(nb)
        self.mat_TF = csr_matrix((valeurs, (lignes, colonnes)), shape=(len(textes), len(mots)))

        occurrences = self.mat_TF.sum(axis=0).A1
        documents = (self.mat_TF > 0).sum(axis=0).A1
        for infos in self.vocab.values():
            infos["occurrences"] = int(occurrences[infos["id"]])
            infos["documents"] = int(documents[infos["id"]])

        # un mot présent dans tous les documents a un idf de 0 : il n'aide pas à les départager
        self.idf = np.log(len(textes) / documents)
        self.mat_TFxIDF = csr_matrix(self.mat_TF.multiply(self.idf))
        self.normes = np.sqrt(self.mat_TFxIDF.multiply(self.mat_TFxIDF).sum(axis=1)).A1

    def search(self, requete, n=10):
        vecteur = np.zeros(len(self.vocab))
        for mot in nettoyer_texte(requete).split():
            if mot in self.vocab:
                j = self.vocab[mot]["id"]
                vecteur[j] += self.idf[j]

        # where évite de diviser par 0 quand aucun mot de la requête n'est dans vocab
        produits = self.mat_TFxIDF @ vecteur
        normes = self.normes * np.linalg.norm(vecteur)
        scores = np.divide(produits, normes, out=np.zeros(len(produits)), where=normes > 0)

        resultats = []
        for i in np.argsort(-scores)[:n]:
            if scores[i] > 0:
                doc = self.corpus.id2doc[self.ids[i]]
                resultats.append({"id": self.ids[i], "score": round(scores[i], 3),
                                  "type": doc.getType(), "titre": doc.titre})
        return pd.DataFrame(resultats, columns=["id", "score", "type", "titre"])
