import requests
import json

login_url = 'http://localhost:5000/api/auth/login'
login_data = {'username': 'admin', 'password': 'admin123'}
login_response = requests.post(login_url, json=login_data)

if login_response.status_code != 200:
    print('Login failed:', login_response.status_code, login_response.text)
else:
    token = login_response.json().get('access_token')
    if not token:
        print('No token received')
    else:
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {token}'
        }
        # Get bailleurs
        bailleurs_url = 'http://localhost:5000/api/bailleurs/'
        bailleurs_response = requests.get(bailleurs_url, headers=headers)
        print('Bailleurs Status:', bailleurs_response.status_code)
        if bailleurs_response.status_code == 200:
            bailleurs_data = bailleurs_response.json()
            bailleurs = bailleurs_data.get('data', [])
            print('Available Bailleurs:', json.dumps(bailleurs, indent=2))
        else:
            print('Bailleurs Response:', bailleurs_response.text)
            bailleurs = []

        # Create bailleur if none
        if not bailleurs:
            bailleur_data = {
                'nom': 'Test Bailleur',
                'prenom': 'John',
                'email': 'bailleur@test.com',
                'telephone': '123456789',
                'taux_gerance': 10.0
            }
            create_bailleur_response = requests.post(bailleurs_url, json=bailleur_data, headers=headers)
            print('Create Bailleur Status:', create_bailleur_response.status_code)
            print('Create Bailleur Response:', create_bailleur_response.text)
            if create_bailleur_response.status_code == 201:
                bailleur = create_bailleur_response.json()
                bailleurs = [bailleur]
            else:
                print('Failed to create bailleur')
                exit(1)

        bailleur_id = bailleurs[0]['id']

        # Get biens
        biens_url = 'http://localhost:5000/api/biens/'
        biens_response = requests.get(biens_url, headers=headers)
        print('Biens Status:', biens_response.status_code)
        if biens_response.status_code == 200:
            biens = biens_response.json().get('data', [])
            print('Available Biens:', json.dumps(biens, indent=2))
        else:
            print('Biens Response:', biens_response.text)
            biens = []

        # Create bien if none
        if not biens:
            bien_data = {
                'bailleur_id': bailleur_id,
                'type_bien': 'APPARTEMENT',
                'adresse': '123 Test Street',
                'loyer_base': 1000
            }
            create_bien_response = requests.post(biens_url, json=bien_data, headers=headers)
            print('Create Bien Status:', create_bien_response.status_code)
            print('Create Bien Response:', create_bien_response.text)
            if create_bien_response.status_code == 201:
                bien = create_bien_response.json()
                biens = [bien]
            else:
                print('Failed to create bien')
                exit(1)

        bien_id = biens[0]['id']

        # Get locataires
        locataires_url = 'http://localhost:5000/api/locataires/'
        locataires_response = requests.get(locataires_url, headers=headers)
        print('Locataires Status:', locataires_response.status_code)
        if locataires_response.status_code == 200:
            locataires_data = locataires_response.json()
            locataires = locataires_data.get('data', []) if 'data' in locataires_data else locataires_data.get('items', [])
            print('Available Locataires:', json.dumps(locataires, indent=2))
        else:
            print('Locataires Response:', locataires_response.text)
            locataires = []

        # Create locataire if none
        if not locataires:
            locataire_data = {
                'nom': 'Test Locataire',
                'telephone': '987654321'
            }
            create_locataire_response = requests.post(locataires_url, json=locataire_data, headers=headers)
            print('Create Locataire Status:', create_locataire_response.status_code)
            print('Create Locataire Response:', create_locataire_response.text)
            if create_locataire_response.status_code == 201:
                locataire = create_locataire_response.json()
                locataires = [locataire]
            else:
                print('Failed to create locataire')
                exit(1)

        locataire_id = locataires[0]['id']

        # Create contrat
        contrats_url = 'http://localhost:5000/api/contrats/'
        contrat_data = {
            'locataire_id': locataire_id,
            'bien_id': bien_id,
            'date_debut': '2024-10-01',
            'date_fin': '2025-10-01',
            'loyer_mensuel': 1000,
            'charges_mensuelles': 200,
            'caution_versee': 1000,
            'statut': 'ACTIF',
            'conditions_particulieres': 'Test diagnostic'
        }
        response = requests.post(contrats_url, json=contrat_data, headers=headers)
        print('Create Contrat Status Code:', response.status_code)
        print('Create Contrat Response:', response.text)
        try:
            print('Create Contrat JSON Response:', json.dumps(response.json(), indent=2))
        except:
            print('Non-JSON response')