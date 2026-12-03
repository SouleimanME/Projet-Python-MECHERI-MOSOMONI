import html
import json
import urllib.parse
import urllib.request

import pandas as pd
import xmltodict

from Corpus import supprimer_balises


def nettoyer(texte):
    return " ".join(supprimer_balises(html.unescape(texte or "")).split())


def lire_hackernews(donnees):
    docs = []
    for hit in donnees["hits"]:
        titre = nettoyer(hit["title"])
        docs.append({"titre": titre,
                     "auteur": hit["author"],
                     "date": hit["created_at"],
                     "url": hit.get("url") or "https://news.ycombinator.com/item?id=" + hit["objectID"],
                     # pas de story_text quand le post est juste un lien, on prend le titre à la place
                     "texte": nettoyer(hit.get("story_text")) or titre,
                     "type": "hackernews",
                     "nb_commentaires": hit.get("num_comments") or 0,
                     "coauteurs": ""})
    return docs


def lire_arxiv(texte_xml):
    entrees = xmltodict.parse(texte_xml)["feed"].get("entry", [])
    # piège : avec un seul article, xmltodict renvoie un dict et pas une liste
    if isinstance(entrees, dict):
        entrees = [entrees]
    docs = []
    for entree in entrees:
        auteurs = entree["author"]
        if isinstance(auteurs, dict):
            auteurs = [auteurs]
        noms = [nettoyer(a["name"]) for a in auteurs]
        docs.append({"titre": nettoyer(entree["title"]),
                     "auteur": noms[0],
                     "date": entree["published"],
                     "url": entree["id"],
                     "texte": nettoyer(entree["summary"]),
                     "type": "arxiv",
                     "nb_commentaires": 0,
                     "coauteurs": ";".join(noms[1:])})
    return docs


def collecter(theme, nombre):
    url = "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode(
        {"query": theme, "tags": "story", "hitsPerPage": nombre})
    with urllib.request.urlopen(url) as reponse:
        docs = lire_hackernews(json.load(reponse))

    url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": "all:" + theme, "start": 0, "max_results": nombre})
    with urllib.request.urlopen(url) as reponse:
        docs += lire_arxiv(reponse.read())

    df = pd.DataFrame(docs)
    df = df[df["texte"].str.len() >= 20]
    df.insert(0, "id", range(len(df)))
    return df
