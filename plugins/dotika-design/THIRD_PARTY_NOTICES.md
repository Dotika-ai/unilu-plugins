# Third-party skills bundled in dotika-design

Copied unmodified on 2026-11-25. To update, copy the folders again from the same sources.

| Folder(s) | Source | Commit | License |
|---|---|---|---|
| `skills/animate`, `animate-expo`, `animation-performance`, `animation-vocabulary`, `apple-design`, `ask-emil`, `ask-sonner`, `break-ui`, `choreograph`, `emil-design-eng`, `find-animation-opportunities`, `gestures`, `improve-animations`, `learn-taste`, `mobile-native`, `pick-ui-library`, `prototype`, `remove-animations`, `review-animations`, `write-swift` | https://github.com/emilkowalski/skills (Emil Kowalski) | 64eb3de | MIT — `licenses/emilkowalski-skills-MIT.txt` |
| `skills/impeccable`, `agents/impeccable-*.md` | https://github.com/pbakaus/impeccable, folder `plugin/` (Paul Bakaus) | b49177d (plugin 4.10.0) | Apache-2.0 — `licenses/impeccable-Apache-2.0.txt`, `licenses/impeccable-NOTICE.md` |
| `skills/remotion-best-practices` | https://github.com/remotion-dev/claude-code-plugin (Remotion) | f96c742 | MIT, as declared in that plugin's manifest |

Not copied from Impeccable: its `hooks/hooks.json` (it runs the Impeccable engine on every session start, every Edit/Write and every turn end). The `impeccable` skill works without it; install the official Impeccable plugin instead if you want those hooks. The Impeccable engine binary is not bundled either: the skill's `scripts/impeccable` launcher fetches it on first use and checks it against `engine-checksums.txt`.

`skills/extract-design-system` is original to this plugin.
