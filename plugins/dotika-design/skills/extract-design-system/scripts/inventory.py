#!/usr/bin/env python3
"""Inventory of a front-end codebase, to extract a design system without missing anything.

Usage:
    python3 -I inventory.py <repo_root> [--area <path-fragment> ...] [--out <file.md>]

--area restricts the scan to paths containing one of the fragments (case-insensitive, repeatable),
e.g. --area areas/public --area scripts/areas/public --area scripts/areas/shared/admission.
Give the folders of the area itself and the shared folders it imports. Custom elements are then
followed across the WHOLE repo: every element used in the area is looked up wherever it is
defined, its definition file is scanned in turn, and so on until nothing new appears.
Stylesheets, colours and assets are split into "used by the area" and "elsewhere".

Read-only, standard library only. Prints a Markdown report (or writes it to --out).
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

SKIP_ANYWHERE = {".git", "node_modules", "bin", "obj", "dist", ".next", ".nuxt", ".svelte-kit",
                 "bower_components", ".vs", ".idea", "coverage", "__pycache__", ".turbo", ".cache"}
SKIP_AT_ROOT = {"build", "out", "vendor", "wwwroot/lib"}
STYLE_EXT = (".css", ".scss", ".sass", ".less")
VIEW_EXT = (".cshtml", ".razor", ".html", ".htm", ".vue", ".svelte", ".jsx", ".tsx", ".ts", ".js",
            ".mjs", ".aspx", ".ascx", ".master", ".php", ".twig", ".hbs", ".njk", ".erb", ".astro")
SCRIPT_EXT = (".ts", ".js", ".mjs", ".jsx", ".tsx")
ASSET_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".woff", ".woff2", ".ttf",
             ".otf", ".eot", ".pdf", ".mp4")
UI_DEP_HINTS = ("bootstrap", "tailwind", "lit", "react", "vue", "angular", "svelte", "fontawesome",
                "fortawesome", "icons", "flag", "select", "slim", "tom-select", "choices", "chart",
                "datepicker", "flatpickr", "cropper", "progress", "toast", "sweetalert", "material",
                "mui", "antd", "primeng", "kendo", "jquery-ui", "swiper", "carousel", "dropzone",
                "quill", "tinymce", "ckeditor", "editor", "font", "nouislider", "draggable", "sortable",
                "radix", "headless", "shadcn", "chakra", "mantine", "styled", "emotion", "sass")
MAX_FILE = 2_000_000

TAG = r"([a-z][a-z0-9]*-[a-z0-9-]+)"
CLASS_ATTR = re.compile(r'''\bclass(?:Name)?\s*=\s*["'`]([^"'`]{1,800})["'`]''')
CUSTOM_DEF = [
    re.compile(r'''\w*[cC]ustomElement\w*\(\s*["'`]''' + TAG + r'''["'`]'''),   # @customElement, addCustomElement, acmeCustomElement…
    re.compile(r'''\.define\(\s*["'`]''' + TAG + r'''["'`]'''),
    re.compile(r'''(?:tagName|elementName|ElementName|is|tag)\s*[=:]\s*["'`]''' + TAG + r'''["'`]'''),
    re.compile(r'''selector\s*:\s*["']''' + TAG + r'''["']'''),                  # Angular
]
CUSTOM_USE = re.compile(r'<' + TAG + r'[\s>/]')
LIT_CSS = re.compile(r'css`([^`]{0,20000})`')
SCSS_VAR = re.compile(r'^\s*(\$[\w-]+)\s*:\s*([^;]+);', re.M)
CSS_VAR = re.compile(r'(--[\w-]+)\s*:\s*([^;}{]+)[;}]')
COLOR_LIT = re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)')
CLASS_DEF = re.compile(r'\.(-?[_a-zA-Z][\w-]*)')
STYLE_REF = [
    re.compile(r'''Styles\.Render\(\s*(?:LinkHelper\.AppendVersion\()?\s*"([^"]+)"'''),
    re.compile(r'''<link[^>]+href\s*=\s*["']([^"']+\.(?:css|scss))'''),
    re.compile(r'''AppendVersion\(\s*"([^"]+\.css)"'''),
    re.compile(r'''import\s+["']([^"']+\.(?:css|scss|sass|less))["']'''),
]
SCSS_IMPORT = re.compile(r'''@(?:import|use|forward)\s+["']([^"']+)["']''')
SCRIPT_REF = [
    re.compile(r'''Scripts\.Render\(\s*(?:LinkHelper\.AppendVersion\()?\s*"([^"]+)"'''),
    re.compile(r'''AppendVersion\(\s*"([^"]+\.js)"'''),
    re.compile(r'''<script[^>]+src\s*=\s*["']([^"'@]+)'''),
]
WEBPACK_ENTRY = re.compile(r'''["']?([\w.-]+)["']?\s*:\s*\{\s*import\s*:\s*\[?\s*["']([^"']+)["']''')
WEBPACK_ENTRY_SIMPLE = re.compile(r'''["']?([\w.-]+)["']?\s*:\s*["'](\.{1,2}/[^"']+\.(?:s?css|less|ts|js|tsx|jsx))["']''')
ICON_STYLE = re.compile(r'(?:fa|fas|far|fal|fat|fad|fab|fak|fass|fasr|fasl|fast|fasds|fadr|fadl|fadt|fa-(?:solid|regular|light|thin|duotone|sharp|brands|sharp-duotone|kit))')
ICON_NAME = re.compile(r'(?<![\w-])((?:fa|bi|mdi|ti|icon)-[a-z][\w-]*)')
FONT_AWESOME = re.compile(r'^(?:fa|fas|far|fal|fat|fad|fab|fak|fass|fasr|fasl|fast|fasds|fadr|fadl|fadt|fa-[\w-]+)$')
BS5 = re.compile(r'''^(?:
    (?:container|row|col|offset|g|gx|gy|row-cols)(?:-(?:sm|md|lg|xl|xxl|fluid))?(?:-\d+|-auto)?
  | col-form-label(?:-sm|-lg)? | has-validation | justify-items-\w+
  | (?:m|p)[tbsexy]?(?:-(?:sm|md|lg|xl|xxl))?-(?:\d|auto|n\d)
  | (?:d|flex|justify-content|align-items|align-self|align-content|order|float|position|overflow|text|fw|fst|fs|lh|bg|border|rounded|shadow|w|h|mw|mh|vw|vh|gap|row-gap|column-gap|opacity|z|top|bottom|start|end|translate-middle|visually-hidden|link|icon-link|object-fit|user-select|pe|ratio|sticky|fixed|vstack|hstack|vr|clearfix|stretched-link|focus-ring|display|lead|small|mark|initialism|blockquote|list-unstyled|list-inline|img-fluid|img-thumbnail|figure|table|align)(?:-[\w-]+)?
  | (?:btn|alert|badge|card|nav|navbar|dropdown|modal|offcanvas|toast|tooltip|popover|carousel|accordion|breadcrumb|pagination|page|list-group|progress|spinner|placeholder|form|input-group|was-validated|needs-validation|is-valid|is-invalid|valid|invalid|collapse|collapsing|fade|show|active|disabled|tab|close|btn-close|text-bg|link-underline|h\d|display-\d)(?:-[\w-]+)?
)$''', re.X)
BS_LEGACY = re.compile(r'''^(?:badge-pill|badge-(?:primary|secondary|success|danger|warning|info|light|dark)|btn-block|btn-group-toggle|text-left|text-right|float-left|float-right|ml-\d|mr-\d|pl-\d|pr-\d|ml-auto|mr-auto|font-weight-\w+|font-italic|form-group|form-row|form-inline|custom-select|custom-control[\w-]*|custom-file[\w-]*|input-group-(?:append|prepend)|card-deck|card-columns|jumbotron|media(?:-body)?|no-gutters|embed-responsive[\w-]*|sr-only[\w-]*|text-hide|panel(?:-[\w-]+)?|well|label-\w+|col-xs-\d+|hidden-\w+|visible-\w+|pull-(?:left|right)|img-responsive|btn-default|close)$''')


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        at_root = os.path.abspath(dirpath) == root
        rel_dir = os.path.relpath(dirpath, root).replace(os.sep, "/")
        dirnames[:] = [d for d in dirnames
                       if d not in SKIP_ANYWHERE and not d.startswith(".")
                       and not (at_root and d in SKIP_AT_ROOT)
                       and f"{rel_dir}/{d}".lstrip("./") not in SKIP_AT_ROOT]
        for f in filenames:
            p = os.path.join(dirpath, f)
            if os.path.islink(p):
                continue
            yield p, os.path.relpath(p, root).replace(os.sep, "/")


def size_of(p):
    try:
        return os.path.getsize(p)
    except OSError:
        return -1


def read(p, warnings):
    size = size_of(p)
    if size < 0:
        return ""
    if size > MAX_FILE:
        warnings.append(f"skipped (over {MAX_FILE // 1_000_000} MB): {p}")
        return ""
    try:
        with open(p, "rb") as fh:
            raw = fh.read()
    except OSError:
        return ""
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", errors="replace")
    return raw.decode("utf-8", errors="replace")


def in_area(rel, areas):
    if not areas:
        return True
    low = rel.lower()
    return any(a in low for a in areas)


def is_lfs_pointer(p):
    if not 0 <= size_of(p) <= 300:
        return False
    try:
        with open(p, "rb") as fh:
            return fh.read(60).startswith(b"version https://git-lfs")
    except OSError:
        return False


def stem(path):
    b = os.path.basename(path.split("?")[0]).lower()
    for suf in (".min.css", ".min.js", ".bundle.js", ".css", ".js", ".scss", ".sass", ".less", ".ts"):
        if b.endswith(suf):
            return b[: -len(suf)]
    return b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--area", action="append", default=[])
    ap.add_argument("--out")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    areas = [x.lower().strip("/") for x in a.area]
    warnings = []

    deps = {}
    styles = {}                                  # rel -> dict
    style_by_stem = defaultdict(list)
    scss_vars, css_vars = defaultdict(list), defaultdict(list)
    defined_classes = set()
    custom_defs = defaultdict(set)               # tag -> files
    file_tags = {}                               # file -> set of tags used
    file_classes = {}                            # file -> Counter of classes
    file_style_refs = defaultdict(set)
    file_script_refs = defaultdict(set)
    script_texts = {}                            # rel -> text, for literal fallback search
    webpack_entries = {}                         # entry name -> source path
    assets, lfs = [], []
    i18n = []
    lit_css_files = []

    for p, rel in walk(root):
        low = rel.lower()
        name = os.path.basename(low)

        if name == "package.json":
            try:
                pj = json.loads(read(p, warnings) or "{}")
            except ValueError:
                pj = {}
            for sect in ("dependencies", "devDependencies"):
                for k, v in (pj.get(sect) or {}).items():
                    if any(h in k.lower() for h in UI_DEP_HINTS):
                        deps[k] = f"{v} ({rel})"
            continue

        if name.startswith("webpack") and name.endswith((".js", ".ts", ".mjs", ".cjs")) or name in ("vite.config.ts", "vite.config.js", "angular.json"):
            txt = read(p, warnings)
            for rx in (WEBPACK_ENTRY, WEBPACK_ENTRY_SIMPLE):
                for k, v in rx.findall(txt):
                    webpack_entries.setdefault(k.lower(), v)
            continue

        if low.endswith(ASSET_EXT):
            if is_lfs_pointer(p):
                lfs.append(rel)
            if any(k in low for k in ("logo", "favicon", "brand", "icon", "font", "img/", "images/", "static/", "assets/")):
                assets.append((rel, size_of(p)))
            continue

        if low.endswith(STYLE_EXT):
            if "/themes/" in low and "jquery" in low:
                continue
            txt = read(p, warnings)
            minified = ".min." in low or (txt.count("\n") < 5 and len(txt) > 5000)
            info = {"size": size_of(p), "minified": minified, "imports": SCSS_IMPORT.findall(txt),
                    "scss": SCSS_VAR.findall(txt), "css": CSS_VAR.findall(txt),
                    "colors": COLOR_LIT.findall(txt) if not minified else []}
            styles[rel] = info
            style_by_stem[stem(rel).lstrip("_")].append(rel)
            if not minified:
                for k, v in info["scss"]:
                    scss_vars[k].append((v.strip()[:80], rel))
                for k, v in info["css"]:
                    css_vars[k].append((v.strip()[:80], rel))
            defined_classes.update(CLASS_DEF.findall(re.sub(r'url\([^)]*\)|"[^"]*"|\'[^\']*\'', "", txt)))
            continue

        if name.endswith(".resx") or (low.endswith((".json", ".po", ".yml", ".yaml", ".properties", ".ts", ".js"))
                                      and re.search(r'(i18n|locale|lang|translation|resources?)', low)):
            i18n.append(rel)

        if low.endswith(VIEW_EXT):
            txt = read(p, warnings)
            if not txt:
                continue
            for rx in CUSTOM_DEF:
                for tag in rx.findall(txt):
                    custom_defs[tag].add(rel)
            for block in LIT_CSS.findall(txt):
                defined_classes.update(CLASS_DEF.findall(block))
                lit_css_files.append(rel)
            if low.endswith(SCRIPT_EXT):
                script_texts[rel] = txt
            if "<" not in txt and "class" not in txt:
                continue
            tags = set(CUSTOM_USE.findall(txt))
            if tags:
                file_tags[rel] = tags
            cls = Counter()
            for m in CLASS_ATTR.findall(txt):
                for c in m.split():
                    if re.fullmatch(r'-?[_a-zA-Z][\w-]*', c):
                        cls[c] += 1
            if cls:
                file_classes[rel] = cls
            for rx in STYLE_REF:
                file_style_refs[rel].update(rx.findall(txt))
            for rx in SCRIPT_REF:
                file_script_refs[rel].update(r for r in rx.findall(txt) if not r.startswith("@"))

    # ---- area files, then follow custom elements across the repo -------------------------------
    def is_view(rel):
        return not rel.lower().endswith(SCRIPT_EXT)

    def has_ui(rel):
        return rel in file_tags or rel in file_classes

    area_files = {f for f in set(file_tags) | set(file_classes) if in_area(f, areas)}
    reached = set(area_files)
    via = {}                                     # file reached by chain -> tag that led there
    tag_uses = Counter()
    tag_use_files = defaultdict(set)
    queue = list(area_files)
    unresolved = {}
    while queue:
        f = queue.pop()
        for tag in file_tags.get(f, ()):
            tag_uses[tag] += 1
            tag_use_files[tag].add(f)
            defs = custom_defs.get(tag)
            if not defs:
                if tag not in unresolved:
                    needle_q = (f"'{tag}'", f'"{tag}"', f"`{tag}`")
                    hits = sorted(r for r, t in script_texts.items() if any(n in t for n in needle_q))
                    unresolved[tag] = hits[:3]
                    defs = set(hits[:1])
                    if defs:
                        custom_defs[tag] = defs
            for d in defs or ():
                if d not in reached:
                    reached.add(d)
                    via[d] = tag
                    queue.append(d)

    views = sorted(f for f in reached if is_view(f) and has_ui(f))
    templates = sorted(f for f in reached if not is_view(f) and (f in file_classes or f in file_tags))
    class_usage = Counter()
    for f in reached:
        class_usage.update(file_classes.get(f, Counter()))
    icon_styles = Counter({c: n for c, n in class_usage.items() if ICON_STYLE.fullmatch(c)})
    icon_names = Counter({c: n for c, n in class_usage.items() if ICON_NAME.fullmatch(c) and c not in icon_styles})

    # ---- stylesheets used by the area -----------------------------------------------------------
    referenced = set()
    for f in reached:
        referenced.update(file_style_refs.get(f, ()))
    used_styles = set()
    trace = []
    for ref in sorted(referenced):
        s = stem(ref)
        src = webpack_entries.get(s)
        cands = []
        if src:
            sp = re.sub(r'^[.~]*/', '', src).rstrip("/")
            spl = sp.lower()
            # the entry is a stylesheet, a script next to stylesheets, or a folder holding them
            cands = [r for r in styles if r.lower() == spl]
            if not cands:
                folder = spl if not os.path.splitext(spl)[1] else os.path.dirname(spl)
                same_stem = [r for r in styles if os.path.dirname(r.lower()) == folder and stem(r) == stem(spl)]
                cands = same_stem or [r for r in styles if os.path.dirname(r.lower()) == folder]
        if not cands and not src:
            local = re.sub(r'^[.~]*/', '', ref).lower()
            cands = [r for r in styles if r.lower() == local] or style_by_stem.get(s, [])
        trace.append((ref, src, cands))
        used_styles.update(cands)
    for f in reached:   # stylesheets living inside the area folders
        pass
    used_styles.update(r for r in styles if in_area(r, areas))
    frontier = list(used_styles)
    lower_styles = {r.lower(): r for r in styles}

    def resolve_import(importer, imp):
        """Sass rules: relative to the importing file, optional partial underscore and extension.
        Package imports (bootstrap/scss/...) resolve to nothing: they live in node_modules."""
        base = os.path.normpath(os.path.join(os.path.dirname(importer), imp)).replace(os.sep, "/").lower()
        d, b = os.path.dirname(base), os.path.basename(base)
        for cand in (base, *(f"{d}/{pre}{b}{ext}" for pre in ("", "_") for ext in (".scss", ".sass", ".css", ".less")),
                     *(f"{base}/{pre}index{ext}" for pre in ("", "_") for ext in (".scss", ".sass"))):
            if cand.lstrip("./") in lower_styles:
                return lower_styles[cand.lstrip("./")]
        return None

    while frontier:     # follow @import / @use / @forward
        r = frontier.pop()
        for imp in styles.get(r, {}).get("imports", []):
            c = resolve_import(r, imp)
            if c and c not in used_styles:
                used_styles.add(c)
                frontier.append(c)

    used_colors, other_colors = Counter(), Counter()
    for r, info in styles.items():
        tgt = used_colors if r in used_styles else other_colors
        for c in info["colors"]:
            tgt[c.lower()] += 1

    uses_bootstrap = any(k.lower() == "bootstrap" for k in deps)
    undefined = [c for c in class_usage if c not in defined_classes and not FONT_AWESOME.match(c)
                 and c not in ("true", "false", "null", "undefined")]
    legacy = sorted(c for c in undefined if BS_LEGACY.match(c))
    framework = sorted(c for c in undefined if c not in legacy and uses_bootstrap and BS5.match(c))
    unknown = sorted(c for c in undefined if c not in legacy and c not in framework)

    # ---- report ----------------------------------------------------------------------------------
    out = []
    w = out.append
    w(f"# Inventory of {root}")
    w(f"Area filter: {', '.join(a.area) or '(none: whole repo)'}")
    w(f"Files reached: {len(area_files)} in the area + {len(reached) - len(area_files)} followed through custom elements.\n")

    w("## 1. UI dependencies (package.json)")
    for k, v in sorted(deps.items()):
        w(f"- `{k}` {v}")
    if not deps:
        w("- none found")
    w(f"\nnode_modules at root: {'yes' if os.path.isdir(os.path.join(root, 'node_modules')) else 'NO - library defaults cannot be read from disk: fetch the one library into the working folder (npm pack) or mark them unverified'}\n")

    w(f"## 2. Views reached ({len(views)}) - every one must map to a component or token")
    for f in views:
        w(f"- {f}" + (f"  _(via <{via[f]}>)_" if f in via else ""))
    w(f"\n## 3. Script files with UI templates reached ({len(templates)}) - component code to read")
    for f in templates:
        w(f"- {f}" + (f"  _(via <{via[f]}>)_" if f in via else ""))
    if lit_css_files:
        lc = sorted({f for f in lit_css_files if f in reached})
        if lc:
            w("\nThese also carry component-scoped styles (`static styles = css`...``): " + ", ".join(lc))

    w("\n## 4. Custom elements reached (each is a component, or part of one)")
    w("| tag | uses | defined in | used in |")
    w("|---|---|---|---|")
    for tag in sorted(tag_uses, key=lambda t: (-tag_uses[t], t)):
        defs = custom_defs.get(tag)
        if tag in unresolved:
            d = (f"literal found in {', '.join(unresolved[tag])} (registered through a variable?)"
                 if unresolved[tag] else "**not found** - external library? search by hand")
        else:
            d = ", ".join(sorted(defs)[:2])
        w(f"| `<{tag}>` | {tag_uses[tag]} | {d} | {', '.join(sorted(tag_use_files[tag])[:2])} |")

    w("\n## 5. Stylesheets used by the area")
    w("Built files referenced by views, traced back to their sources (webpack/vite entries, then file names):")
    for ref, src, cands in trace:
        w(f"- `{ref}` -> entry source `{src or '?'}` -> {', '.join(cands) or '**source not found, search by hand**'}")
    w("\n| stylesheet | bytes | $vars | --vars | colours |")
    w("|---|---|---|---|---|")
    for r in sorted(used_styles):
        i = styles[r]
        w(f"| {r} | {i['size']} | {len(i['scss'])} | {len(i['css'])} | {len(i['colors'])} |")
    others = sorted(r for r, i in styles.items() if r not in used_styles and not i["minified"])
    w(f"\n{len(others)} other stylesheets in the repo are not linked to the area (check only if a component looks unstyled).")

    w("\n## 6. Variables (every definition, area stylesheets first)")
    for title, table in (("SCSS / Sass", scss_vars), ("CSS custom properties", css_vars)):
        w(f"### {title}")
        rows = []
        for k, defs in table.items():
            mine = [d for d in defs if d[1] in used_styles]
            if mine or not areas:
                rows.append((k, mine or defs, len(defs) - len(mine)))
        for k, defs, n_other in sorted(rows):
            vals = "; ".join(f"`{v}` ({r})" for v, r in defs[:3])
            w(f"- `{k}`: {vals}" + (f" (+{n_other} elsewhere)" if n_other else ""))

    w("\n## 7. Colour literals in the area's stylesheets (top 60)")
    for c, n in used_colors.most_common(60):
        w(f"- `{c}` x{n}")
    if not used_colors:
        w("- none (colours come from the framework or from inline styles / component CSS)")

    w("\n## 8. Stylesheets and scripts referenced per file")
    for f in sorted(reached):
        s, j = sorted(file_style_refs.get(f, ())), sorted(file_script_refs.get(f, ()))
        if s or j:
            w(f"- {f}: " + (f"styles {s} " if s else "") + (f"scripts {j}" if j else ""))

    w("\n## 9. Class usage (top 250)")
    w(", ".join(f"`{c}`x{n}" for c, n in class_usage.most_common(250)))

    w("\n## 10. Classes used but defined in no project stylesheet")
    w("### 10a. Legacy framework names (Bootstrap 3/4) - no effect in Bootstrap 5: report them")
    w(", ".join(f"`{c}` x{class_usage[c]}" for c in legacy) or "none")
    w("### 10b. Unknown - neither project CSS nor a framework pattern: dead class, JS hook or library CSS? Check each")
    w(", ".join(f"`{c}` x{class_usage[c]}" for c in unknown[:300]) or "none")
    w(f"### 10c. Framework classes ({len(framework)})")
    w(", ".join(f"`{c}`" for c in framework[:400]))

    w("\n## 11. Icons")
    w("Styles: " + (", ".join(f"`{c}` x{n}" for c, n in icon_styles.most_common(20)) or "none"))
    w("\nNames (top 80): " + (", ".join(f"`{c}` x{n}" for c, n in icon_names.most_common(80)) or "none"))

    w("\n## 12. Assets (logos, favicons, images, fonts)")
    area_assets = [(r, s) for r, s in assets if in_area(r, areas) or any(k in r.lower() for k in ("logo", "favicon", "brand"))]
    for r, s in sorted(area_assets)[:150]:
        w(f"- {r} ({s} B)" + (" **GIT LFS POINTER - real file not checked out**" if r in lfs else ""))
    w(f"\n{len(assets) - len(area_assets)} other images/fonts in the repo not listed. Look for the files the layout and views reference (`Url.Content`, `src=`).")
    if lfs:
        w(f"{len(lfs)} Git LFS pointer(s) in the repo: `git lfs pull` (ask first) before copying assets.")

    w("\n## 13. Translation / resource files (real labels)")
    for r in sorted(i for i in i18n if in_area(i, areas) or not areas or "shared" in i.lower())[:120]:
        w(f"- {r}")

    if warnings:
        w("\n## Warnings")
        for x in warnings[:50]:
            w(f"- {x}")

    text = "\n".join(out) + "\n"
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"written {a.out} ({len(text)} chars, {len(views)} views, {len(templates)} templates, {len(tag_uses)} custom elements)")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
