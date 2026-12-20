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
