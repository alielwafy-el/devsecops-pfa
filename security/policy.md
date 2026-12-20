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
