# Preview and publishing pitfalls (each one happened on a real extraction)

| Symptom | Cause | Fix |
|---|---|---|
| Every component card says "Previews can't run: components/bundle.js is missing" | The type needs a bundle script even when the system has no JS components | Write `components/bundle.js`: line 1 `/* @ds-bundle: {"format":4,"namespace":"<Ns>","components":[]} */`, line 2 `window.<Ns> = {};` |
| Previews render as unstyled HTML (native buttons, serif text) | `@import url(https://cdn.jsdelivr.net/.../bootstrap.min.css)` in bundle.css: the preview frame does not load external stylesheets | Inline the framework rules: copy `assets/bootstrap5-preview.css` at the top of `components/bundle.css`, then the project overrides |
| Flags or icon fonts missing | Same: `flag-icons`, Font Awesome (Pro is licensed anyway) do not load | Replace with text (EN/FR/DE) or neutral Unicode glyphs; name the real classes in the README |
| Emoji in a preview look like "AI decoration" and render differently per OS | Emoji used as icon stand-ins | Use plain glyphs: › ‹ » ✓ ✕ ✎ ⓘ ↻ ↺ ⌕ ▦ ⌂ ◎ ⇥ ⇪ |
| A right-aligned button is cut off in a flex row | Long text sibling without `min-width:0`; button allowed to shrink | Text block `style="min-width:0"`, action `style="flex-shrink:0"` + `ms-2` |
| Bullets appear before list-group items | The subset lacked `list-style:none` on `.list-group` (`ul` default) | Keep `list-style:none` on `.list-group`, `.nav`, `.pagination`, `.breadcrumb` |
| Small badges stretched to the full height of a title row | Badge container is a stretched flex child | `align-items-start` on the badge container |
| A card looks blank on first scroll | Previews load lazily | Wait 2–3 s after scrolling before judging; re-screenshot |
| Publish refused with a conflict right after the first publish | The page saved `design-system.json` on load (generated keys) | Re-send the same call with `base_version` = the `live` version named in the error; you did not change that file, nothing is lost |
| The working copy vanished the next day | Files were in the session scratchpad, wiped overnight | Keep the working folder in `~/design-systems/<slug>/`; if lost, read the files back from the artifact (`read_file` with `paths`) |
| Logo "image" is 129 bytes | Git LFS pointer, real file not checked out | Do not upload it; offer `git lfs pull` (asks first), list it under "Non repris" |
| A Bootstrap 5 class has no effect in the real app | Bootstrap 3/4 name (`badge-pill`, `btn-block`, `text-left`, `btn-group-toggle`, `ml-*`, `form-group`…) | Report it under Incohérences; do not "fix" it in the preview silently |
| A class is used but defined nowhere (`text-orange`) | Copied from another project or a removed stylesheet | Report it; render it as the app really does (no style) |
| Two values for "primary" | Partial override (only `.bg-primary` redefined) | Two tokens, usage notes say which classes use which; README explains |
| Preview modals cover the whole card or escape it | `position:fixed` from real modal CSS | Render modals statically: a dark wrapper `background:rgba(0,0,0,.7)` + `.modal-content` with `max-width` |
| Buttons and fields are rounded although the app is square | `assets/bootstrap5-preview.css` carries Bootstrap's default radii | After it, add the project's override, e.g. `:root{--bs-border-radius:0;--bs-border-radius-sm:0;--bs-border-radius-lg:0}` and `.btn,.form-control,.form-select,.alert,.badge,.card,.list-group,.modal-content,.page-link,.input-group-text{border-radius:0!important}` |

Before publishing, run the checks of SKILL.md step 6 (emoji in previews, `http` in `bundle.css`, `bundle.js` present).
