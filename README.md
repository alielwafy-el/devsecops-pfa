# DevSecOps PFA – Chaîne CI/CD sécurisée

Projet de fin d'année – EMSI, 5CIR – 2026-2027
Auteur : Ali El Wafy

## Objectif
Mettre en place une chaîne CI/CD qui détecte automatiquement les vulnérabilités,
bloque les livraisons non conformes et se protège elle-même.

## Structure
- `app/` : application Flask de démonstration
- `tests/` : tests unitaires
- `.github/workflows/` : pipeline CI/CD (GitHub Actions)
- `security/` : politique de sécurité, seuils, exceptions
- `docs/` : cahier des charges, état de l'art, schémas
