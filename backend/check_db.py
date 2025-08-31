import sqlite3
import os

# Connexion à la base de données
db_path = 'immob_dev.sqlite'
if not os.path.exists(db_path):
    print(f"Base de données {db_path} non trouvée")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Lister toutes les tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("=== Tables dans la base de données ===")
for table in tables:
    print(f"- {table[0]}")

# Vérifier le contenu des tables principales
tables_principales = ['agence', 'bailleur', 'locataire', 'bien']

for table_name in tables_principales:
    if table_name in [t[0] for t in tables]:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
        count = cursor.fetchone()[0]
        print(f"\n=== Table {table_name} ===")
        print(f"Nombre d'enregistrements: {count}")
        
        if count > 0:
            # Obtenir les colonnes
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            column_names = [col[1] for col in columns]
            print(f"Colonnes: {', '.join(column_names)}")
            
            # Afficher quelques exemples
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3;")
            rows = cursor.fetchall()
            for i, row in enumerate(rows, 1):
                print(f"Enregistrement {i}: {dict(zip(column_names, row))}")
        else:
            print("Aucune donnée trouvée")

conn.close()
print("\n=== Analyse terminée ===")