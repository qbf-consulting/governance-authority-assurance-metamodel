---
title: "GitHub Pages Publication Model"
permalink: /docs/github-pages-publication/
parent: Project & Evolution
artifact_type: Publication architecture
normative_status: Informative
nav_order: 7
---
# GitHub Pages Publication Model

{% include gaam-meta.html %}

The GitHub Pages site is a versioned publication surface for both human-readable and machine-readable GAAM artifacts.

## Presentation model

The site uses [Just the Docs](https://just-the-docs.com), a documentation-focused Jekyll theme with built-in search, nested sidebar navigation and breadcrumbs. GAAM adds one small extension point on top of the theme -- `_includes/gaam-meta.html`, which renders `artifact_type`, `normative_status`, `version` and a source link from a page's front matter -- included explicitly from the body of pages that declare that front matter. Everything else (page structure, the single `h1` derived from `title`, navigation, search, breadcrumbs) is owned by the theme; GAAM does not override any of the theme's own layouts or includes. Custom styling lives entirely in `_sass/custom/custom.scss`, the theme's documented extension point for adding rules without ejecting or forking it.

Just the Docs' own bundled templates unconditionally reference several `_includes/*_custom.html` files (`head_custom.html`, `header_custom.html`, `footer_custom.html`, `nav_footer_custom.html`) as customization hooks, and the theme gem does not ship default/empty versions of them -- the build fails with a Liquid "could not locate the included file" error until the site provides them. GAAM's repo provides all four as empty (comment-only) stubs, since none currently need custom content.

The repository root is the Pages source. GitHub Actions builds the complete site into `_site` with GitHub's supported Jekyll build action, mirrors each edition's schemas into its distinct versioned path (`scripts/publish_versioned_schemas.py`; see Canonical identifier publication below), and deploys the resulting Pages artifact.

## Navigation

The [landing page](../index.md) curates six reader journeys: [Start Here](start-here.md), [Understand GAAM](understand-gaam.md), [Specification & Profiles](specification-and-profiles.md), [Implement](implement.md), [Test & Assure](test-and-assure.md) and [Project & Evolution](project-and-evolution.md). See the [documentation architecture](documentation-architecture.md) for authority and evidence boundaries.

The source directories for the specification, profiles, schemas, vocabularies, conformance and threat model are excluded from automatic sidebar navigation through `_config.yml` defaults. Their artifacts remain accessible through reader journeys, search and direct URLs. This presentation choice does not change normative status, source authority or historical permalinks.

## Page-title contract

Every page derives its sole level-one heading from the front-matter `title`, rendered once by the theme's own layout. Markdown bodies begin below that title and MUST NOT declare another level-one heading. Rendered-site validation (`scripts/validate_pages.py`) checks every built page for exactly one `h1`.

## Canonical identifier publication

The frozen `schemas/*.schema.json` files retain v0.9.0 `$id` values. The v0.10.0 files in `v0.10.0/schemas/` carry distinct release `$id` values under `release.json.schemaBase`. After Jekyll build, `scripts/publish_versioned_schemas.py` verifies each edition's exact `$id` and copies thirteen historical schemas to `_site/v0.9.0/schemas/` and sixteen new schemas to `_site/v0.10.0/schemas/`. It does not substitute historical bytes into the new path. The rendered-site verifier checks both sets byte for byte. The old personal-host IDs remain historical identifiers; a sanctioned QBF mirror is an explicit resolver path, not a redefinition of those IDs. Local checks do not prove live hosted resolution or publisher authority.

## Publication guarantees

- The normative specification and supporting guidance render as HTML with stable permalinks.
- Every schema and controlled vocabulary remains available as its original JSON media type.
- Canonical schema identifiers are tested against the generated `_site`.
- Traceability CSV files remain downloadable and receive human-readable table views.
- CI parses every Mermaid block with the pinned Mermaid 11.16.0 runtime before publication.
- CI performs a production-equivalent strict Jekyll build before publication.
- Built-in search indexes every page except those marked `search_exclude`.
- The GFM parser is an explicit dependency, preventing dependency-resolution drift.
- GitHub-hosted workflows use Node 24-compatible first-party action releases without insecure runtime overrides.
- Deployment uses GitHub's official Pages build, artifact and deployment actions with least-privilege permissions.
- Scripts, tests, generated packages, validation internals and local build files are excluded from the public site.

## Information architecture

The six curated journeys are informative entry points. Underlying normative references and evidence remain separate. A reader must not infer that search prominence, navigation placement or a passing build establishes conformance or assurance.

## Authority boundary

Rendering does not alter normative meaning. Where presentation and source differ, the repository source and the artifact-precedence rules govern.

## Publication integrity gates

The Pages build is accepted only when:

- every rendered Markdown page contains exactly one H1 matching its front-matter title;
- required landing pages, stylesheets and the Just the Docs search index are present;
- repository JSON artifacts are copied without semantic transformation;
- every canonical schema `$id` resolves under the versioned `/v0.9.0/schemas/` path; and
- internal documentation links resolve from repository source; and
- every Mermaid block parses successfully using the version pinned in `_config.yml`.

Both workflows run `npm run validate:mermaid` before Jekyll. `scripts/validate_mermaid.mjs` recursively extracts fenced Mermaid blocks, parses them with Mermaid 11.16.0, fails on any syntax error and writes machine-readable evidence to `validation/mermaid-validation.json`. The validation workflow then builds the site, publishes the versioned schema mirror and runs `scripts/validate_pages.py`. The deployment workflow performs the same Mermaid gate, build and mirror sequence before uploading the Pages artifact.

## Implementation-pattern publication boundary

Each pattern uses `index.md` as its canonical published landing page. The corresponding `README.md` remains available in the repository but is excluded from Jekyll. Supporting pattern pages declare `nav_exclude: true`: they remain directly addressable and searchable without creating repetitive top-level sidebar entries.
