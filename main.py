"""Étape 4 : menu CLI pour tester les DAO SQLite et MySQL."""
from dao_base import ErreurBaseDeDonnees, ErreurDoublon
from modeles import Client, Produit
from sqlite_dao import SqliteDAO
from mysql_dao import MysqlDAO

MENU = """
===== BOUTIQUE =====
1. Ajouter un produit
2. Lister les produits
3. Modifier le prix d'un produit
4. Ajouter un client
5. Lister les clients
6. Rechercher un client par email
0. Quitter
"""


def saisir_float(message):
    while True:
        try:
            valeur = float(input(message).replace(",", "."))
            if valeur < 0:
                raise ValueError
            return valeur
        except ValueError:
            print("  Veuillez saisir un nombre positif.")


def saisir_int(message):
    while True:
        try:
            return int(input(message))
        except ValueError:
            print("  Veuillez saisir un entier.")


def choisir_dao():
    while True:
        choix = input("Base de données ? (1 = SQLite, 2 = MySQL) : ").strip()
        try:
            if choix == "1":
                return SqliteDAO("boutique.db")
            if choix == "2":
                return MysqlDAO()
            print("  Choix invalide.")
        except ErreurBaseDeDonnees as e:
            print(f"  ✗ {e}")
            if choix == "2" and input("  Basculer sur SQLite ? (o/n) ").lower() == "o":
                return SqliteDAO("boutique.db")


def afficher(liste, vide):
    print("\n".join(str(x) for x in liste) if liste else vide)


def executer(dao, option):
    if option == "1":
        nom = input("Nom : ").strip()
        if not nom:
            return print("  Le nom est obligatoire.")
        print("  ✓ Ajouté :", dao.ajouter_produit(Produit(nom, saisir_float("Prix : "))))
    elif option == "2":
        afficher(dao.lister_produits(), "Aucun produit.")
    elif option == "3":
        id_p = saisir_int("Id du produit : ")
        ok = dao.modifier_prix_produit(id_p, saisir_float("Nouveau prix : "))
        print("  ✓ Prix modifié." if ok else "  Produit introuvable.")
    elif option == "4":
        nom = input("Nom : ").strip()
        email = input("Email : ").strip()
        if not nom or "@" not in email:
            return print("  Nom et email valides obligatoires.")
        print("  ✓ Ajouté :", dao.ajouter_client(Client(nom, email)))
    elif option == "5":
        afficher(dao.lister_clients(), "Aucun client.")
    elif option == "6":
        c = dao.rechercher_client_par_email(input("Email : ").strip())
        print(c if c else "  Aucun client avec cet email.")
    else:
        print("  Option invalide.")


def main():
    dao = choisir_dao()
    try:
        while True:
            print(MENU)
            option = input("Votre choix : ").strip()
            if option == "0":
                break
            try:
                executer(dao, option)
            except ErreurDoublon as e:
                print(f"  ✗ {e}")
            except ErreurBaseDeDonnees as e:
                print(f"  ✗ Erreur base de données : {e}")
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        dao.fermer()
        print("Au revoir !")


if __name__ == "__main__":
    main()