# Plugins Dotika · AI Dev Factory Uni.lu

Marketplace des plugins Claude fournis par Dotika pour l'AI Dev Factory (Université du Luxembourg × Dotika).
Tous les plugins Dotika sont préfixés `dotika-` ; le préfixe `unilu-` est réservé aux plugins de l'Université.

| Plugin | Version | Rôle |
|---|---|---|
| `dotika-ai-dev-factory-spec` | 1.5.0 | Phase Spec : `/elicitation`, `/opportunity-mapping` (existant) ; `/scope-map`, `/scope-challenge`, `/prd-draft`, `/diagram` (nouvelle application) ; agent `prd-griller` |
| `dotika-design` | 0.3.0 | Phase Design : `/extract-design-system`, Impeccable, `art-direction`, `landing-page`, `mobile-prototype`, `3d-scene`, skills d'Emil Kowalski, Remotion |

## Installer

Dans Claude (organisation) : Organization settings > Plugins, ajouter `Dotika-ai/unilu-plugins`.

Dans Claude Code :

```
/plugin marketplace add Dotika-ai/unilu-plugins
/plugin install dotika-ai-dev-factory-spec@dotika
/plugin install dotika-design@dotika
```

## Mettre à jour

Incrémenter `version` dans `plugins/<plugin>/.claude-plugin/plugin.json` et dans `.claude-plugin/marketplace.json`, puis pousser sur `main`.
