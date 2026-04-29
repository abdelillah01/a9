# Tâches du Backend — Système Expert Médical

---

## 1. Déclaration des Objets (Modèles de données)

On définit ici la structure de toutes les données que l'application va manipuler.
Par exemple : à quoi ressemble un "Patient" ? Il a un nom, un prénom, une date de naissance, un poids, une taille, etc.
Ces objets sont utilisés partout dans le projet — c'est la base de tout le reste.

Fichiers concernés : `app/models/`, `app/schemas/`

---

## 2. Authentification & Sécurité

**Ce que ça fait :** C'est le système de connexion. Quand un médecin ou une secrétaire entre son email et son mot de passe, le serveur vérifie ses identifiants et lui donne un "Token" (une sorte de badge numérique temporaire). Ce badge est ensuite présenté à chaque requête pour prouver que l'utilisateur est bien connecté.

- Le mot de passe n'est jamais stocké en clair — il est "haché" (transformé en code illisible).
- Le token expire automatiquement pour forcer une reconnexion périodique (sécurité).
- Un token de rafraîchissement permet de renouveler l'accès sans se reconnecter à chaque fois.

Fichiers concernés : `app/routers/auth.py`, `app/core/security.py`, `app/services/auth_service.py`

---

## 3. Gestion des Comptes & Rôles (Admin)

**Ce que ça fait :** Seul l'administrateur peut créer des comptes. Il crée un compte médecin ou secrétaire, et le système génère automatiquement un mot de passe provisoire. La secrétaire est liée à un médecin précis — toutes ses actions sont attribuées à ce médecin.

Il y a 3 rôles :
- **Admin** : gère les comptes, peut tout faire.
- **Médecin** : crée des patients, lance des diagnostics.
- **Secrétaire** : travaille au nom du médecin auquel elle est rattachée.

Fichiers concernés : `app/routers/admin.py`, `app/models/user.py`

---

## 4. Gestion des Données Patients

**Ce que ça fait :** Le médecin (ou la secrétaire) peut créer une fiche patient, la consulter, la modifier ou la supprimer. Chaque patient est lié à son médecin. L'historique de tous les diagnostics d'un patient est conservé et consultable à tout moment.

Fichiers concernés : `app/routers/patients.py`, `app/models/patient.py`

---

## 5. Moteur de Diagnostic (Système Expert)

**Ce que ça fait :** C'est le cœur du projet. Le médecin remplit un formulaire médical complet (tension artérielle, analyses de sang, antécédents, etc.) et le système calcule automatiquement :

- Le **DFG** (Débit de Filtration Glomérulaire) — mesure la fonction rénale — via la formule CKD-EPI.
- Le **niveau de risque cardiovasculaire** du patient (Très élevé, Élevé, Modéré...).
- Des **recommandations médicales** personnalisées (ex : "Éviter les bêta-bloquants en cas d'asthme").

Le résultat du diagnostic est sauvegardé dans la base de données et lié au dossier patient.

Fichiers concernés : `app/routers/diagnostics.py`, `app/utils/conversions.py`

---

## 6. Génération du Rapport Médical (PDF) — Spécifique PC

**Ce que ça fait :** Une fois le diagnostic terminé, le médecin peut générer un rapport médical en PDF. Ce document contient les informations du patient, le bilan biologique, le niveau de risque et les recommandations. Il est prêt à être imprimé ou archivé.

Cette fonctionnalité est réservée à la version PC (pas mobile) car elle implique l'impression.

Fichiers concernés : `app/routers/pc/reports.py`, `app/services/pc/pdf_service.py`

---

## 7. Moteur de Synchronisation (à venir)

**Ce que ça fait :** L'application fonctionne aussi hors ligne (sans internet). Les données sont d'abord enregistrées localement sur l'appareil. Quand une connexion est disponible, les données sont automatiquement envoyées au serveur central (PostgreSQL) pour être sauvegardées de façon permanente et partagées.

- Détection automatique de la connexion réseau.
- Envoi groupé des nouveaux cas validés.
- Réception des mises à jour du modèle IA depuis le serveur.

Route prévue : `POST /sync/upload`
