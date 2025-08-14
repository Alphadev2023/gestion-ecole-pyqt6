# gestion-ecole-pyqt6
# Gestion École - PyQt6

Une application de gestion scolaire développée avec **PyQt6**, permettant de gérer les élèves, les notes, les absences et les paiements, avec génération de bulletins PDF et visualisation graphique des données.

## Fonctionnalités

- **Gestion des élèves**
  - Ajouter, modifier et supprimer des élèves
  - Informations : Code, Nom, Prénom, Classe, Téléphone parent

- **Gestion des notes**
  - Ajouter et supprimer des notes par élève et matière
  - Génération de bulletins PDF par trimestre et annuel
  - Calcul automatique des moyennes

- **Gestion des absences et paiements**
  - Suivi des absences
  - Enregistrement des paiements
  - Historique consultable

- **Tableau de bord**
  - Visualisation graphique (histogrammes) des élèves par classe, notes moyennes, paiements

- **Export PDF**
  - Bulletins individuels
  - Factures ou relevés de paiement

## Installation

1. Cloner le dépôt :

```bash
git clone https://github.com/ton-utilisateur/gestion-ecole.git
cd gestion-ecole
## Dependance
PyQt6>=6.5
openpyxl>=3.1
reportlab>=4.0
matplotlib>=3.8
