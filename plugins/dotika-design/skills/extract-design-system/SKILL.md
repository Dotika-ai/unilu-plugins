---
name: extract-design-system
description: Extracts a complete design system from a codebase (tokens, every UI component with a live preview and guidelines, assets, inconsistencies) and publishes it as a Design System artifact. Use when someone says "extrais le design system", "fais le design system de cette app", "design system à partir du code", "charte graphique de l'app", "inventaire UI", "tokens de l'app", "brand book", "extract the design system", "document the UI of this codebase", or runs /dotika-design:extract-design-system, optionally with the part of the app to cover (e.g. "le portail d'admission"). Built for University of Luxembourg codebases (ASP.NET MVC/Razor, Bootstrap 5, SCSS, Lit web components, webpack) but works on any web front end.
---

# Extract a design system from a codebase

You turn the front end of a codebase into a **Design System artifact**: tokens, a brand book README, one card per UI component (live preview + guidelines), assets, and a list of what the code does inconsistently.

The bar is **completeness**. A first attempt on the admission portal read the SCSS and the Razor views only, and missed half the UI: the Lit web components behind the follow-up page, the document upload, the course selection, per-page stylesheets, dialogs, every workflow state. The user had to ask twice for "the missing components". Do not repeat that: the inventory below is mandatory, and you do not stop until every view, template and custom element in scope is accounted for.

Speak to the user in their language (French if they write in French). Write the design system content in that language too.

## 0. Scope, target and working folder

