#!/usr/bin/env python3
"""
Script pour identifier la source exacte des données dans l'application
"""
import requests
import json
import sqlite3
import os

def test_api_connection():
    """Test la connexion avec l'API backend"""
    try:
        response = requests.get("http://localhost:5000/api/agences", params={
            "page": 1,
            "limit": 10,
            "sortBy": "nom",
            "sortOrder": "asc"
        })
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Connexion API réussie")
            print(f"   Total enregistrements: {data.get('total', 0)}")
            
            if data.get('data'):
                first_item = data['data'][0]
                print(f"   Premier élément: {first_item.get('nom', 'N/A')}")
                
                # Vérifier si c'est une donnée fictive
                mock_names = ['Immobilier Dakar Premium', 'Sénégal Habitat']
                if first_item.get('nom') in mock_names:
                    print("   ⚠️ DONNÉES FICTIVES détectées!")
                    return "MOCK_DATA"
                else:
                    print("   ✅ Données réelles détectées")
                    return "REAL_DATA"
            else:
                print("   ⚠️ Aucune donnée trouvée")
                return "EMPTY"
        else:
            print(f"❌ Erreur API: {response.status_code}")
            return "API_ERROR"
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur de connexion: {e}")
        return "CONNECTION_ERROR"

def check_database():
    """Vérifie le contenu de la base de données"""
    db_path = "backend/immob_dev.sqlite"
    if not os.path.exists(db_path):
        print(f"❌ Base de données non trouvée: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Lister les tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"📊 Tables trouvées: {tables}")
        
        if 'agences' in tables:
            cursor.execute("SELECT COUNT(*) FROM agences")
            count = cursor.fetchone()[0]
            print(f"📊 Nombre d'agences dans la DB: {count}")
            
            if count > 0:
                cursor.execute("SELECT nom, email, ville FROM agences LIMIT 3")
                agences = cursor.fetchall()
                for i, (nom, email, ville) in enumerate(agences, 1):
                    print(f"   {i}. {nom} ({ville}) - {email}")
            
            conn.close()
            return count > 0
        else:
            print("❌ Table 'agences' non trouvée")
            conn.close()
            return False
            
    except Exception as e:
        print(f"❌ Erreur DB: {e}")
        return False

def check_frontend_config():
    """Vérifie la configuration frontend"""
    env_file = ".env"
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            content = f.read()
            if "VITE_USE_MOCKS=false" in content:
                print("✅ Mocks désactivés dans la configuration")
                return False
            elif "VITE_USE_MOCKS=true" in content:
                print("⚠️ Mocks activés dans la configuration")
                return True
    else:
        print("❌ Fichier .env non trouvé")
    return None

if __name__ == "__main__":
    print("🔍 ANALYSE DE LA SOURCE DES DONNÉES")
    print("=" * 50)
    
    # 1. Vérifier la configuration frontend
    print("\n1️⃣ Configuration Frontend:")
    mocks_enabled = check_frontend_config()
    
    # 2. Vérifier la base de données
    print("\n2️⃣ Base de données:")
    has_db_data = check_database()
    
    # 3. Tester l'API
    print("\n3️⃣ Test API Backend:")
    api_status = test_api_connection()
    
    print("\n" + "=" * 50)
    print("📋 RÉSUMÉ:")
    
    if api_status == "MOCK_DATA":
        print("❌ Les données affichées sont des DONNÉES FICTIVES")
        print("   Source: Fichier mocks.ts dans le frontend")
        print("   Solution: Les mocks sont activés ou le backend ne retourne pas de données réelles")
    elif api_status == "REAL_DATA":
        print("✅ Les données affichées sont des DONNÉES RÉELLES")
        print("   Source: Base de données SQLite via l'API backend")
    elif api_status == "EMPTY":
        print("⚠️ Aucune donnée trouvée")
        print("   La base de données est vide, l'application affichera probablement des données par défaut")
    else:
        print(f"❌ Problème de connexion: {api_status}")
        print("   Vérifiez que le serveur backend est bien démarré")