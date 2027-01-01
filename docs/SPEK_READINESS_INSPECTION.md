# Inspection stricte d'un profil pour Spek

## Profil officiel Defluens pratique

Les 51 langues couvrent 15 intentions chacune. La commande `semantik-architect defluens-practical-catalog` fournit leurs locales et identifiants exacts. Pour le chinois simplifié et le pendjabi en écriture shahmukhi, utiliser respectivement `zh-hans` et `pa-arab` dans le profil et la clé d’activation.

Le lot de 51 langues comporte 765 cas. Les onze langues autochtones totalisent 102 cas en attente de revue linguistique. Les 40 profils qualifiés disposent d’un plan.

Le lot de 20 langues du 31 décembre 2026 compte 300/300 réalisations candidates et 20/20 plans `PLANNED`. Dans l’installation inspectée, les 20 profils ont renvoyé `profile_not_activated`. Le rapport local se trouve dans `Grammatical-Framework/build/spek-remediation-20/plans-orchestrateur-final/rapport.json`.

Depuis SemantiK Architect, la commande suivante inspecte en lecture seule le RuntimeSet du bokmål dans le répertoire `runtime` installé.

```sh
semantik-runtime-orchestrator inspect-profile --runtime-root runtime --language nb --profile defluens-practical-nb-1
```

## Autres profils Spek

La même commande prend l’identifiant du profil concerné, par exemple la locale `fr` et `agriculture-reference-1`.

Le contrôle vérifie le binding d'activation, l'état RELEASED, les fichiers
normatifs, les SHA256, la présence d'un `grammar.pgf` et l'attestation locale
de conformité. Un fichier source GF n'est pas un `.pgf` compilé.

Le résultat `LOCAL_ARTIFACTS_VERIFIED_EXECUTION_NOT_PROVEN` autorise seulement
une tentative de réalisation. Il **ne prouve pas** la réalisation correcte
du corpus. Sans artefact complet, le statut est `BLOCKED` et le code de
sortie est différent de zéro. Aucun artefact ne peut être publié par cette
commande.
