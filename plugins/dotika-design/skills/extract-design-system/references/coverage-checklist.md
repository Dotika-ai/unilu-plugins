# Coverage checklist — what a front end hides

Go through every family. For each, either list the component(s) that cover it or write "hors périmètre: <raison>" (or "absent").

## Structure
- Layout(s): header (logo, identity of the signed-in user, sign-out, admin/impersonation switches), maintenance or global banners, page heading, footer, background images.
- Partials and helpers: breadcrumbs, shared footers, help blocks (Razor `@helper` in `App_Code`, `_Partial.cshtml`, view components, template partials).
- Containers and grids per screen type (centred narrow column for entry screens, sidebar + content for wizards, card grids for dashboards).

## Navigation
- Language switcher, entry choice tiles, menus, tabs, breadcrumbs, pagination, step trackers (wizard progress), back/next bars, links styled as buttons.
- Lists of things to choose (programmes, courses, documents) with their per-row states (open, closed, already done, selected).

## Forms
- Text field anatomy: label, mandatory marker (where and what colour), placeholder, help text, validation message, read-only state, server-side error.
- Selects (native and enhanced: Slim Select, Tom Select, Choices), multi-selects with search.
- Radio and checkbox groups, segmented toggles (`btn-check`), switches, agreement checkboxes inside messages.
- Input groups (help button with popover, delete button, prefix icon), date pickers, file inputs, drop zones, image croppers.
- Form summary / review screens (label–value rows), confirmation before submit, reset.

## Feedback
- Alerts by severity and their uses (maintenance, timeout, generic error with an error id, info messages configured by admins).
- Callouts (payment states), deadline notices, toasts, empty states, loading (spinners, skeletons, full-screen overlay), success messages.
- Status badges for domain workflows: enumerate EVERY state the code renders and map each to its colour.
- Modals and dialogs: confirm, info, detail views, editors (cropper), their header colours and footer buttons.

## Data display
- Cards (with headers, actions, footers, nested cards), list groups, tables (and their empty row), detail sheets with tabs, calendars, counters/quotas, carousels, document thumbnails (PDF and image), legends, typed badges (session types, document categories).

## Content
- Real labels: translation files (`.resx`, i18n `.ts`/`.json`), in the user's language; address form (vous/tu); button verbs; date and time formats; time-zone mentions; currency format.

## Visual foundations
- Framework version and compile-time options (e.g. `$enable-rounded: false`), overridden variables, overridden classes.
- Colours: brand, semantic, neutrals, domain state colours, colours inside third-party libs left at their defaults.
- Typography: font stack, heading scale actually used, weights, small text.
- Spacing, radius (and exceptions), shadows, opacities (backdrops, disabled, cancelled), z-index layers.
- Icon set, styles used (light, regular, solid, duotone, sharp), sizes, the 20 most used icons.
- Images: logos, favicons, illustrations, backgrounds, and whether each is really in the working copy (Git LFS).

## Inconsistencies to hunt
- Legacy framework class names; classes defined nowhere; inline styles overriding the theme.
- Two components doing the same job differently (e.g. two toggle styles); two values for the same role (two blues).
- Contrast below 4.5:1 for text (3:1 for large text and UI borders): state colours with white text, light headings on white.
- States that are hard to tell apart (selected vs unselected only by a slightly darker grey).
