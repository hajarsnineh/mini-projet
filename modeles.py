"""Étape 1 : classes métier."""


class Produit:
    def __init__(self, nom, prix, id=None):
        self.id = id
        self.nom = nom
        self.prix = float(prix)

    def __str__(self):
        return f"[Produit #{self.id}] {self.nom} - {self.prix:.2f} €"


class Client:
    def __init__(self, nom, email, id=None):
        self.id = id
        self.nom = nom
        self.email = email

    def __str__(self):
        return f"[Client #{self.id}] {self.nom} <{self.email}>"