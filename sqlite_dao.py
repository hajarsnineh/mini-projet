"""Étape 2 : implémentation SQLite (base embarquée, fichier boutique.db)."""
import sqlite3

from dao_base import BaseDAO, ErreurBaseDeDonnees, ErreurDoublon
from modeles import Client, Produit


class SqliteDAO(BaseDAO):
    def __init__(self, chemin="boutique.db"):
        try:
            self.conn = sqlite3.connect(chemin)
            self._creer_tables()
        except sqlite3.Error as e:
            raise ErreurBaseDeDonnees(f"Connexion SQLite impossible : {e}") from e

    def _creer_tables(self):
        with self.conn:
            self.conn.execute(
                """CREATE TABLE IF NOT EXISTS produit (
                       id   INTEGER PRIMARY KEY AUTOINCREMENT,
                       nom  TEXT NOT NULL,
                       prix REAL NOT NULL CHECK (prix >= 0))"""
            )
            self.conn.execute(
                """CREATE TABLE IF NOT EXISTS client (
                       id    INTEGER PRIMARY KEY AUTOINCREMENT,
                       nom   TEXT NOT NULL,
                       email TEXT NOT NULL UNIQUE)"""
            )

    # --- Produits ---------------------------------------------------
    def ajouter_produit(self, produit):
        try:
            with self.conn:
                cur = self.conn.execute(
                    "INSERT INTO produit (nom, prix) VALUES (?, ?)",
                    (produit.nom, produit.prix),
                )
            produit.id = cur.lastrowid
            return produit
        except sqlite3.Error as e:
            raise ErreurBaseDeDonnees(f"Ajout du produit impossible : {e}") from e

    def lister_produits(self):
        try:
            rows = self.conn.execute(
                "SELECT id, nom, prix FROM produit ORDER BY id"
            ).fetchall()
            return [Produit(nom, prix, id) for id, nom, prix in rows]
        except sqlite3.Error as e:
            raise ErreurBaseDeDonnees(f"Lecture des produits impossible : {e}") from e

    def modifier_prix_produit(self, id_produit, nouveau_prix):
        """Retourne True si un produit a été modifié, False si id inconnu."""
        try:
            with self.conn:
                cur = self.conn.execute(
                    "UPDATE produit SET prix = ? WHERE id = ?",
                    (float(nouveau_prix), id_produit),
                )
            return cur.rowcount > 0
        except sqlite3.Error as e:
            raise ErreurBaseDeDonnees(f"Modification du prix impossible : {e}") from e

    # --- Clients ----------------------------------------------------
    def ajouter_client(self, client):
        try:
            with self.conn:
                cur = self.conn.execute(
                    "INSERT INTO client (nom, email) VALUES (?, ?)",
                    (client.nom, client.email),
                )
            client.id = cur.lastrowid
            return client
        except sqlite3.IntegrityError as e:
            raise ErreurDoublon(f"Email déjà utilisé : {client.email}") from e
        except sqlite3.Error as e:
            raise ErreurBaseDeDonnees(f"Ajout du client impossible : {e}") from e

    def lister_clients(self):
        try:
            rows = self.conn.execute(
                "SELECT id, nom, email FROM client ORDER BY id"
            ).fetchall()
            return [Client(nom, email, id) for id, nom, email in rows]
        except sqlite3.Error as e:
            raise ErreurBaseDeDonnees(f"Lecture des clients impossible : {e}") from e

    def rechercher_client_par_email(self, email):
        try:
            row = self.conn.execute(
                "SELECT id, nom, email FROM client WHERE email = ?", (email,)
            ).fetchone()
            return Client(row[1], row[2], row[0]) if row else None
        except sqlite3.Error as e:
            raise ErreurBaseDeDonnees(f"Recherche impossible : {e}") from e

    def fermer(self):
        self.conn.close()