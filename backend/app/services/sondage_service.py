import logging
from datetime import datetime
from app.models import Agence, Sondage, QuestionSondage, ReponseSondage, Locataire, Bailleur, User
from app import db
from app.services.notification_service import NotificationService
from app.services.email_service import EmailService
from sqlalchemy import func

logger = logging.getLogger(__name__)

class SondageService:
    @staticmethod
    def get_all_sondages(agence_id, type_sondage=None, statut=None):
        """Récupère tous les sondages d'une agence avec filtrage optionnel"""
        try:
            query = Sondage.query.filter_by(agence_id=agence_id)
            
            # Filtrer par type de sondage si spécifié
            if type_sondage:
                query = query.filter_by(type=type_sondage)
            
            # Filtrer par statut si spécifié
            if statut:
                query = query.filter_by(statut=statut)
            
            # Ordonner par date de création décroissante
            query = query.order_by(Sondage.date_creation.desc())
            
            return query.all(), None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des sondages: {str(e)}")
            return None, f"Erreur lors de la récupération des sondages: {str(e)}"
    
    @staticmethod
    def get_sondage_by_id(sondage_id, agence_id):
        """Récupère un sondage par son ID"""
        try:
            sondage = Sondage.query.filter_by(id=sondage_id, agence_id=agence_id).first()
            if not sondage:
                return None, "Sondage non trouvé"
            
            return sondage, None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du sondage: {str(e)}")
            return None, f"Erreur lors de la récupération du sondage: {str(e)}"
    
    @staticmethod
    def creer_sondage(titre, description, type_sondage, date_debut, date_fin, questions, agence_id):
        """Crée un nouveau sondage avec ses questions"""
        try:
            # Vérifier que l'agence existe
            agence = Agence.query.get(agence_id)
            if not agence:
                return None, "Agence non trouvée"
            
            # Vérifier que les dates sont valides
            date_debut_obj = datetime.strptime(date_debut, "%Y-%m-%d") if isinstance(date_debut, str) else date_debut
            date_fin_obj = datetime.strptime(date_fin, "%Y-%m-%d") if isinstance(date_fin, str) else date_fin
            
            if date_debut_obj > date_fin_obj:
                return None, "La date de début doit être antérieure à la date de fin"
            
            # Créer le sondage
            nouveau_sondage = Sondage(
                titre=titre,
                description=description,
                type=type_sondage,
                date_creation=datetime.utcnow(),
                date_debut=date_debut_obj,
                date_fin=date_fin_obj,
                statut="brouillon",
                agence_id=agence_id
            )
            
            db.session.add(nouveau_sondage)
            db.session.flush()  # Pour obtenir l'ID du sondage
            
            # Ajouter les questions
            for i, question_data in enumerate(questions):
                nouvelle_question = QuestionSondage(
                    sondage_id=nouveau_sondage.id,
                    texte=question_data.get('texte'),
                    type=question_data.get('type', 'texte'),
                    options=question_data.get('options'),  # JSON pour les choix multiples
                    obligatoire=question_data.get('obligatoire', False),
                    ordre=i + 1
                )
                db.session.add(nouvelle_question)
            
            db.session.commit()
            return nouveau_sondage, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la création du sondage: {str(e)}")
            return None, f"Erreur lors de la création du sondage: {str(e)}"
    
    @staticmethod
    def modifier_sondage(sondage_id, titre, description, type_sondage, date_debut, date_fin, questions, agence_id):
        """Modifie un sondage existant et ses questions"""
        try:
            # Récupérer le sondage
            sondage = Sondage.query.filter_by(id=sondage_id, agence_id=agence_id).first()
            if not sondage:
                return None, "Sondage non trouvé"
            
            # Vérifier que le sondage n'est pas déjà publié ou terminé
            if sondage.statut not in ["brouillon"]:
                return None, "Impossible de modifier un sondage déjà publié ou terminé"
            
            # Vérifier que les dates sont valides
            date_debut_obj = datetime.strptime(date_debut, "%Y-%m-%d") if isinstance(date_debut, str) else date_debut
            date_fin_obj = datetime.strptime(date_fin, "%Y-%m-%d") if isinstance(date_fin, str) else date_fin
            
            if date_debut_obj > date_fin_obj:
                return None, "La date de début doit être antérieure à la date de fin"
            
            # Mettre à jour le sondage
            sondage.titre = titre
            sondage.description = description
            sondage.type = type_sondage
            sondage.date_debut = date_debut_obj
            sondage.date_fin = date_fin_obj
            
            # Supprimer les questions existantes
            QuestionSondage.query.filter_by(sondage_id=sondage_id).delete()
            
            # Ajouter les nouvelles questions
            for i, question_data in enumerate(questions):
                nouvelle_question = QuestionSondage(
                    sondage_id=sondage_id,
                    texte=question_data.get('texte'),
                    type=question_data.get('type', 'texte'),
                    options=question_data.get('options'),  # JSON pour les choix multiples
                    obligatoire=question_data.get('obligatoire', False),
                    ordre=i + 1
                )
                db.session.add(nouvelle_question)
            
            db.session.commit()
            return sondage, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la modification du sondage: {str(e)}")
            return None, f"Erreur lors de la modification du sondage: {str(e)}"
    
    @staticmethod
    def supprimer_sondage(sondage_id, agence_id):
        """Supprime un sondage et ses questions"""
        try:
            # Récupérer le sondage
            sondage = Sondage.query.filter_by(id=sondage_id, agence_id=agence_id).first()
            if not sondage:
                return False, "Sondage non trouvé"
            
            # Vérifier que le sondage n'est pas déjà publié avec des réponses
            if sondage.statut == "publie" and ReponseSondage.query.filter_by(sondage_id=sondage_id).count() > 0:
                return False, "Impossible de supprimer un sondage publié avec des réponses"
            
            # Supprimer les questions
            QuestionSondage.query.filter_by(sondage_id=sondage_id).delete()
            
            # Supprimer les réponses si elles existent
            ReponseSondage.query.filter_by(sondage_id=sondage_id).delete()
            
            # Supprimer le sondage
            db.session.delete(sondage)
            db.session.commit()
            
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la suppression du sondage: {str(e)}")
            return False, f"Erreur lors de la suppression du sondage: {str(e)}"
    
    @staticmethod
    def publier_sondage(sondage_id, agence_id, destinataires=None):
        """Publie un sondage et envoie des notifications aux destinataires"""
        try:
            # Récupérer le sondage
            sondage = Sondage.query.filter_by(id=sondage_id, agence_id=agence_id).first()
            if not sondage:
                return False, "Sondage non trouvé"
            
            # Vérifier que le sondage est en brouillon
            if sondage.statut != "brouillon":
                return False, "Le sondage est déjà publié ou terminé"
            
            # Vérifier que le sondage a au moins une question
            if QuestionSondage.query.filter_by(sondage_id=sondage_id).count() == 0:
                return False, "Le sondage doit avoir au moins une question"
            
            # Mettre à jour le statut du sondage
            sondage.statut = "publie"
            db.session.commit()
            
            # Envoyer des notifications aux destinataires
            if destinataires:
                SondageService._envoyer_notifications_sondage(sondage, destinataires, agence_id)
            
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la publication du sondage: {str(e)}")
            return False, f"Erreur lors de la publication du sondage: {str(e)}"
    
    @staticmethod
    def _envoyer_notifications_sondage(sondage, destinataires, agence_id):
        """Envoie des notifications pour un sondage aux destinataires spécifiés"""
        try:
            # Préparer le message
            titre = f"Nouveau sondage : {sondage.titre}"
            contenu = f"Un nouveau sondage a été publié : {sondage.titre}. Merci de prendre quelques minutes pour y répondre."
            
            # Envoyer aux locataires si spécifié
            if 'locataires' in destinataires and destinataires['locataires']:
                locataires = Locataire.query.filter_by(agence_id=agence_id).all()
                for locataire in locataires:
                    # Créer une notification
                    NotificationService.creer_notification(
                        user_id=None,
                        titre=titre,
                        contenu=contenu,
                        type="sondage",
                        entite_id=sondage.id,
                        entite_type="sondage",
                        agence_id=agence_id,
                        destinataire_externe=locataire.id,
                        destinataire_type="locataire"
                    )
                    
                    # Envoyer un email si l'email est disponible
                    if locataire.email:
                        EmailService.envoyer_email(
                            destinataire=locataire.email,
                            sujet=titre,
                            contenu_html=f"<p>{contenu}</p><p>Connectez-vous à votre espace locataire pour y répondre.</p>",
                            agence_id=agence_id
                        )
            
            # Envoyer aux bailleurs si spécifié
            if 'bailleurs' in destinataires and destinataires['bailleurs']:
                bailleurs = Bailleur.query.filter_by(agence_id=agence_id).all()
                for bailleur in bailleurs:
                    # Créer une notification
                    NotificationService.creer_notification(
                        user_id=None,
                        titre=titre,
                        contenu=contenu,
                        type="sondage",
                        entite_id=sondage.id,
                        entite_type="sondage",
                        agence_id=agence_id,
                        destinataire_externe=bailleur.id,
                        destinataire_type="bailleur"
                    )
                    
                    # Envoyer un email si l'email est disponible
                    if bailleur.email:
                        EmailService.envoyer_email(
                            destinataire=bailleur.email,
                            sujet=titre,
                            contenu_html=f"<p>{contenu}</p><p>Connectez-vous à votre espace bailleur pour y répondre.</p>",
                            agence_id=agence_id
                        )
            
            # Envoyer aux utilisateurs si spécifié
            if 'utilisateurs' in destinataires and destinataires['utilisateurs']:
                utilisateurs = User.query.filter_by(agence_id=agence_id).all()
                for utilisateur in utilisateurs:
                    # Créer une notification
                    NotificationService.creer_notification(
                        user_id=utilisateur.id,
                        titre=titre,
                        contenu=contenu,
                        type="sondage",
                        entite_id=sondage.id,
                        entite_type="sondage",
                        agence_id=agence_id
                    )
                    
                    # Envoyer un email si l'email est disponible
                    if utilisateur.email:
                        EmailService.envoyer_email(
                            destinataire=utilisateur.email,
                            sujet=titre,
                            contenu_html=f"<p>{contenu}</p><p>Connectez-vous à l'application pour y répondre.</p>",
                            agence_id=agence_id
                        )
            
            return True
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi des notifications de sondage: {str(e)}")
            return False
    
    @staticmethod
    def terminer_sondage(sondage_id, agence_id):
        """Termine un sondage avant sa date de fin prévue"""
        try:
            # Récupérer le sondage
            sondage = Sondage.query.filter_by(id=sondage_id, agence_id=agence_id).first()
            if not sondage:
                return False, "Sondage non trouvé"
            
            # Vérifier que le sondage est publié
            if sondage.statut != "publie":
                return False, "Le sondage n'est pas publié"
            
            # Mettre à jour le statut du sondage
            sondage.statut = "termine"
            sondage.date_fin = datetime.utcnow()  # Mettre à jour la date de fin
            db.session.commit()
            
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la terminaison du sondage: {str(e)}")
            return False, f"Erreur lors de la terminaison du sondage: {str(e)}"
    
    @staticmethod
    def soumettre_reponses(sondage_id, reponses, repondant_id, type_repondant, agence_id):
        """Enregistre les réponses d'un répondant à un sondage"""
        try:
            # Récupérer le sondage
            sondage = Sondage.query.filter_by(id=sondage_id, agence_id=agence_id).first()
            if not sondage:
                return False, "Sondage non trouvé"
            
            # Vérifier que le sondage est publié
            if sondage.statut != "publie":
                return False, "Le sondage n'est pas disponible pour réponse"
            
            # Vérifier que le répondant n'a pas déjà répondu
            reponse_existante = ReponseSondage.query.filter_by(
                sondage_id=sondage_id,
                repondant_id=repondant_id,
                type_repondant=type_repondant
            ).first()
            
            if reponse_existante:
                return False, "Vous avez déjà répondu à ce sondage"
            
            # Récupérer toutes les questions du sondage
            questions = QuestionSondage.query.filter_by(sondage_id=sondage_id).all()
            questions_obligatoires = {q.id for q in questions if q.obligatoire}
            questions_repondues = set()
            
            # Enregistrer les réponses
            for reponse_data in reponses:
                question_id = reponse_data.get('question_id')
                valeur = reponse_data.get('valeur')
                
                # Vérifier que la question existe
                question = next((q for q in questions if q.id == question_id), None)
                if not question:
                    continue
                
                # Marquer la question comme répondue
                questions_repondues.add(question_id)
                
                # Créer la réponse
                nouvelle_reponse = ReponseSondage(
                    sondage_id=sondage_id,
                    question_id=question_id,
                    repondant_id=repondant_id,
                    type_repondant=type_repondant,
                    valeur=valeur,
                    date_reponse=datetime.utcnow()
                )
                db.session.add(nouvelle_reponse)
            
            # Vérifier que toutes les questions obligatoires ont été répondues
            if not questions_obligatoires.issubset(questions_repondues):
                db.session.rollback()
                return False, "Veuillez répondre à toutes les questions obligatoires"
            
            db.session.commit()
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la soumission des réponses: {str(e)}")
            return False, f"Erreur lors de la soumission des réponses: {str(e)}"
    
    @staticmethod
    def get_resultats_sondage(sondage_id, agence_id):
        """Récupère les résultats d'un sondage"""
        try:
            # Récupérer le sondage
            sondage = Sondage.query.filter_by(id=sondage_id, agence_id=agence_id).first()
            if not sondage:
                return None, "Sondage non trouvé"
            
            # Récupérer les questions
            questions = QuestionSondage.query.filter_by(sondage_id=sondage_id).order_by(QuestionSondage.ordre).all()
            
            # Initialiser les résultats
            resultats = {
                'sondage': {
                    'id': sondage.id,
                    'titre': sondage.titre,
                    'description': sondage.description,
                    'type': sondage.type,
                    'date_debut': sondage.date_debut.strftime("%Y-%m-%d"),
                    'date_fin': sondage.date_fin.strftime("%Y-%m-%d"),
                    'statut': sondage.statut
                },
                'statistiques': {
                    'total_repondants': 0,
                    'repartition_repondants': {}
                },
                'questions': []
            }
            
            # Calculer le nombre total de répondants uniques
            repondants = db.session.query(
                ReponseSondage.repondant_id,
                ReponseSondage.type_repondant
            ).filter_by(sondage_id=sondage_id).distinct().all()
            
            resultats['statistiques']['total_repondants'] = len(repondants)
            
            # Calculer la répartition des répondants par type
            repartition = {}
            for _, type_repondant in repondants:
                if type_repondant not in repartition:
                    repartition[type_repondant] = 0
                repartition[type_repondant] += 1
            
            resultats['statistiques']['repartition_repondants'] = repartition
            
            # Traiter chaque question
            for question in questions:
                question_resultats = {
                    'id': question.id,
                    'texte': question.texte,
                    'type': question.type,
                    'obligatoire': question.obligatoire
                }
                
                # Récupérer toutes les réponses pour cette question
                reponses = ReponseSondage.query.filter_by(
                    sondage_id=sondage_id,
                    question_id=question.id
                ).all()
                
                # Traiter les résultats selon le type de question
                if question.type in ['choix_unique', 'choix_multiple']:
                    # Pour les questions à choix, compter les occurrences de chaque option
                    options = question.options if question.options else []
                    compteur = {option: 0 for option in options}
                    
                    for reponse in reponses:
                        # Pour les choix multiples, la valeur peut être une liste
                        if question.type == 'choix_multiple' and isinstance(reponse.valeur, list):
                            for option in reponse.valeur:
                                if option in compteur:
                                    compteur[option] += 1
                        else:
                            if reponse.valeur in compteur:
                                compteur[reponse.valeur] += 1
                    
                    question_resultats['resultats'] = {
                        'compteur': compteur,
                        'total_reponses': len(reponses)
                    }
                elif question.type == 'echelle':
                    # Pour les questions à échelle, calculer la moyenne et la distribution
                    valeurs = [int(reponse.valeur) for reponse in reponses if reponse.valeur.isdigit()]
                    moyenne = sum(valeurs) / len(valeurs) if valeurs else 0
                    distribution = {}
                    
                    for valeur in valeurs:
                        if valeur not in distribution:
                            distribution[valeur] = 0
                        distribution[valeur] += 1
                    
                    question_resultats['resultats'] = {
                        'moyenne': moyenne,
                        'distribution': distribution,
                        'total_reponses': len(reponses)
                    }
                else:  # texte
                    # Pour les questions texte, renvoyer toutes les réponses
                    question_resultats['resultats'] = {
                        'reponses': [reponse.valeur for reponse in reponses],
                        'total_reponses': len(reponses)
                    }
                
                resultats['questions'].append(question_resultats)
            
            return resultats, None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des résultats du sondage: {str(e)}")
            return None, f"Erreur lors de la récupération des résultats du sondage: {str(e)}"
    
    @staticmethod
    def get_sondages_actifs_pour_repondant(repondant_id, type_repondant, agence_id):
        """Récupère les sondages actifs pour un répondant spécifique"""
        try:
            # Récupérer la date actuelle
            now = datetime.utcnow()
            
            # Récupérer les sondages actifs
            sondages = Sondage.query.filter(
                Sondage.agence_id == agence_id,
                Sondage.statut == "publie",
                Sondage.date_debut <= now,
                Sondage.date_fin >= now
            ).all()
            
            # Filtrer les sondages auxquels le répondant n'a pas encore répondu
            sondages_non_repondus = []
            for sondage in sondages:
                # Vérifier si le répondant a déjà répondu
                reponse_existante = ReponseSondage.query.filter_by(
                    sondage_id=sondage.id,
                    repondant_id=repondant_id,
                    type_repondant=type_repondant
                ).first()
                
                if not reponse_existante:
                    # Récupérer les questions pour ce sondage
                    questions = QuestionSondage.query.filter_by(sondage_id=sondage.id).order_by(QuestionSondage.ordre).all()
                    
                    # Ajouter le sondage avec ses questions
                    sondages_non_repondus.append({
                        'id': sondage.id,
                        'titre': sondage.titre,
                        'description': sondage.description,
                        'type': sondage.type,
                        'date_debut': sondage.date_debut.strftime("%Y-%m-%d"),
                        'date_fin': sondage.date_fin.strftime("%Y-%m-%d"),
                        'questions': [{
                            'id': q.id,
                            'texte': q.texte,
                            'type': q.type,
                            'options': q.options,
                            'obligatoire': q.obligatoire,
                            'ordre': q.ordre
                        } for q in questions]
                    })
            
            return sondages_non_repondus, None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des sondages actifs: {str(e)}")
            return None, f"Erreur lors de la récupération des sondages actifs: {str(e)}"
    
    @staticmethod
    def generer_rapport_satisfaction(agence_id, periode_debut=None, periode_fin=None, type_sondage=None):
        """Génère un rapport de satisfaction basé sur les sondages"""
        try:
            # Préparer la requête de base
            query = Sondage.query.filter_by(agence_id=agence_id, statut="termine")
            
            # Filtrer par période si spécifiée
            if periode_debut:
                periode_debut_obj = datetime.strptime(periode_debut, "%Y-%m-%d") if isinstance(periode_debut, str) else periode_debut
                query = query.filter(Sondage.date_fin >= periode_debut_obj)
            
            if periode_fin:
                periode_fin_obj = datetime.strptime(periode_fin, "%Y-%m-%d") if isinstance(periode_fin, str) else periode_fin
                query = query.filter(Sondage.date_debut <= periode_fin_obj)
            
            # Filtrer par type de sondage si spécifié
            if type_sondage:
                query = query.filter_by(type=type_sondage)
            
            # Récupérer les sondages
            sondages = query.all()
            
            # Initialiser le rapport
            rapport = {
                'periode': {
                    'debut': periode_debut,
                    'fin': periode_fin
                },
                'type_sondage': type_sondage,
                'nombre_sondages': len(sondages),
                'nombre_total_repondants': 0,
                'repartition_repondants': {},
                'satisfaction_globale': 0,
                'sondages': []
            }
            
            # Traiter chaque sondage
            total_satisfaction = 0
            nombre_sondages_satisfaction = 0
            
            for sondage in sondages:
                # Récupérer les résultats du sondage
                resultats, error = SondageService.get_resultats_sondage(sondage.id, agence_id)
                if error:
                    continue
                
                # Ajouter au nombre total de répondants
                rapport['nombre_total_repondants'] += resultats['statistiques']['total_repondants']
                
                # Mettre à jour la répartition des répondants
                for type_repondant, nombre in resultats['statistiques']['repartition_repondants'].items():
                    if type_repondant not in rapport['repartition_repondants']:
                        rapport['repartition_repondants'][type_repondant] = 0
                    rapport['repartition_repondants'][type_repondant] += nombre
                
                # Calculer la satisfaction moyenne pour ce sondage (si applicable)
                satisfaction_sondage = None
                for question in resultats['questions']:
                    if question['type'] == 'echelle' and 'resultats' in question and 'moyenne' in question['resultats']:
                        if satisfaction_sondage is None:
                            satisfaction_sondage = 0
                        satisfaction_sondage += question['resultats']['moyenne']
                
                # Si le sondage contient des questions d'échelle, calculer la moyenne
                if satisfaction_sondage is not None:
                    satisfaction_sondage = satisfaction_sondage / len([q for q in resultats['questions'] if q['type'] == 'echelle'])
                    total_satisfaction += satisfaction_sondage
                    nombre_sondages_satisfaction += 1
                
                # Ajouter le résumé du sondage au rapport
                rapport['sondages'].append({
                    'id': sondage.id,
                    'titre': sondage.titre,
                    'type': sondage.type,
                    'date_debut': sondage.date_debut.strftime("%Y-%m-%d"),
                    'date_fin': sondage.date_fin.strftime("%Y-%m-%d"),
                    'nombre_repondants': resultats['statistiques']['total_repondants'],
                    'satisfaction_moyenne': satisfaction_sondage
                })
            
            # Calculer la satisfaction globale
            if nombre_sondages_satisfaction > 0:
                rapport['satisfaction_globale'] = total_satisfaction / nombre_sondages_satisfaction
            
            return rapport, None
        except Exception as e:
            logger.error(f"Erreur lors de la génération du rapport de satisfaction: {str(e)}")
            return None, f"Erreur lors de la génération du rapport de satisfaction: {str(e)}"