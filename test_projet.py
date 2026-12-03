import io
import math
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime

import collecte
from Corpus import Corpus, CorpusUnique, nettoyer_texte, supprimer_balises
from Document import ArxivDocument, Document, DocumentFactory, HackerNewsDocument
from SearchEngine import SearchEngine

XML_ARXIV = """<feed>
  <entry><id>http://arxiv.org/abs/1</id><published>2020-01-02T00:00:00Z</published>
    <title>Un titre
      sur deux lignes</title><summary>Un résumé.</summary>
    <author><name>A</name></author><author><name>B</name></author></entry>
</feed>"""


def petit_corpus():
    corpus = Corpus("test")
    corpus.add(HackerNewsDocument("Bonjour", "alice", "2021-03-01T10:00:00Z", "u1",
                                  "Le climat change. Le climat chauffe.", 12))
    corpus.add(ArxivDocument("Arbre", "bob", "2022-06-15T08:30:00Z", "u2",
                             "Un arbre absorbe le carbone.", ["carol"]))
    corpus.add(HackerNewsDocument("Climat", "alice", "2020-01-10T12:00:00Z", "u3", "Le climat", 3))
    return corpus


class CollecteTest(unittest.TestCase):

    def test_nettoyer(self):
        self.assertEqual("a'b c", collecte.nettoyer("<p>a&#x27;b\n<i>c</i>"))

    def test_lire_hackernews(self):
        donnees = {"hits": [{"objectID": "7", "title": "Titre", "author": "bob",
                             "created_at": "2023-01-01T10:00:00Z", "url": None,
                             "story_text": None, "num_comments": None}]}
        doc = collecte.lire_hackernews(donnees)[0]
        self.assertEqual("Titre", doc["texte"])
        self.assertEqual("https://news.ycombinator.com/item?id=7", doc["url"])
        self.assertEqual(0, doc["nb_commentaires"])

    def test_lire_arxiv(self):
        doc = collecte.lire_arxiv(XML_ARXIV)[0]
        self.assertEqual("Un titre sur deux lignes", doc["titre"])
        self.assertEqual("A", doc["auteur"])
        self.assertEqual("B", doc["coauteurs"])
        self.assertEqual("arxiv", doc["type"])


class DocumentTest(unittest.TestCase):

    def test_date(self):
        doc = Document("T", "a", "2023-05-01T12:30:00Z", "u", "x")
        self.assertEqual(datetime(2023, 5, 1, 12, 30), doc.date)
        self.assertEqual("T", str(doc))

    def test_author(self):
        corpus = petit_corpus()
        self.assertEqual(2, corpus.authors["alice"].ndoc)
        self.assertEqual(4, corpus.authors["alice"].taille_moyenne())
        self.assertEqual("alice (2 documents)", str(corpus.authors["alice"]))

    def test_classes_filles(self):
        hn, arxiv, _ = petit_corpus().id2doc.values()
        self.assertEqual(("hackernews", "arxiv"), (hn.getType(), arxiv.getType()))
        self.assertEqual("Bonjour (Hacker News, 12 commentaires)", str(hn))
        self.assertEqual("Arbre (Arxiv, 2 auteurs)", str(arxiv))
        hn.setNbCommentaires(20)
        arxiv.setCoauteurs(["carol", "dan"])
        self.assertEqual((20, ["carol", "dan"]), (hn.getNbCommentaires(), arxiv.getCoauteurs()))

    def test_factory(self):
        infos = {"type": "hackernews", "titre": "T", "auteur": "a", "date": "2023-01-01 10:00:00",
                 "url": "u", "texte": "x", "nb_commentaires": "5", "coauteurs": ""}
        doc = DocumentFactory.creer(infos)
        self.assertIsInstance(doc, HackerNewsDocument)
        self.assertEqual(5, doc.getNbCommentaires())
        infos |= {"type": "arxiv", "coauteurs": "B;C"}
        self.assertEqual(["B", "C"], DocumentFactory.creer(infos).getCoauteurs())
        with self.assertRaises(ValueError):
            DocumentFactory.creer(infos | {"type": "reddit"})


