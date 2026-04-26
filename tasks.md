1. Déclaration des Objets
2. Authentification & Sécurité (Hybride)
API (Serveur) : Délivrance des accès

Route POST /login : Vérifie les identifiants et renvoie le Token initial + clé de chiffrement (pour la DB locale).

Local (Mobile/PC) : Gestion Auth Offline

Implémentation du chiffrement local du mot de passe (Hash).

Logique d'expiration : forcer une reconnexion online tous les X jours (sécurité).

3. Gestion des Comptes & Rôles (Admin & Secrétaire)
API (Serveur) : CRUD Comptes

Routes Admin :

Créer / Modifier / Suspendre un compte Médecin ou Secrétaire.

Génération automatique des mots de passe provisoires (envoi par email ou affichage admin).

API (Serveur) : Liaison Médecin–Secrétaire
4. Gestion des Données Patients (Le “Cœur” Offline)
Local (Mobile/PC) : Logique de Persistance (SQLite)

Création des tables locales :

pré-formulaire

patient en cours

patient traité

Gestion des données

Autres

Gestion des Langues

Gestion Historique & moteur de recherche local optimisé

5. Intégration du Moteur IA

Service d’Inférence

Formatage de la réponse

6. Génération du document Médical
7. Moteur de Synchronisation (Sync Engine)
Local : Détection & Queue

Service d’écoute réseau (Listener)

Sélection des données : ne prendre que les nouveaux cas validés

API (Serveur) : Endpoint de Réception (Upload)

Route POST /sync/upload

Reçoit un JSON batch (ex : 50 cas)

Validation des données entrantes (format, intégrité)

Insertion en base serveur (PostgreSQL)

API (Serveur) : Endpoint de Mise à jour Modèle (Download)