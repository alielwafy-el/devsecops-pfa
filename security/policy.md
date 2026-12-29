# Politique de sécurité du pipeline

| Contrôle | Outil | Bloque le pipeline si… | Sinon |
|---|---|---|---|
| Secrets | Gitleaks | au moins 1 secret détecté | - |
| SAST | Semgrep | au moins 1 alerte de niveau bloquant | Rapport SARIF publié |
| SCA | Trivy | CVE HIGH ou CRITICAL avec un correctif disponible | LOW/MEDIUM : rapport seulement |

## Règles
- Un secret détecté doit être révoqué, pas seulement supprimé du code.
- Une CVE sans correctif disponible (`--ignore-unfixed`) n'est pas bloquante,
  mais doit être suivie.
- Un faux positif est documenté dans ce fichier (outil, règle, justification,
  date, auteur) avant d'être ignoré.

## Étape 3 – Image et infrastructure
| Contrôle | Outil | Bloque le pipeline si… |
|---|---|---|
| Dockerfile | Hadolint | au moins 1 écart aux bonnes pratiques |
| IaC (Dockerfile, workflows) | Checkov | au moins 1 contrôle en échec |
| Image | Trivy image | CVE HIGH ou CRITICAL avec correctif disponible |
| Publication | Cosign | l'image n'est publiée que signée ; signature vérifiée après publication |

Chaque image publiée est accompagnée de son SBOM (format CycloneDX),
attaché à l'image sous forme d'attestation signée.

## Étape 4 – Déploiement et tests dynamiques (DAST)
| Contrôle | Outil | Bloque le pipeline si… |
|---|---|---|
| Déploiement | Cosign verify | la signature de l'image est absente ou ne provient pas du pipeline de ce dépôt |
| DAST | OWASP ZAP (baseline) | au moins 1 alerte de niveau Medium ou High sur le staging |

## Règles de déploiement
- Le staging déploie uniquement une image désignée par son empreinte (digest),
  jamais une image reconstruite ni un tag modifiable.
- La signature est vérifiée avant chaque déploiement ; une image non signée est refusée.
- Le mot de passe de la base du staging est généré au hasard à chaque déploiement
  et masqué dans les journaux ; aucun secret n'est stocké dans le dépôt.
- Les alertes ZAP Low et Informational sont suivies dans le rapport, sans bloquer.

## Exceptions documentées
| Date | Outil | Règle | Périmètre | Justification |
|---|---|---|---|---|
| 2026-12-29 | Flask-WTF (CSRF) | Protection CSRF | `POST /api/notes` | API JSON sans cookie ni session : l'attaque CSRF repose sur les cookies envoyés automatiquement par le navigateur, elle ne s'applique pas. Le formulaire web reste protégé. |
