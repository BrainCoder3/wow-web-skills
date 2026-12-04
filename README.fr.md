# wow-web-skills

> Construis des sites Next.js qui **ne ressemblent pas à du vibe coding** : design distinctif, architecture propre, sécurité sérieuse, le tout vérifié par des agents qui ouvrent le vrai site, cliquent partout et l'attaquent.

Les outils d'IA convergent vers le même look (dégradé indigo-violet, Inter, hero centré, trois cartes identiques, fondus partout, texte marketing creux). Un visiteur juge un site en ~50 ms : cette uniformité coûte la confiance avant même la première phrase lue. Ce plugin fait **décider d'une direction artistique d'abord**, écrire du vrai contenu, construire avec une architecture et une sécurité de niveau senior, puis **prouver le résultat dans un navigateur** avant de dire « c'est fini ».

## Contenu
| Skill | Rôle |
|-------|------|
| `wow-build` | Le chef d'orchestre. Pas de brief ? il le demande. Direction artistique + plan, vagues de construction avec des agents, essaim de vérification, boucle de correction et de polish. |
| `wow-design` | Le guide « wow » : 14 signes de site généré par IA à éviter, archétypes, tokens OKLCH, paires de polices, mouvement, copy, détails UX, checklist de livraison. |
| `wow-nextjs` | Architecture : dossiers par fonctionnalité, Server Components par défaut, frontières typées, états d'erreur/chargement dessinés, SEO, budgets. |
| `wow-security` | Le cheat sheet OWASP Next.js appliqué : chaque point d'entrée serveur est public, couche d'accès aux données, CSP stricte, cookies sûrs, entrées validées, tests par attaque directe. |
| `wow-verify` | Scanner statique (50 règles, score), passe navigateur réelle (4 tailles, axe, focus, mouvement réduit, captures), grille de critique « humain/wow », matrice d'interactions, playbook red team. |

8 agents : directeur artistique, rédacteur, implémenteur, relecteur sécurité, critique design, QA navigateur, red team, audit accessibilité/performance.

## Installation
```text
/plugin marketplace add BrainCoder3/wow-web-skills
/plugin install wow-web@wow-web-skills
```
Puis demande : *« Utilise wow-build pour faire un site pour ... »*. Sans brief, il te le demande. Pour la vérification : Node 20+ et un outil navigateur (Claude in Chrome / navigateur intégré) ou Playwright :
```bash
npm i -D playwright @axe-core/playwright
npx playwright install chromium   # ou WOW_BROWSER_CHANNEL=chrome pour utiliser Chrome installé
```
Scanner seul (Python 3.9+, stdlib) : `python skills/wow-verify/scripts/scan.py <projet-next> --fail-on MEDIUM`

## Limites honnêtes
- Un scanner détecte des *signes*, pas le goût : le critique a besoin d'un vrai navigateur ou de captures, sinon il dit ce qu'il n'a pas pu vérifier.
- Aucun outil ne garantit « zéro faille » : les rapports listent ce qui a été vérifié, corrigé et ce qui reste.
- Les règles de design reflètent le consensus 2026 (voir `skills/wow-design/references/sources.md`) ; le goût reste en partie subjectif.
- Backend Django REST Framework ? Voir [`drf-secure-skills`](https://github.com/BrainCoder3/drf-secure-skills).

Licence MIT.