class CorpusTest(unittest.TestCase):

    def test_add(self):
        corpus = petit_corpus()
        self.assertEqual(3, corpus.ndoc)
        self.assertEqual(2, corpus.naut)
        self.assertEqual("Corpus test : 3 documents, 2 auteurs", repr(corpus))

    def test_singleton(self):
        self.assertIs(CorpusUnique("a"), CorpusUnique("b"))
        self.assertEqual("a", CorpusUnique("c").nom)

    def test_tris(self):
        corpus = petit_corpus()
        sortie = io.StringIO()
        with redirect_stdout(sortie):
            corpus.show_par_date(2)
            corpus.show_par_titre(1)
        self.assertEqual(["2022-06-15 [arxiv] Arbre", "2021-03-01 [hackernews] Bonjour", "[arxiv] Arbre"],
                         sortie.getvalue().splitlines())

    def test_save_load(self):
        corpus = petit_corpus()
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "corpus.csv")
            corpus.save(chemin)
            copie = Corpus("copie")
            copie.load(chemin)
        self.assertEqual(corpus.ndoc, copie.ndoc)
        for i, doc in corpus.id2doc.items():
            self.assertEqual(vars(doc), vars(copie.id2doc[i]))

    def test_donnees_du_depot(self):
        corpus = Corpus("climate")
        corpus.load(os.path.join(os.path.dirname(__file__), "data", "corpus.csv"))
        self.assertGreater(corpus.ndoc, 100)
        self.assertTrue(all(len(d.texte) >= 20 for d in corpus.id2doc.values()))
        self.assertEqual({"hackernews", "arxiv"}, {d.getType() for d in corpus.id2doc.values()})


class TexteTest(unittest.TestCase):

    def test_supprimer_balises(self):
        self.assertEqual(" lien ", supprimer_balises('<a href="https://x.org" rel="nofollow">lien</a>'))

    def test_nettoyer_texte(self):
        self.assertEqual(["hello", "world", "ok"], nettoyer_texte("<p>Hello, World 2024!\nOK</p>").split())

    def test_search(self):
        corpus = petit_corpus()
        self.assertEqual(3, len(corpus.search("climat")))
        self.assertEqual([], corpus.search("pomme"))

    def test_concorde(self):
        resultats = petit_corpus().concorde(r"clim\w+", 5)
        self.assertEqual(["contexte gauche", "motif trouvé", "contexte droit"], list(resultats.columns))
        self.assertEqual(["Le ", "climat", " chan"], list(resultats.iloc[0]))
        self.assertEqual(3, len(resultats))

    def test_freq(self):
        freq = petit_corpus().freq()
        self.assertEqual("le", freq.index[0])
        self.assertEqual([4, 3], list(freq.loc["le"]))
        self.assertEqual([3, 2], list(freq.loc["climat"]))


class SearchEngineTest(unittest.TestCase):

    def setUp(self):
        self.moteur = SearchEngine(petit_corpus())

    def test_vocab(self):
        self.assertEqual(["absorbe", "arbre", "carbone", "change", "chauffe", "climat", "le", "un"],
                         list(self.moteur.vocab))
        self.assertEqual({"id": 5, "occurrences": 3, "documents": 2}, self.moteur.vocab["climat"])

    def test_matrices(self):
        self.assertEqual((3, 8), self.moteur.mat_TF.shape)
        self.assertEqual(2, self.moteur.mat_TF[0, 5])
        self.assertAlmostEqual(2 * math.log(3 / 2), self.moteur.mat_TFxIDF[0, 5])
        self.assertEqual(0, self.moteur.mat_TFxIDF[:, 6].sum())

    def test_search(self):
        resultats = self.moteur.search("Climat", 5)
        self.assertEqual(["id", "score", "type", "titre"], list(resultats.columns))
        self.assertEqual([2, 0], list(resultats["id"]))
        self.assertAlmostEqual(1.0, resultats["score"].iloc[0])
        self.assertTrue(self.moteur.search("pomme").empty)


if __name__ == "__main__":
    unittest.main()
