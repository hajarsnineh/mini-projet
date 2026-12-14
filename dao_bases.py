"""Interface commune des DAO + exceptions applicatives."""
from abc import ABC, abstractmethod


class ErreurBaseDeDonnees(Exception):
    """Erreur générique d'accès à la base (connexion, requête...)."""


class ErreurDoublon(ErreurBaseDeDonnees):
    """Violation d'unicité (ex : email déjà utilisé)."""


class BaseDAO(ABC):
    """Contrat que sqlite_dao et mysql_dao doivent respecter."""

    @abstractmethod
    def ajouter_produit(self, produit): ...

    @abstractmethod
    def lister_produits(self): ...

    @abstractmethod
    def modifier_prix_produit(self, id_produit, nouveau_prix): ...

    @abstractmethod
    def ajouter_client(self, client): ...

    @abstractmethod
    def lister_clients(self): ...

    @abstractmethod
    def rechercher_client_par_email(self, email): ...

    @abstractmethod
    def fermer(self): ...