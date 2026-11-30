# Blanc International — newsroom guide

Digital newspaper at https://blancinternational.co, published by GUARDIANA GROUP S.A.S. (NIT 902.119.954-6), Cartagena de Indias. Everything is written in **Spanish** (Colombia).

## Editorial line (mandatory)

- **Neither right nor left**: about things done well, logic, heart and people doing the right thing. Criticise every government and every party with the same yardstick. If a story hits one side, look for the other side's cases too.
- **Data before opinion.** Every figure carries a source, linked in `sources`. Nothing from memory: everything checked online on the day.
- **Colombia first**: politics, public money, corruption (past and present), what the money could have been used for, privileges, the budget, the earthquake and the reconstruction, the economy, banking, sport. Then the world: politics, economy and markets, technology, science and breakthroughs, curiosities, culture.
- **Presumption of innocence**: always distinguish conviction / fiscal ruling / trial / investigation / allegation. Use «presunto» when appropriate. Never call someone a thief or a criminal without a conviction.
- **Right of reply**: in stories about specific people or entities, include what they said (`reply` field or a `> [!respuesta]` box).
- **Copyright**: never copy paragraphs from other outlets. Rewrite everything in your own words. At most one short quote (< 15 words) per source.
- Gripping but truthful style: clear headline with the key figure, `dek` with the 2–3 most powerful facts, «¿Sabías que…?» or «Para dimensionarlo» boxes that translate figures into everyday things (homes, hospitals, minimum wages, pesos per Colombian). End with a question that invites people to comment.

## Article format

File `content/articles/<slug>.md`:

```markdown
---
title: "Headline with the key figure"
slug: slug-in-lowercase-with-hyphens
section: colombia            # colombia | politica | mundo | economia | deportes | tecnologia | ciencia | curiosidades | cultura
also: [politica]             # other sections where it appears (optional)
kicker: "Topic label"
date: 2026-12-01T06:50:00-05:00   # Bogotá time, ISO
dek: "Subheadline of 1–2 sentences with the strongest facts."
description: "SEO description, max ~300 characters."
cover: {number: "$54.589 M", unit: "short text", tone: red}   # tone: red | blue | gold | green
facts:                        # 2–4 key figures (optional)
  - {n: "776.119", u: "personas", l: "explanation and source"}
sources:
  - {name: "Outlet — headline", url: "https://..."}
reply: "Optional: the version given by the person or entity mentioned."
---

Body in Markdown. Use ## subheadings, tables and boxes:
> [!dato] **Para dimensionarlo.** …
> [!pregunta] Open questions…
> [!respuesta] What the other side says…
```

`featured: true` puts the article as the main cover story (only one at a time: remove it from the previous one).

## Verified reference data (update if it changes)

- 2026 minimum wage: $1.750.905 (+ transport allowance = $2.000.000). 2026 VIP ceiling: $157.581.450.
- Congress: ≈ $55,1 million/month (special bonus in force following the Council of State suspension of Decree 030, 16 Jul 2026). UTL: up to 50 minimum wages/month.
- 2027 budget: $634,9 billion (approved 20 Oct 2026): operating costs $396 bn, debt $144 bn, investment $94,8 bn.
- Estimated corruption (Contraloría): ~$50 billion/year (estimate, not a measurement).
- 10 Aug 2026 earthquake: magnitude 7.4, 331 dead, 776.119 affected (RUD, 3 Nov).

## Data and specials

- `data/casos.json`: memoria del saqueo (`/colombia/memoria/`). Add cases with sources and real status.
- `data/sabias.json`: «¿Sabías que…?» cards. Each one with source and URL. The text continues the question: «…?».
- `data/feeds.json`: RSS sources for the minute by minute (headline + outlet + link only).

## Publishing

1. `pip install jinja2 markdown pyyaml pillow` if missing, and `python3 scripts/build.py` to check that it builds without errors.
2. Commit in Spanish and `git push` to `main`. GitHub Actions publishes in 1–2 minutes and regenerates `sitemap.xml` and `news-sitemap.xml` (Google reads them on its own).
3. Do not touch `config.json` (Supabase keys and settings) or the domain's DNS.
