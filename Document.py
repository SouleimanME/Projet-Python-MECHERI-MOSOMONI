from datetime import datetime


class Document:
    def __init__(self, titre, auteur, date, url, texte, type=""):
        self.titre = titre
        self.auteur = auteur
        if isinstance(date, str):
            date = datetime.fromisoformat(date[:19])
        self.date = date
        self.url = url
        self.texte = texte
        self.type = type

    def afficher(self):
        print("Titre :", self.titre)
        print("Auteur :", self.auteur)
        print("Date :", self.date)
        print("URL :", self.url)
        print("Type :", self.type)
        print("Texte :", self.texte)

    def to_dict(self):
        return {"titre": self.titre, "auteur": self.auteur, "date": self.date,
                "url": self.url, "texte": self.texte, "type": self.type}

    def __str__(self):
        return self.titre


class HackerNewsDocument(Document):
    def __init__(self, titre, auteur, date, url, texte, nb_commentaires=0):
        super().__init__(titre, auteur, date, url, texte, "hackernews")
        self.__nb_commentaires = nb_commentaires

    def getNbCommentaires(self):
        return self.__nb_commentaires

    def setNbCommentaires(self, nb_commentaires):
        self.__nb_commentaires = nb_commentaires

    def getType(self):
        return self.type

    def afficher(self):
        super().afficher()
        print("Commentaires :", self.__nb_commentaires)

    def to_dict(self):
        return super().to_dict() | {"nb_commentaires": self.__nb_commentaires}

    def __str__(self):
        return f"{self.titre} (Hacker News, {self.__nb_commentaires} commentaires)"


class ArxivDocument(Document):
    def __init__(self, titre, auteur, date, url, texte, coauteurs=None):
        super().__init__(titre, auteur, date, url, texte, "arxiv")
        self.__coauteurs = coauteurs or []

    def getCoauteurs(self):
        return self.__coauteurs

    def setCoauteurs(self, coauteurs):
        self.__coauteurs = coauteurs

    def getType(self):
        return self.type

    def afficher(self):
        super().afficher()
        print("Co-auteurs :", ", ".join(self.__coauteurs))

    def to_dict(self):
        return super().to_dict() | {"coauteurs": ";".join(self.__coauteurs)}

    def __str__(self):
        return f"{self.titre} (Arxiv, {len(self.__coauteurs) + 1} auteurs)"


class DocumentFactory:
    @staticmethod
    def creer(infos):
        match infos["type"]:
            case "hackernews":
                return HackerNewsDocument(infos["titre"], infos["auteur"], infos["date"], infos["url"],
                                          infos["texte"], int(infos["nb_commentaires"] or 0))
            case "arxiv":
                coauteurs = [nom for nom in infos["coauteurs"].split(";") if nom]
                return ArxivDocument(infos["titre"], infos["auteur"], infos["date"], infos["url"],
                                     infos["texte"], coauteurs)
        raise ValueError(f"Type de document inconnu : {infos['type']}")
