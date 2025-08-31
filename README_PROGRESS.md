Fonctionnalités principales (lecture rapide)
==========================================

Voici, en quelques lignes, ce que l'application permet pour l'instant :

- Gestion des bailleurs — Ajouter un bailleur avec : nom, prénom, téléphone, email, adresse, taux de gérance.
- Gestion des biens — Ajouter / modifier / supprimer un bien (référence, type, adresse, surface, pièces, loyer, bailleur).
- Gestion des locataires — Ajouter / modifier / supprimer un locataire (nom, prénom, téléphone, email, profession, adresse).
- Contrats — Créer des contrats entre locataire et bien (dates, loyer, caution, statut).
- Paiements — Enregistrer un paiement (montant, mode, date) et afficher l'historique.
- Dépenses — Enregistrer des dépenses liées aux biens (type, montant, date, fournisseur).
- Reversements — Calculs et historiques des reversements vers les bailleurs.
- Dashboard — Vues synthétiques : nombre de biens, revenus mensuels, taux d'occupation, etc.

Exemples rapides (pour compréhension)
------------------------------------
- Ajouter un bailleur : on saisit Nom = "Kouassi", Prénom = "Jean", Téléphone = "70000000" et on clique "Enregistrer".
- Créer un bien : Référence = "A-101", Type = "APPARTEMENT", Adresse = "Quartier X", Surface = 55, Loyer = 120000 FCFA, Bailleur = Jean.
- Enregistrer un paiement : Contrat A-101, Montant = 120000, Mode = VIREMENT, Date = aujourd'hui.

Etat actuel
-----------
- La majorité des écrans CRUD (bailleurs, biens, locataires, contrats, paiements, dépenses) sont implémentés en interface.
- API backend disponible localement (préfixe `/api`).
- Quelques champs dans l'UI acceptent encore du texte libre (ex. type de bien) — fonctionne mais sera bientôt remplacé par des sélecteurs pour éviter les erreurs.


