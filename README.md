
# README - Connected Vehicle FOTA Simulation

## Présentation

Ce projet est une démonstration complète d'une plateforme de véhicule connecté avec :
- Simulation urbaine 3D (Three.js)
- Tableau de bord conducteur (dashboard)
- Tableau de bord administrateur (gestion flotte, FOTA, features on-demand, sécurité)
- API Flask (Python) pour la gestion des données, FOTA, maintenance, sécurité, etc.
- Données persistantes en JSON (télémétrie, features, logs)

## Lancement rapide

### 1. Installer les dépendances Python

```bash
pip install -r requirements.txt
```

### 2. Lancer le serveur Flask

```bash
python app.py
```

Le serveur démarre sur http://localhost:5001

### 3. Accéder aux interfaces

- **Simulation 3D + Contrôle véhicule** : [http://localhost:5001/](http://localhost:5001/)
- **Dashboard Conducteur** : [http://localhost:5001/driver](http://localhost:5001/driver)
- **Dashboard Admin** : [http://localhost:5001/admin](http://localhost:5001/admin)

## Fonctionnalités principales

- **FOTA** : Simulation de mises à jour firmware, rollback, historique
- **Features on-demand** : Activation/désactivation de fonctionnalités à la demande (abonnement ou achat)
- **Maintenance prédictive** : Alertes, suivi télémétrie, planification
- **Sécurité** : Logs, incidents, audit, vérification Secure Boot
- **Visualisation** : Simulation urbaine 3D, widgets, graphiques, alertes, checklist

## Structure des fichiers

- `app.py` : Backend Flask/API
- `templates/` : Frontend HTML (index.html, driver.html, admin.html)
- `features_db.json` : Base de données des fonctionnalités
- `vehicle_telemetry.json` : Télémétrie véhicule
- `security_logs.json` : Logs sécurité, FOTA, incidents
- `vehicle.py` : Classe véhicule/ECU (simulation)
- `requirements.txt` : Dépendances Python

## Données de test
- Les fichiers JSON sont pré-remplis pour la démo (features, télémétrie, logs, incidents, historique FOTA).

## Conseils
- Pour une démo fluide, ouvrir plusieurs onglets (conducteur/admin/simulation).
- Les actions (FOTA, features, incidents) sont simulées et visibles en temps réel sur les dashboards.

---

Projet prêt à l'emploi pour hackathon, soutenance ou démo technique.
