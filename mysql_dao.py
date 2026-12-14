"""Étape 3 : implémentation MySQL (serveur distant, base `boutique`).

Prérequis : pip install mysql-connector-python
Configuration via variables d'environnement (valeurs par défaut en XAMPP/WAMP) :
    MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE
"""
import os

try:
    import mysql.connector
    from mysql.connector import errorcode
except ImportError:  # module non installé
    mysql = None

from dao_base import BaseDAO, ErreurBaseDeDonnees, ErreurDoublon
from modeles import Client, Produit


class MysqlDAO(BaseDAO):
    def __init__(self, host=None, port=None, user=None, password=None, database=None):
        if mysql is None:
            raise ErreurBaseDeDonnees(
                "Module manquant : pip install mysql-connector-python"
            )
        self.config = dict(
            host=host or os.getenv("MYSQL_HOST", "localhost"),
            port=int(port or os.getenv("MYSQL_PORT", 3306)),
            user=user or os.getenv("MYSQL_USER", "root"),
            password=password or os.getenv("MYSQL_PASSWORD", ""),
        )
        self.database = database or os.getenv("MYSQL_DATABASE", "boutique")
        try:
            self.conn = mysql.connector.connect(connection_timeout=5, **self.config)
            cur = self.conn.cursor()
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{self.database}` "
                        "CHARACTER SET utf8mb4")
            self.conn.database = self.database
            self._creer_tables(cur)
            cur.close()
        except mysql.connector.Error as e:
            raise ErreurBaseDeDonnees(f"Connexion MySQL impossible : {e}") from e

    def _creer_tables(self, cur):
        cur.execute(
            """CREATE TABLE IF NOT EXISTS produit (
                   id   INT AUTO_INCREMENT PRIMARY KEY,
                   nom  VARCHAR(100) NOT NULL,
                   prix DECIMAL(10,2) NOT NULL)"""
        )
        cur.execute(
            """CREATE TABLE IF NOT EXISTS client (
                   id    INT AUTO_INCREMENT PRIMARY KEY,
                   nom   VARCHAR(100) NOT NULL,
                   email VARCHAR(150) NOT NULL UNIQUE)"""
        )
        self.conn.commit()

    def _executer(self, sql, params=(), lecture=None, message="Erreur MySQL"):
        """Exécute une requête ; lecture = 'all' | 'one' | None (écriture)."""
        cur = None
        try:
            self.conn.ping(reconnect=True, attempts=2, delay=1)
            cur = self.conn.cursor()
            cur.execute(sql, params)
            if lecture == "all":
                return cur.fetchall()
            if lecture == "one":
                return cur.fetchone()
            self.conn.commit()
            return cur.lastrowid, cur.rowcount
        except mysql.connector.IntegrityError as e:
            self.conn.rollback()
            if e.errno == errorcode.ER_DUP_ENTRY:
                raise ErreurDoublon("Valeur déjà utilisée (doublon).") from e
            raise ErreurBaseDeDonnees(f"{message} : {e}") from e
        except mysql.connector.Error as e:
            raise ErreurBaseDeDonnees(f"{message} : {e}") from e
        finally:
            if cur:
                cur.close()

    # --- Produits ---------------------------------------------------
    def ajouter_produit(self, produit):
        produit.id, _ = self._executer(
            "INSERT INTO produit (nom, prix) VALUES (%s, %s)",
            (produit.nom, produit.prix), message="Ajout du produit impossible")
        return produit

    def lister_produits(self):
        rows = self._executer("SELECT id, nom, prix FROM produit ORDER BY id",
                              lecture="all", message="Lecture des produits impossible")
        return [Produit(nom, float(prix), id) for id, nom, prix in rows]

    def modifier_prix_produit(self, id_produit, nouveau_prix):
        _, n = self._executer(
            "UPDATE produit SET prix = %s WHERE id = %s",
            (float(nouveau_prix), id_produit),
            message="Modification du prix impossible")
        return n > 0

    # --- Clients ----------------------------------------------------
    def ajouter_client(self, client):
        client.id, _ = self._executer(
            "INSERT INTO client (nom, email) VALUES (%s, %s)",
            (client.nom, client.email), message="Ajout du client impossible")
        return client

    def lister_clients(self):
        rows = self._executer("SELECT id, nom, email FROM client ORDER BY id",
                              lecture="all", message="Lecture des clients impossible")
        return [Client(nom, email, id) for id, nom, email in rows]

    def rechercher_client_par_email(self, email):
        row = self._executer("SELECT id, nom, email FROM client WHERE email = %s",
                             (email,), lecture="one", message="Recherche impossible")
        return Client(row[1], row[2], row[0]) if row else None

    def fermer(self):
        try:
            self.conn.close()
        except Exception:
            pass