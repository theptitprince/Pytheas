---
name: github-resultat-seulement
description: "GitHub gets only the result (what builds/uses the thing), never generators, tests or working docs; same presentation as Pytheas (08/11)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: acae354c-d75c-4b32-8fd1-4f15ac00bb9f
  modified: 2026-11-08T10:13:41.753Z
---

On GitHub, push only the result: what lets someone build or use the thing. Never generator scripts, tests or working documents (ETDEL, 08/11/2026, about Gnomon: « On ne pousse que le résultat sur github, pas les générateurs de truc ou les tests de bidule »).

**Why:** the repos are his showcase; tooling and working notes stay on disk.

**How to apply:** tools and tests go in an ignored folder (`outils/`, `tests/` in `.gitignore`), working docs in `.git/info/exclude`. Copy the Pytheas presentation: README.md in French (fait foi) plus README.en.md, header comment, centred title and tagline, shields badges (licence « à définir », statut), NOTE box, sommaire, Marques citées, Licence, Références, footer « *<Nom> — ETDEL 2026 — licence à définir* »; `.gitattributes` and `.gitignore` with the ETDEL header; impersonal text (no « tu », « je »), no links to unpublished files; commit message « <Nom>, travail en cours — … » without tool attribution. See [[pytheas-commits-sans-outil]].