1. **Scope.** Find the part of the app to cover. If the user named it ("l'admission"), locate its roots: views folder, script folder, shared folders it imports, layout, helpers. In a multi-area app (e.g. `Areas/Public`, `Areas/Suivi`, `Areas/Student`) cover one area per system unless asked otherwise. If the scope is unclear, ask one question, listing the areas you found.
2. **Working folder.** Use a durable folder outside the repository: `~/design-systems/<system-slug>/` (the session scratchpad can be wiped overnight; the repository is the client's and must stay untouched). All files go under `<folder>/project/`. Keep `<folder>/inventory.md` and `<folder>/coverage.md` there too.
3. **Target.** Call the artifacts `guide` with `intent: "other"`, take the **Design System** type from its list, and `create_from_type` with its slug and a title ("Design system — <app>"). Read the type's instructions in the result, then `describe_type` for `artifact-type/reference/format.md`, `cover.md` and `from-code.md`. Those rules (file shapes, token grammar, index written last) apply on top of this skill. If the user names an existing system, revise it instead (section 9).

## 1. Inventory (mandatory, before writing anything)

Run the inventory script, restricted to the scope with `--area` (path fragments, case-insensitive; repeat the flag; include the shared folders the area imports):

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/skills/extract-design-system/scripts/inventory.py" <repo> \
  --area areas/public --area scripts/areas/public --area scripts/areas/shared/admission --area app_code/public \
  --out ~/design-systems/<slug>/inventory-raw.md
```

The `--area` fragments are the area's own folders plus the shared folders that hold *its* features (here `scripts/areas/shared/admission`). Do not pass a whole shared library (`scripts/areas/shared`): the script follows custom elements into it by itself, so only the shared components the area really uses come in. If `CLAUDE_PLUGIN_ROOT` is not set, the script sits next to this file in `scripts/`.

Read the whole report (a few hundred lines). It gives: UI dependencies; the views and script templates reached, including those **reached by following custom elements** across the repo (`via <tag>`); every custom element with its definition (or "literal found in…" when it is registered through a variable, or "not found"); the stylesheets the area really loads, **traced from built `dist/` files back to their sources** through the webpack/vite entries and `@import`s; their variables (every definition) and colours; per-file style and script references; class usage; classes defined nowhere (legacy framework names = bugs to report); icons; assets (with **Git LFS pointers** flagged); translation files.

Then sweep by hand, using `references/coverage-checklist.md`. Read, do not skim:
- the layout(s) and every partial/helper they include (header, footer, banners, breadcrumbs from helpers such as `App_Code`);
- **every view** in the list, and every stylesheet a view loads on its own (`Styles.Render`, `@section HeadScripts`, `<link>`), not only the global bundle;
- **every custom element** in the table, following the chain (a page element renders boxes, which render state views, toggles, dialogs, counters). The shared component library (`lit-button`, `lit-select`, `lit-pagination`, `lit-toggle-button-group`, carousels, dialogs…) defines how those look: read its render methods;
- third-party UI libraries with their own look (step trackers, select boxes, croppers, carousels, date pickers, toasts): note which classes and default colours they bring;
- the translation files, for real labels in the user's language (never invent "Lorem ipsum" or English placeholders when the French string exists);
- state enumerations (workflow statuses, upload states, empty, loading, error, disabled, read-only).

Write `inventory.md`: (a) screens in scope → the UI patterns each one uses; (b) the component list, each with its source files; (c) the token sources; (d) assets; (e) inconsistencies spotted. Group near-identical patterns into one component with variants (e.g. thirty workflow-state views → one StatusBadge with a state table, plus the few states that add an action); split patterns that look or behave differently. Tell the user in two lines how many screens, components and tokens you found, then build **all** of them: do not ask which to include, and do not ship a first subset "to see".

**Volume.** An area easily has 30–60 components. Write each component's files to disk as soon as it is done (never hold them in the conversation), tick it in `inventory.md`, and for more than ~25 components hand screen families (e.g. "follow-up", "documents", "course selection") to subagents in parallel: each gets the inventory lines of its family, the token names, `bundle.css` conventions and `references/preview-pitfalls.md`, and writes its folders under `project/components/`. You review their output before publishing.

## 2. Tokens (`project/tokens.json`)

- Exact values from the code. Shape and grammar: the type's `format.md` (lists, not name-to-value maps; hex or rgb(); no `var()`, no named colours).
- Separate **project overrides** from **framework defaults**, and say in the usage note which classes actually use which value. Real example: the portal overrode `.bg-primary` to `#067ebb` while buttons and links kept Bootstrap's `#0d6efd` — two blues coexist; both are tokens, and the README says so.
- Framework or library defaults you cannot read (no `node_modules`): fetch only that library into the working folder, never into the repo: `cd ~/design-systems/<slug> && npm pack <lib>@<version> && tar xzf <lib>-<version>.tgz` (no install scripts run), then read its variables. Without network, use the documented default and mark the usage note "valeur par défaut de <lib> <version>, non vérifiée".
- Include the families the code really has: colours (brand, semantic, neutrals, state colours of domain objects), type (the real font stack; framework scale actually used by headings, labels, help text), spacing (framework spacer steps used + project-specific lengths), radius (including "everything is square" when rounding is disabled, and the exceptions), shadows, opacities, component sizes that matter (e.g. document thumbnail 210×297).
- `meta`: source repo, commit (`git rev-parse --short HEAD`), the paths read, date.

## 3. Components (`project/components/<Name>/README.md` + `preview.html`)

One folder per component of the inventory. PascalCase names.

**README** (first sentence = summary): what it is and where it appears (screen + source file), anatomy, variants and states in a table when there are several, the exact classes/elements to use, real labels, rules (when to use which variant), and the inconsistencies of that component. Name tokens, not hex values, where a token exists.

**Preview**: a static rendition of the real markup, line 1 `<!-- @dsCard group="<screen or family>" height=<px> -->`, then one root element. Show every meaningful state side by side (normal, active, disabled, error, empty, loading…). Follow `references/preview-pitfalls.md` — every item in it broke a real preview. The essentials:
- `components/bundle.css` must contain the framework CSS itself: external stylesheets do not load in the preview frame. For Bootstrap 5 start from `assets/bootstrap5-preview.css` (copy it first), then add the project's overrides and project classes after it.
- `components/bundle.js` must exist even with no JS components, or no preview runs: one line header `/* @ds-bundle: {"format":4,"namespace":"<Ns>","components":[]} */` then `window.<Ns> = {};`.
- No emoji, no icon fonts you cannot load (Font Awesome Pro): neutral Unicode glyphs (› ‹ ✓ ✕ ✎ ⓘ ↻ ⌕) and a README line naming the real icon classes.
- Real labels from the translation files.

## 4. README (`project/README.md`) — the brand book

Sections: what the system covers (app, area, commit); principles (the framework and how it is configured); colours (which token for what, including coexisting values); typography; spacing and grid (container, column patterns per screen type); iconography (library, styles, key icons); components (by group, and the **user journey**: which components each step of the main flow uses); content and tone (address form, button verbs, languages); **Incohérences** (everything odd the code does: dead classes from an older framework version, classes defined nowhere, contrast failures, duplicated patterns that diverge, inline styles fighting the theme); **Non repris** (what you could not bring in, and why: Git LFS assets, licensed fonts/icons, library defaults unverified, areas out of scope).

## 5. Assets and cover

- Copy real logos, favicons and images. A file of ~130 bytes starting with `version https://git-lfs` is a **Git LFS pointer**: say so, offer `git lfs pull` (it changes the working copy: ask first), never upload the pointer.
- Images go up with `upload_asset` and are recorded in the index's `assetGroups`; a `README.md` per asset group says where each is used.
- Write the cover last (`components/Cover/preview.html`, rules in the type's `cover.md`), from the system's real palette and shapes.

## 6. Coverage check (before publishing)

Write `coverage.md`: every view, template file and custom element from the inventory → the component(s) or token(s) that cover it, or "hors périmètre: <raison>". Anything unmapped is a missing component: add it now. Then check the previews on disk: no emoji (`python3 -c "import re,sys,glob;[print(f) for f in glob.glob('project/components/*/preview.html') if re.search('[\U0001F300-\U0001FAFF\u2600-\u27BF]',open(f,encoding='utf-8').read())]"`), no `http` import in `bundle.css`, `bundle.js` present.

## 7. Publish

One `publish_files` call (mode `patch`, `base_version` = the version the create returned) with every file, `project/design-system.json` **last** in the list, its `lastChange` set (`by`: the user's name from `git config user.name` or their account, `via`: "Claude Code · <repo>@<sha>", `note`). If the call reports a conflict because the page saved meanwhile (it often rewrites the index right after the first load), take the `live` version it names and send the same call again. Later corrections: send only the changed files.

## 8. Verify in the browser (not optional), then report

Open the artifact URL with the browser tool that is signed in to claude.ai (Claude in Chrome by default; the built-in browser only if the user is signed in there). Go through **Overview, Colors, Typography, Spacing, Components and Assets**. Previews load lazily: scroll in steps and wait 2–3 s before judging a blank card. For every component card check: it renders (no "Previews can't run"), framework styles apply, nothing overflows or is clipped, no list bullets or stretched badges, states are distinguishable. Fix in the files, republish only those, look again. Close the tabs you opened.

Then tell the user, in their language: the link; counts (screens, components, tokens); the journey grouping; the inconsistencies found; what was not brought in and why (with the next step, e.g. `git lfs pull` for the logo); where the working folder is.

## 9. Revising an existing system

Read the live index and every file you will change first (`list_files`, then `read_file`; pages save on their own, so never edit an old copy). Change only what was asked or what a re-sync found, keep usage notes and prose added on the page, send only changed files with the index last, and keep the coverage file up to date. A re-sync reruns step 1 on the new commit and lists tokens or components the code no longer has before removing anything.
