"""Draw the bundle with Google's OKF viewer:  python3 build/graph.py

Writes graph.html beside this script (build/graph.html here, git-ignored); open it in a browser,
online, since the page loads Cytoscape, Marked and the Jost font from a CDN. It needs nothing but
Python: the headers are read by a small reader below, not PyYAML, which the viewer would otherwise need.
build/release.py copies this script and the viewer into the published repository's graph/ folder,
where the kit is the repository itself, so a person can run  python3 graph/graph.py  there after
adding their own files to context/organisation/.

The viewer is Google's reference viewer, vendored unmodified in okf_viewer/ beside this script, from
GoogleCloudPlatform/knowledge-catalog at commit a8291a1a656669b8766fd4ff0f985505fb955e94,
path okf/src/reference_agent (Apache License 2.0, see okf_viewer/LICENSE.md).
Do not edit those files; to update, copy them again from a newer commit.

Only the input is adapted, in a temporary copy of the bundle as it ships. The viewer draws edges solely from relative markdown links in a file's body,
skips every index.md, and reads no frontmatter links, while this bundle records relationships
in depends_on and links with bundle-relative / paths. So, in the copy only: each file's
depends_on is appended to its body as a "Depends on" list of relative links; each index.md is
renamed _index.md, given type Index and linked to every entry it lists; AGENTS.md is given type
Router and links to persona.md and the root index. The bundle itself is never changed.

The look is adapted in the generated page only, never in the vendored files: the Jost font is
linked in the head, THEME_CSS is appended to the viewer's stylesheet, and THEME_JS wraps
cytoscape before the viewer's script runs. The page is white, set in Jost, with files as
charcoal dots, the routing layer (AGENTS.md, persona.md, the indexes) as red dots, links as faint charcoal lines, and a file's
links in the website's soft pink, its red at 30 per cent, when the pointer is on it or it is clicked. It opens on a turning 3D view of the bundle: the root
files at the centre, canon and context on opposite sides, each folder a cluster around its
index, placed by a seeded force layout so the same bundle always draws the same picture. A
wheel or trackpad pinch zooms it towards the pointer; buttons at the bottom right zoom every view
and pause the 3D turn, and reduced motion starts it paused. A
segmented control in front of the viewer's layout menu switches between 3D and Force, the only
one of the viewer's 2D layouts kept; in Force, files with no depends_on link sit on a ring around the rest. Clicking a
file in any view opens the viewer's detail panel as a card on the right, with the file's
use_when added; Escape, the close button or a click on empty space closes it. Typing in the search
field also lists up to eight matching files under it; choosing one opens it as a click would.
"""
import json, os, pathlib, re, shutil, sys, tempfile, types


# The kit's headers use a small part of YAML: a key with a value, quoted or not, a key followed by a
# list of values, or of entries with keys of their own (sources), and a { key: value } on one line
# (generated). This reader takes exactly that, so neither the kit nor a person needs PyYAML; the
# viewer's `import yaml` gets it as a stand-in. Values stay text, as the viewer wants them.
class YAMLError(ValueError):
    pass


def _value(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1].replace('\\"', '"') if v[0] == '"' else v[1:-1].replace("''", "'")
    if v.startswith("{") and v.endswith("}"):
        return {k.strip(): _value(x) for k, x in (p.split(":", 1) for p in v[1:-1].split(",") if p.strip())}
    if v.startswith("[") and v.endswith("]"):
        return [_value(x) for x in v[1:-1].split(",") if x.strip()]
    return v


def safe_load(text, Loader=None):
    out, key, entry = {}, None, None
    for line in text.split("\n"):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if m := re.match(r"^([\w-]+):(?:\s+(.*)|\s*)$", line):
            key, entry = m.group(1), None
            out[key] = _value(m.group(2)) if m.group(2) else []
        elif (m := re.match(r"^\s+-\s+(.*)$", line)) and isinstance(out.get(key), list):
            k = re.match(r"^(\w+):(?:\s+(.*)|\s*)$", m.group(1))
            entry = {k.group(1): _value(k.group(2) or "")} if k else None
            out[key].append(entry if k else _value(m.group(1)))
        elif (m := re.match(r"^\s+(\w+):(?:\s+(.*)|\s*)$", line)) and entry is not None:
            entry[m.group(1)] = _value(m.group(2) or "")
        else:
            raise YAMLError(f"cannot read this header line: {line!r}")
    return out


yaml = types.ModuleType("yaml")  # what the viewer uses of PyYAML, and no more
yaml.YAMLError, yaml.load, yaml.safe_load = YAMLError, safe_load, safe_load
yaml.SafeLoader = type("SafeLoader", (), {"yaml_implicit_resolvers": {}})
sys.modules["yaml"] = yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
BUNDLE = ROOT / "bundle" if (ROOT / "bundle").is_dir() else ROOT  # in the published repository the kit is the repository
OUT = HERE / "graph.html"
VIEWER = HERE / "okf_viewer"
KIT = ("AGENTS.md", "persona.md", "index.md", "canon", "context")  # what is drawn; the repository's other folders are not the kit
sys.path.insert(0, str(VIEWER))
from reference_agent.viewer import generate_visualization  # noqa: E402

FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)

PAPER, INK, MUTED, SAND, BLUE, PEACH = "#FFFFFF", "#0D1725", "#695F56", "#EDE3D6", "#E51E37", "rgba(229,30,55,.5)"  # the kit's design: ink, warm grey, sand, red, and the red made translucent for the ring round a file under the pointer or clicked and for the stale badge; BLUE and PEACH keep their names from the roles they had, routing files and hover marks
NODE = "#413C38"  # the files' dots, in the charcoal the graph had before the kit's colours
LINE = "#E3E2E1"  # the charcoal at 15 per cent on paper, for 2D lines at rest
PINK = "rgba(229,30,55,.3)"  # a file's links under the pointer or clicked: the soft pink of the lit lines in the website's graph
ROUTING = ["Router", "Persona", "Index"]
LINK = re.compile(r"\]\((/[^)\s]+\.md)\)")

SITE = "https://mcp.mediafuturesfriction.com"  # where the page is served; the server also serves the preview card there, as /og.png
BURST = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1.2 -1.38 2.4 2.4"><polygon fill="#D4343F" points="-0.469,-0.883 '
         '-0.073,-0.414 0.089,-0.634 0.179,-0.402 0.579,-0.689 0.324,-0.235 0.538,-0.217 0.441,-0.09 0.96,-0.017 0.399,0.096 '
         '0.53,0.282 0.317,0.291 0.49,0.755 0.127,0.379 0.04,0.579 -0.084,0.432 -0.438,0.899 -0.281,0.312 -0.543,0.339 '
         '-0.429,0.135 -0.859,0.045 -0.399,-0.096 -0.52,-0.3 -0.299,-0.309"/></svg>')  # the kit's red burst, as in release.py's LOGO
ABOUT = "A futures-thinking assistant for innovation decisions in media organisations, drawn as a graph of its files."
HEAD = f"""<title>Futures Friction Kit</title>
<meta name="description" content="{ABOUT}">
<link rel="icon" href="data:image/svg+xml,{BURST.replace('"', "'").replace('#', '%23').replace('<', '%3C').replace('>', '%3E')}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Futures Friction Kit">
<meta property="og:title" content="Futures Friction Kit">
<meta property="og:description" content="{ABOUT}">
<meta property="og:url" content="{SITE}/">
<meta property="og:image" content="{SITE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Futures Friction Kit: think further before you build. Developed by CIFS as part of AI Medialab Denmark, funded by the Google News Initiative.">
<meta name="twitter:card" content="summary_large_image">"""

FONT = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jost:wght@400;500&display=swap" rel="stylesheet">
"""

THEME_CSS = f"""
:root {{ --paper: {PAPER}; --ink: {INK}; --muted: {MUTED}; --sand: {SAND}; --blue: {BLUE}; --peach: {PEACH}; --pink: {PINK}; --node: {NODE}; }}
""" + r"""
:root {
  --hair: rgba(13,23,37,.12); --wash: rgba(13,23,37,.05);
  --font: Jost, Futura, "Century Gothic", system-ui, sans-serif;
  --mono: ui-monospace, "SF Mono", Menlo, monospace;
  --ease-out: cubic-bezier(.23, 1, .32, 1);
}
html, body { background: var(--paper); }
body { height: 100dvh; font-family: var(--font); font-size: 14px; color: var(--ink);
  -webkit-font-smoothing: antialiased; -webkit-tap-highlight-color: transparent; }

/* header: title on the left, controls on the right, no rule between it and the graph */
body > header { background: transparent; border: 0; padding: 20px 24px 12px; gap: 12px 24px; flex-wrap: wrap; }
.title { display: flex; align-items: baseline; gap: 12px; }
.title strong { margin: 0; font-size: 18px; font-weight: 500; letter-spacing: -.01em; }
.muted { color: var(--muted); font-size: 12.5px; }
.controls { align-items: center; gap: 10px; flex-wrap: wrap; }
.controls input, .controls select, .controls button {
  height: 32px; padding: 0 14px; font: inherit; font-size: 13px; color: var(--ink);
  background: transparent; border: 1px solid var(--hair); border-radius: 999px; outline: none; }
.controls input { width: 200px; background: var(--wash); border-color: transparent;
  transition: background-color 160ms ease, border-color 160ms ease; }
.controls input::placeholder { color: var(--muted); }
.controls input:focus { background: var(--paper); border-color: rgba(13,23,37,.3); }
.controls input:focus-visible { outline: none; }
.controls input::-webkit-search-cancel-button { -webkit-appearance: none; width: 10px; height: 10px; cursor: pointer;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='10'%3E%3Cpath d='M1 1l8 8M9 1L1 9' stroke='%23695F56' stroke-width='1.4' stroke-linecap='round'/%3E%3C/svg%3E") no-repeat center; }
.controls select { appearance: none; -webkit-appearance: none; padding-right: 32px; cursor: pointer;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%23695F56' stroke-width='1.4' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") no-repeat right 13px center; }
.controls button { cursor: pointer; transition: transform 160ms var(--ease-out), background-color 160ms ease, color 160ms ease; }
.controls button:active { transform: scale(.97); }
.controls :focus-visible, #detail :focus-visible { outline: 2px solid var(--blue); outline-offset: 2px; }

/* the view switcher: a segmented control whose white pill slides to the chosen view */
.views { position: relative; display: inline-flex; padding: 3px; border-radius: 999px; background: var(--wash); }
.views .pill { position: absolute; top: 3px; left: 0; height: 26px; border-radius: 999px; background: var(--paper);
  box-shadow: 0 0 0 1px rgba(13,23,37,.06), 0 1px 3px rgba(13,23,37,.12); }
.ready .views .pill { transition: transform 220ms var(--ease-out), width 220ms var(--ease-out); }
.controls .views button { position: relative; height: 26px; padding: 0 12px; border: 0; color: var(--muted); }
.controls .views button[aria-pressed="true"] { color: var(--ink); }
@media (hover: hover) and (pointer: fine) {
  .controls button:hover { background: var(--wash); }
  .controls .views button:hover { background: transparent; color: var(--ink); }
}

/* the search list: a quiet card under the field, the field's width */
.find { position: relative; }
.found { position: absolute; z-index: 20; top: calc(100% + 6px); left: 0; min-width: 100%; width: max-content; max-width: min(380px, 100vw - 32px); max-height: 320px;
  overflow-y: auto; margin: 0; padding: 4px; list-style: none; background: var(--paper); border: 1px solid var(--hair);
  border-radius: 12px; box-shadow: 0 8px 24px -12px rgba(13,23,37,.25); transform-origin: top;
  transition: opacity 150ms var(--ease-out), transform 150ms var(--ease-out); }
.found[hidden] { display: block; opacity: 0; transform: translateY(-4px) scale(.98); pointer-events: none; visibility: hidden; }
.found li { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; padding: 7px 10px;
  border-radius: 8px; font-size: 13px; cursor: pointer; }
.found li b { font-weight: 400; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.found li span { flex: none; font-size: 11.5px; color: var(--muted); }
.found li[aria-selected="true"] { background: var(--wash); }
@media (hover: hover) and (pointer: fine) { .found li:hover { background: var(--wash); } }
.found li.none { color: var(--muted); cursor: default; }

/* the two stages share the space under the header and cross-fade */
main { position: relative; }
#graph { background: transparent; border: 0; }
canvas.space { position: absolute; inset: 0; width: 100%; height: 100%; cursor: grab; touch-action: none; }
canvas.space.dragging { cursor: grabbing; }
body[data-view="3d"] #graph, body[data-view="2d"] canvas.space { opacity: 0; visibility: hidden; }
.ready #graph, .ready canvas.space { transition: opacity 200ms ease, visibility 0s; }
.ready[data-view="3d"] #graph, .ready[data-view="2d"] canvas.space { transition: opacity 200ms ease, visibility 0s 200ms; }

.tip { position: absolute; z-index: 5; max-width: 16em; padding: 7px 10px; pointer-events: none;
  font-size: 12px; line-height: 1.4; background: var(--paper); border: 1px solid var(--sand); border-radius: 6px;
  box-shadow: 0 4px 12px -4px rgba(13,23,37,.15); opacity: 0; transform: translateY(2px);
  transition: opacity 125ms var(--ease-out), transform 125ms var(--ease-out); }
.tip.on { opacity: 1; transform: none; }
.tip b { display: block; font-weight: 500; }
.tip span { color: var(--muted); }

.legend { position: absolute; left: 24px; bottom: 16px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px 18px;
  font-size: 12px; color: var(--muted); pointer-events: none; }
.legend i { display: inline-block; margin-right: 7px; vertical-align: 1px; }
.legend .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--node); }
.legend .dot.routing { background: var(--blue); }
.legend .ln { width: 16px; height: 2px; background: var(--pink); vertical-align: 3px; }
.legend .hint { color: rgba(13,23,37,.4); }
/* the dock, bottom right above the legend's row: zoom in and out in every view, pause and play in 3D;
   it moves left with the card, on the card's timing */
.dock { position: absolute; z-index: 4; right: 24px; bottom: 56px; display: flex; flex-direction: column;
  align-items: center; gap: 8px; transition: translate 150ms ease; }
@media (min-width: 721px) {
  body.open .dock { translate: calc(-1 * min(440px, 100vw - 32px) - 16px) 0; transition: translate 200ms var(--ease-out); }
}
.zoom, .pause { color: var(--ink); background: var(--paper); border: 1px solid var(--hair); border-radius: 999px;
  box-shadow: 0 1px 2px rgba(13,23,37,.06), 0 6px 16px -6px rgba(13,23,37,.2); }
.zoom { display: flex; flex-direction: column; overflow: hidden; }
.zoom button { display: grid; place-items: center; width: 44px; height: 40px; padding: 0; color: inherit;
  background: none; border: 0; cursor: pointer; transition: background-color 160ms ease; }
.zoom button + button { border-top: 1px solid var(--hair); }
.zoom button:focus-visible { outline: 2px solid var(--blue); outline-offset: -4px; border-radius: 999px; }
.zoom svg { transition: transform 160ms var(--ease-out); }
.zoom button:active svg { transform: scale(.8); }
/* the pause icons swap with a short fade, scale and blur */
.pause { position: relative; display: grid; place-items: center; width: 44px; height: 44px; padding: 0; cursor: pointer;
  transition: scale 160ms var(--ease-out), background-color 160ms ease; }
.pause:active { scale: .94; }
.pause:focus-visible { outline: 2px solid var(--blue); outline-offset: 2px; }
.pause svg { grid-area: 1 / 1; transition: opacity 150ms ease, transform 150ms var(--ease-out), filter 150ms ease; }
.pause[aria-pressed="true"] .i-pause, .pause[aria-pressed="false"] .i-play { opacity: 0; transform: scale(.5); filter: blur(2px); }
body[data-view="2d"] .pause { display: none; }
@media (hover: hover) and (pointer: fine) { .pause:hover, .zoom button:hover { background: #F4EDE2; } }

/* the detail panel becomes a card that slides in from the right edge it is anchored to */
#detail { position: fixed; z-index: 10; top: 76px; right: 16px; bottom: 16px; width: min(440px, calc(100vw - 32px));
  flex: none; padding: 26px 28px 32px; overflow-y: auto; overscroll-behavior: contain;
  scrollbar-width: thin; scrollbar-color: rgba(13,23,37,.2) transparent;
  background: var(--paper); border: 1px solid rgba(13,23,37,.08); border-radius: 14px;
  box-shadow: 0 1px 2px rgba(13,23,37,.04), 0 16px 40px -12px rgba(13,23,37,.22);
  transition: opacity 200ms var(--ease-out), transform 200ms var(--ease-out), visibility 0s; }
body:not(.open) #detail { opacity: 0; visibility: hidden; transform: translateX(12px); pointer-events: none;
  transition: opacity 150ms ease, transform 150ms ease, visibility 0s 150ms; }
body:not(.ready) #detail { display: none; }
#detail-empty { display: none; }
#detail-content[hidden] { display: block; } /* keep the last file visible while the card fades out */
#detail .close { position: sticky; top: 0; float: right; z-index: 1; display: grid; place-items: center;
  width: 32px; height: 32px; margin: -12px -14px 0 12px; padding: 0; color: var(--muted); cursor: pointer;
  background: var(--paper); border: 0; border-radius: 999px;
  transition: transform 160ms var(--ease-out), background-color 160ms ease, color 160ms ease; }
#detail .close:active { transform: scale(.94); }
@media (hover: hover) and (pointer: fine) { #detail .close:hover { background: var(--wash); color: var(--ink); } }

#detail .detail-header { display: block; margin: 0 0 14px; padding: 0; border: 0; background: none; }
#detail .type-chip { padding: 0; border-radius: 0; color: var(--muted); background: none !important;
  font-size: 11px; font-weight: 500; letter-spacing: .08em; }
#detail .detail-header h1 { margin: 10px 0 6px; font-size: 24px; line-height: 1.2; font-weight: 500;
  letter-spacing: -.015em; text-wrap: balance; }
#detail-id { font-family: var(--mono); font-size: 11.5px; }
#detail .badges { margin: 0 0 6px; gap: 6px; }
#detail .badge { padding: 2px 9px; font-size: 11px; font-weight: 500; color: var(--muted);
  background: transparent; border: 1px solid var(--hair); border-radius: 999px; }
#detail .badge.stale { color: var(--ink); background: var(--peach); border-color: var(--peach); }
#detail .badge[class*="trust-"] { display: none; }
dl.frontmatter { display: block; margin: 0; font-size: 14px; }
dl.frontmatter dt { margin: 18px 0 5px; color: var(--muted); font-size: 11px; font-weight: 500;
  letter-spacing: .08em; text-transform: uppercase; }
dl.frontmatter dd { margin: 0; line-height: 1.55; }
#detail-description { font-size: 16px; line-height: 1.5; }
.sources-list { padding-left: 16px; }
.sources-list li { margin: 3px 0; color: var(--muted); }
#detail hr { margin: 24px 0; border: 0; border-top: 1px solid var(--hair); }
#detail-body { font-size: 14px; line-height: 1.65; }
#detail-body > h1:first-child { display: none; } /* repeats the title */
#detail-body h1, #detail-body h2, #detail-body h3, #detail-backlinks h2 {
  margin: 24px 0 6px; padding: 0; border: 0; color: var(--ink); font-size: 15px; font-weight: 500; }
#detail-body h3 { font-size: 14px; }
#detail-body p { margin: 8px 0; }
#detail-body ul, #detail-body ol { margin: 8px 0; padding-left: 20px; }
#detail-body li { margin: 3px 0; }
#detail-body li::marker { color: var(--muted); }
#detail-body th, #detail-body td { border-color: var(--hair); }
#detail-body code { background: var(--wash); }
#detail-body pre { background: var(--ink); color: var(--paper); }
#detail a, #detail-body a.internal, #detail-body a.external, #detail-backlinks a, dl.frontmatter a {
  color: var(--blue); cursor: pointer; text-decoration: underline; text-decoration-color: rgba(229,30,55,.3);
  text-underline-offset: 3px; transition: text-decoration-color 160ms ease; }
@media (hover: hover) and (pointer: fine) { #detail a:hover { text-decoration-color: currentColor; } }
#detail-backlinks { margin-top: 0; }
#detail-backlinks ul { margin: 8px 0; padding-left: 20px; }
#detail-backlinks li { margin: 3px 0; }
#detail-backlinks .muted { display: none; }

@media (max-width: 720px) {
  body > header { padding: 14px 16px 8px; }
  .controls .find { flex: 1 1 100%; }
  .controls input { width: 100%; }
  .controls #reset { order: 1; margin-left: auto; }
  .controls .views { order: 2; }
  .legend { left: 16px; bottom: 14px; }
  .legend .hint { display: none; }
  .dock { right: 16px; bottom: 48px; }
  #detail { top: auto; left: 8px; right: 8px; bottom: 8px; width: auto; max-height: 72dvh; padding: 22px 20px 28px; }
  body:not(.open) #detail { transform: translateY(16px); }
}
@media (prefers-reduced-motion: reduce) {
  body:not(.open) #detail { transform: none; }
  .tip { transform: none; }
  .ready .views .pill { transition: none; }
  .dock, body.open .dock { transition: none; }
  .found { transition: none; }
}
"""

# Restyles the viewer's 2D graph, adds the 3D view and the controls around both. The viewer's own
# state stays in charge: its layout menu, search, type filter and detail panel drive everything,
# and the 3D view reads selection and dimming from the same cytoscape instance.
THEME_JS = r"""<script>
(function () {
  const make = window.cytoscape;
  const KIT = __KIT__;
  const C = KIT.colours, routing = KIT.routing;
  const isRouting = (n) => routing.includes(n.data("type"));
  const type = (ts) => ts.map((t) => `node[type = "${t}"]`).join(", ");
  const style = [
    { selector: "node", style: { "background-color": C.node, "border-width": 0,
      "width": "mapData(deg, 0, 10, 6, 18)", "height": "mapData(deg, 0, 10, 6, 18)", "label": "",
      "font-size": 11, "font-family": "Jost, Futura, sans-serif", "color": C.ink, "text-valign": "bottom",
      "text-margin-y": 5, "text-wrap": "wrap", "text-max-width": 150,
      "text-background-color": "#fff", "text-background-opacity": 0.85, "text-background-padding": 2 } },
    { selector: type(routing), style: { "background-color": C.blue, "width": 8, "height": 8 } },
    { selector: 'node[status = "deprecated"]', style: { "opacity": 0.4 } },
    { selector: "edge", style: { "width": 1, "line-color": C.line, "curve-style": "straight", "target-arrow-shape": "none" } },
    { selector: "edge.strong", style: { "width": 1.8 } },
    { selector: "edge.route", style: { "width": 0.6 } },
    { selector: "node.lit, node:selected", style: { "label": "data(label)" } },
    { selector: "node:selected", style: { "border-width": 2.5, "border-color": C.peach } },
    { selector: "edge.lit, edge:selected", style: { "line-color": C.pink, "width": 1.6 } },
    { selector: ".faded, .dim", style: { "opacity": 0.1 } },
  ];

  window.cytoscape = function (opts) {
    opts.style = style;
    opts.layout = { name: "preset" };
    const cy = make(opts);
    // routing edges thinner; a depends_on edge between two well-connected files is a strong force;
    // a file's size counts its depends_on links only, so the indexes do not inflate it
    cy.edges().forEach((e) => { if (isRouting(e.source())) e.addClass("route"); });
    cy.nodes().forEach((n) => n.data("deg", n.connectedEdges().not(".route").length));
    cy.edges().not(".route").forEach((e) => {
      if (e.source().data("deg") >= 4 && e.target().data("deg") >= 4) e.addClass("strong");
    });

    // files with no depends_on link sit on a ring around the rest, still joined to their index;
    // everything else, the routing layer included, shares one force layout inside the ring
    const routingNodes = cy.nodes().filter(isRouting);
    const lone = cy.nodes().not(routingNodes).filter((n) => n.data("deg") === 0);
    const inner = cy.nodes().not(lone);
    const core = inner.union(inner.edgesWith(inner));
    core.layout({ name: "cose", animate: false, padding: 30, idealEdgeLength: (e) => e.hasClass("route") ? 70 : 45,
      nodeRepulsion: () => 9000, gravity: 0.8 }).run();
    const bb = core.boundingBox();
    const cx = bb.x1 + bb.w / 2, cyy = bb.y1 + bb.h / 2, r = Math.max(bb.w, bb.h) / 2 + 80;
    // order the ring by index so each index's files sit together, then by angle to that index
    const parent = (n) => n.connectedEdges(".route").sources().first();
    const angle = (n) => { const p = parent(n).position(); return Math.atan2(p.y - cyy, p.x - cx); };
    const ring = lone.toArray().sort((a, b) => angle(a) - angle(b) || a.id().localeCompare(b.id()));
    ring.forEach((n, i) => {
      const a = angle(ring[0]) + (2 * Math.PI * i) / ring.length;
      n.position({ x: cx + r * Math.cos(a), y: cyy + r * Math.sin(a) });
    });
    const home = {};
    cy.nodes().forEach((n) => { home[n.id()] = { ...n.position() }; });

    // "Force" returns to this arrangement instead of a fresh one; "3D" leaves the 2D graph as it is;
    // the other layouts keep clear of the header and the legend
    const layout = cy.layout.bind(cy);
    cy.layout = (o) => !o ? layout(o)
      : o.name === "3d" ? { run: () => {} }
      : o.name === "cose" ? { run: () => { cy.nodes().positions((n) => home[n.id()]); cy.fit(null, 56); } }
      : layout({ ...o, padding: 56 });

    // hovering a file or a line brings it and its neighbours to full colour and fades the rest
    const light = (els) => { cy.elements().not(els).addClass("faded"); els.addClass("lit"); };
    cy.on("mouseover", "node", (e) => light(e.target.closedNeighborhood()));
    cy.on("mouseover", "edge", (e) => light(e.target.union(e.target.connectedNodes())));
    cy.on("mouseout", "node, edge", () => cy.elements().removeClass("faded lit"));

    chrome(cy, space(cy));
    // the viewer opens on its first file; start instead with everything in view and the card closed
    setTimeout(() => { cy.stop(); cy.fit(null, 56); cy.emit("tap"); document.body.classList.add("ready"); });
    return cy;
  };
  Object.assign(window.cytoscape, make);

  // under the search field, the files whose title or path holds what was typed; choosing one opens it as a click would
  function search(cy) {
    const input = document.querySelector("#search"), wrap = document.createElement("div"), list = document.createElement("ul");
    wrap.className = "find";
    list.className = "found";
    list.id = "found";
    list.setAttribute("role", "listbox");
    list.hidden = true;
    input.before(wrap);
    wrap.append(input, list);
    Object.entries({ role: "combobox", "aria-autocomplete": "list", "aria-controls": "found", "aria-expanded": "false",
      autocomplete: "off", spellcheck: "false" }).forEach(([k, v]) => input.setAttribute(k, v));
    let hits = [], at = -1;
    const mark = (i) => {
      at = i;
      list.querySelectorAll("li").forEach((li, j) => li.setAttribute("aria-selected", String(j === i)));
      if (i >= 0) { input.setAttribute("aria-activedescendant", "found-" + i); list.children[i].scrollIntoView({ block: "nearest" }); }
      else input.removeAttribute("aria-activedescendant");
    };
    const shut = () => { list.hidden = true; input.setAttribute("aria-expanded", "false"); mark(-1); };
    const choose = (n) => {
      input.value = "";
      input.dispatchEvent(new Event("input")); // the viewer lifts its dimming
      shut();
      n.emit("tap");
    };
    input.addEventListener("input", () => {
      const q = input.value.trim().toLowerCase();
      hits = !q ? [] : cy.nodes().filter((n) => (n.data("label") + " " + n.id()).toLowerCase().includes(q)).toArray()
        .sort((a, b) => (b.data("label").toLowerCase().startsWith(q) - a.data("label").toLowerCase().startsWith(q))
          || a.data("label").localeCompare(b.data("label"))).slice(0, 8);
      list.innerHTML = "";
      hits.forEach((n, i) => {
        const li = document.createElement("li");
        li.id = "found-" + i;
        li.setAttribute("role", "option");
        li.innerHTML = "<b></b><span></span>";
        li.querySelector("b").textContent = n.data("label");
        li.querySelector("span").textContent = n.data("type");
        li.addEventListener("pointerdown", (e) => { e.preventDefault(); choose(n); }); // before the field loses focus
        list.append(li);
      });
      if (q && !hits.length) list.innerHTML = '<li class="none">No file matches</li>';
      list.hidden = !q;
      input.setAttribute("aria-expanded", String(!!q));
      mark(hits.length ? 0 : -1);
    });
    input.addEventListener("keydown", (e) => {
      if (list.hidden) return;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        if (hits.length) mark((at + (e.key === "ArrowDown" ? 1 : hits.length - 1)) % hits.length);
      } else if (e.key === "Enter" && at >= 0) {
        e.preventDefault();
        choose(hits[at]);
      } else if (e.key === "Escape") {
        e.stopPropagation(); // the list closes; the card, if open, stays
        shut();
      }
    });
    input.addEventListener("blur", shut);
    input.addEventListener("focus", () => { if (input.value.trim()) input.dispatchEvent(new Event("input")); });
  }

  // header, view switcher, legend and the detail card around the viewer's own controls
  function chrome(cy, sp) {
    const $ = (s) => document.querySelector(s);
    const body = document.body, content = $("#detail-content"), detail = $("#detail"), idEl = $("#detail-id");
    $(".title .muted").textContent = `${cy.nodes().length} files`;
    $("#search").placeholder = "Search files";
    search(cy);
    $("#reset").textContent = "Reset";
    $("#reset").addEventListener("click", sp.reset);

    // the viewer's layout menu stays in charge; the segmented control adds 3D and drives the menu
    const select = $("#layout");
    const names = { "3d": "3D", cose: "Force" };
    select.insertAdjacentHTML("afterbegin", '<option value="3d">3D</option>');
    [...select.options].forEach((o) => { if (!(o.value in names)) o.remove(); }); // only 3D and Force are offered
    const views = document.createElement("div");
    views.className = "views";
    views.innerHTML = '<span class="pill"></span>' + [...select.options]
      .map((o) => `<button type="button" data-view="${o.value}">${names[o.value] || o.textContent}</button>`).join("");
    select.hidden = true;
    select.after(views);
    const pill = views.querySelector(".pill");
    const place = () => {
      const b = views.querySelector('[aria-pressed="true"]');
      pill.style.width = b.offsetWidth + "px";
      pill.style.transform = `translateX(${b.offsetLeft}px)`;
    };
    const legend = document.createElement("div");
    legend.className = "legend";
    legend.innerHTML = '<span><i class="dot routing"></i>Routing</span><span><i class="dot"></i>Content</span>'
      + '<span><i class="ln"></i>Links on hover</span><span class="hint"></span>';
    $("main").append(legend);
    // pause stops the slow turn only; dragging still turns the graph. Reduced motion starts paused.
    const pause = document.createElement("button");
    pause.type = "button";
    pause.className = "pause";
    pause.setAttribute("aria-label", "Pause the turning");
    pause.innerHTML = '<svg class="i-pause" width="14" height="14" viewBox="0 0 10 10" aria-hidden="true">'
      + '<path d="M3 2v6M7 2v6" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>'
      + '<svg class="i-play" width="14" height="14" viewBox="0 0 10 10" aria-hidden="true">'
      + '<path d="M3 1.6l5.4 3.4L3 8.4z" fill="currentColor" stroke="currentColor" stroke-linejoin="round"/></svg>';
    const paused = (on) => { pause.setAttribute("aria-pressed", String(on)); pause.title = on ? "Turn" : "Pause"; sp.pause(on); };
    pause.addEventListener("click", () => paused(pause.getAttribute("aria-pressed") !== "true"));
    paused(matchMedia("(prefers-reduced-motion: reduce)").matches);
    // zoom buttons for every view: 3D eases to the new scale, 2D animates cytoscape's zoom about the middle
    const dock = document.createElement("div");
    dock.className = "dock";
    const icon = (d) => `<svg width="14" height="14" viewBox="0 0 10 10" aria-hidden="true"><path d="${d}" `
      + 'stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>';
    dock.innerHTML = '<div class="zoom">'
      + `<button type="button" data-zoom="1.25" aria-label="Zoom in" title="Zoom in">${icon("M5 1.5v7M1.5 5h7")}</button>`
      + `<button type="button" data-zoom="0.8" aria-label="Zoom out" title="Zoom out">${icon("M1.5 5h7")}</button></div>`;
    dock.append(pause);
    $("main").append(dock);
    dock.querySelector(".zoom").addEventListener("click", (e) => {
      const b = e.target.closest("button");
      if (!b) return;
      if (body.dataset.view === "3d") return sp.zoom(+b.dataset.zoom);
      cy.stop();
      cy.animate({ zoom: { level: cy.zoom() * b.dataset.zoom, renderedPosition: { x: cy.width() / 2, y: cy.height() / 2 } } },
        { duration: 200, easing: "ease-out-cubic" });
    });
    function view(v) {
      select.value = v;
      select.dispatchEvent(new Event("change"));
      body.dataset.view = v === "3d" ? "3d" : "2d";
      views.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.view === v)));
      legend.querySelector(".hint").textContent = (v === "3d" ? "Drag to turn, scroll to zoom" : "Scroll to zoom") + ", click a file to read it";
      place();
      sp.run(v === "3d");
    }
    views.addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) view(b.dataset.view); });
    view("3d");
    document.fonts.ready.then(place);
    addEventListener("resize", place);

    // the card: a close button, Escape, and the kit's own fields in the viewer's frontmatter list
    detail.insertAdjacentHTML("afterbegin", '<button type="button" class="close" aria-label="Close">'
      + '<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M1.5 1.5l9 9M10.5 1.5l-9 9" '
      + 'stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></button>');
    const close = () => cy.emit("tap");
    detail.querySelector(".close").addEventListener("click", close);
    addEventListener("keydown", (e) => { if (e.key === "Escape" && body.classList.contains("open")) close(); });
    for (const k of ["resource", "tags", "generated", "verified"]) {
      const dd = $("#detail-" + k);
      dd.hidden = dd.previousElementSibling.hidden = true;
    }
    $("#detail-description").insertAdjacentHTML("afterend", '<dt>Open this file when</dt><dd id="detail-use-when"></dd>');
    const sync = () => {
      const open = !content.hidden, id = open ? idEl.textContent : null;
      body.classList.toggle("open", open);
      sp.select(id, open && innerWidth > 900 ? detail.offsetWidth + 16 : 0);
      if (!open) return;
      detail.scrollTop = 0;
      $("#detail-use-when").textContent = KIT.useWhen[id] || "";
      // the viewer prints a source with no title as "resource (resource)"
      document.querySelectorAll("#detail-sources li").forEach((li) => {
        const t = li.textContent, h = t.slice(0, (t.length - 3) / 2);
        if (t === `${h} (${h})`) li.textContent = h;
      });
      // stale_after reads as a date, not an instant
      document.querySelectorAll("#detail .badge.fresh, #detail .badge.stale").forEach((b) => {
        b.textContent = b.textContent.replace(/\d{4}-\d\d-\d\dT[\d:]+Z/, (t) =>
          new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }));
      });
      for (const k of ["description", "use-when", "sources"]) {
        const dd = $("#detail-" + k);
        dd.hidden = dd.previousElementSibling.hidden = /^—?$/.test(dd.textContent.trim());
      }
    };
    new MutationObserver(sync).observe(content, { attributes: true, attributeFilter: ["hidden"] });
    new MutationObserver(sync).observe(idEl, { childList: true, characterData: true });

    // links in a file's body are relative (Depends on, the indexes); open them in the card, not a new tab
    $("#detail-body").addEventListener("click", (e) => {
      const a = e.target.closest("a[href$='.md']");
      if (!a) return;
      const href = a.getAttribute("href"), parts = href.startsWith("/") ? [] : idEl.textContent.split("/").slice(0, -1);
      for (const s of href.split("/")) s === ".." ? parts.pop() : s && s !== "." && parts.push(s);
      const node = cy.getElementById(parts.join("/").replace(/\.md$/, "").replace(/(^|\/)index$/, "$1_index"));
      if (!node.length) return;
      e.preventDefault();
      node.emit("tap");
    });
  }

  // the 3D view: a canvas over the 2D graph, turning slowly; drag to turn it, click a file to open it
  function space(cy) {
    const main = document.querySelector("main");
    const canvas = document.createElement("canvas");
    canvas.className = "space";
    canvas.setAttribute("aria-label", "The bundle as a turning 3D graph. Drag to turn it, click a file to read it.");
    const tip = document.createElement("div");
    tip.className = "tip";
    tip.innerHTML = "<b></b><span></span>";
    main.append(canvas, tip);
    const ctx = canvas.getContext("2d");
    const nodes = cy.nodes().toArray(), N = nodes.length, at = new Map(nodes.map((n, i) => [n.id(), i]));
    const R = nodes.map(isRouting);
    // E: depends_on links and the routes between routing files; H: an index to the files it lists
    const E = [], H = [];
    cy.edges().forEach((e) => {
      const a = at.get(e.source().id()), b = at.get(e.target().id());
      (R[a] && !R[b] ? H : E).push([a, b]);
    });
    const near = nodes.map(() => new Set()), out = new Array(N).fill(0), inn = new Array(N).fill(0);
    E.concat(H).forEach(([a, b]) => { near[a].add(b); near[b].add(a); out[a]++; });
    E.forEach(([, b]) => inn[b]++);
    const P = layout3d(nodes.map((n) => n.id()), E, H);
    const size = nodes.map((n, i) => R[i] ? 2.4 + Math.sqrt(out[i]) * 0.7 : 1.8 + Math.sqrt(out[i] + inn[i]) * 1.3);

    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const START = [0.4, -0.2];
    let rotY = START[0], rotX = START[1], vY = 0, vX = 0, cx = 0, shift = 0;
    let W = 0, Hh = 0, drag = null, hover = -1, sel = -1, t0 = null, last = 0, raf = 0, Q = [], still = false;
    // zoom and the offset that keeps the point under the pointer still; the shown values ease to the targets
    let zoom = 1, zoomTo = 1, ox = 0, oy = 0, oxTo = 0, oyTo = 0;
    function zoomBy(f, mx = cx, my = Hh / 2) {
      const z = Math.max(0.5, Math.min(5, zoomTo * f)), k = z / zoomTo, ax = mx - cx, ay = my - Hh / 2;
      oxTo = ax - (ax - oxTo) * k; oyTo = ay - (ay - oyTo) * k; zoomTo = z;
    }

    function fit() {
      const r = canvas.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
      if (!r.width || !r.height) return;
      W = r.width; Hh = r.height;
      canvas.width = W * dpr; canvas.height = Hh * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (!cx) cx = W / 2;
    }
    new ResizeObserver(fit).observe(canvas);

    function project(grow) {
      const cY = Math.cos(rotY), sY = Math.sin(rotY), cX = Math.cos(rotX), sX = Math.sin(rotX);
      const S = Math.min(W - shift, Hh) * 0.46 * zoom, f = 4.6, grain = Math.sqrt(zoom);
      // with the card open, the graph eases into the space left of it
      cx += ((W - shift) / 2 - cx) * (reduce ? 1 : 0.12);
      return P.map(([x0, y0, z0], i) => {
        const x = x0 * grow, y = y0 * grow, z = z0 * grow;
        const x1 = x * cY + z * sY, z1 = -x * sY + z * cY;
        const y2 = y * cX - z1 * sX, z2 = y * sX + z1 * cX, p = f / (f + z2);
        return { i, x: cx + ox + x1 * S * p, y: Hh / 2 + oy + y2 * S * p, z: z2, r: size[i] * p * grain };
      });
    }
    const depth = (z) => Math.max(0.22, Math.min(1, 0.7 - z * 0.38));
    function draw(now) {
      if (t0 === null) t0 = now;
      const grow = reduce ? 1 : 1 - Math.pow(1 - Math.min(1, (now - t0) / 1400), 3);
      const Q = project(grow), focus = hover >= 0 ? hover : sel;
      const dim = nodes.map((n) => n.hasClass("dim"));
      const lit = focus >= 0 ? new Set([focus, ...near[focus]]) : null;
      ctx.clearRect(0, 0, W, Hh);
      const lines = (list, mul, width) => {
        ctx.lineWidth = width;
        for (const [a, b] of list) {
          if (a === focus || b === focus) continue;
          const al = depth((Q[a].z + Q[b].z) / 2) * mul * (lit ? 0.3 : 1) * (dim[a] || dim[b] ? 0.15 : 1);
          ctx.strokeStyle = `rgba(65,60,56,${al})`; // the dots' charcoal
          ctx.beginPath(); ctx.moveTo(Q[a].x, Q[a].y); ctx.lineTo(Q[b].x, Q[b].y); ctx.stroke();
        }
      };
      lines(H, 0.13, 0.7);
      lines(E, 0.34, 0.8);
      if (focus >= 0) {
        ctx.lineWidth = 1.7; ctx.strokeStyle = C.pink;
        for (const j of near[focus]) {
          ctx.beginPath(); ctx.moveTo(Q[focus].x, Q[focus].y); ctx.lineTo(Q[j].x, Q[j].y); ctx.stroke();
        }
      }
      for (const q of Q.slice().sort((a, b) => b.z - a.z)) {
        ctx.globalAlpha = depth(q.z) * (lit && !lit.has(q.i) ? 0.25 : 1) * (dim[q.i] ? 0.12 : 1);
        ctx.fillStyle = R[q.i] ? C.blue : C.node;
        ctx.beginPath(); ctx.arc(q.x, q.y, q.r, 0, 2 * Math.PI); ctx.fill();
        if (q.i === hover || q.i === sel) {
          ctx.globalAlpha = 1; ctx.lineWidth = 2; ctx.strokeStyle = C.peach;
          ctx.beginPath(); ctx.arc(q.x, q.y, q.r + 3, 0, 2 * Math.PI); ctx.stroke();
        }
      }
      ctx.globalAlpha = 1;
      return Q;
    }
    function frame(now) {
      const dt = last ? Math.min(50, now - last) : 16;
      last = now;
      // the slow turn pauses under the pointer, so a file holds still to be clicked
      if (!drag) { rotY += vY + (still || hover >= 0 ? 0 : 0.00011 * dt); rotX += vX; vY *= 0.94; vX *= 0.94; }
      rotX = Math.max(-1.25, Math.min(1.25, rotX));
      const ease = reduce ? 1 : 0.2;
      zoom += (zoomTo - zoom) * ease; ox += (oxTo - ox) * ease; oy += (oyTo - oy) * ease;
      if (W) Q = draw(now);
      raf = requestAnimationFrame(frame);
    }

    function pick(mx, my) {
      let best = -1, bd = Infinity;
      for (const q of Q) {
        const d = Math.hypot(q.x - mx, q.y - my);
        if (d < q.r + 6 && d < bd) { bd = d; best = q.i; }
      }
      return best;
    }
    function showTip(i, mx, my) {
      tip.classList.toggle("on", i >= 0);
      canvas.style.cursor = i >= 0 ? "pointer" : "";
      if (i < 0) return;
      const n = nodes[i], o = out[i], k = inn[i];
      tip.querySelector("b").textContent = n.data("label");
      tip.querySelector("span").textContent = R[i]
        ? (o ? `Routing file, points to ${o} file${o > 1 ? "s" : ""}`
          : n.id().includes("organisation") ? "Routing file, empty until you add your own material"
          : "Routing file, read before the first reply")
        : n.data("type") + (o || k ? (o ? `, depends on ${o}` : "") + (k ? `, needed by ${k}` : "") : ", listed by its index only");
      tip.style.left = Math.max(8, Math.min(mx + 14, W - tip.offsetWidth - 8)) + "px";
      tip.style.top = Math.max(8, my - tip.offsetHeight - 10) + "px";
    }
    const local = (e) => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
    canvas.addEventListener("pointerdown", (e) => {
      if (drag) return; // a second finger does not take over the drag
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: 0 };
      vX = vY = 0;
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener("pointermove", (e) => {
      const [mx, my] = local(e);
      if (!drag) { hover = pick(mx, my); showTip(hover, mx, my); return; }
      if (e.pointerId !== drag.id) return;
      const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      drag.x = e.clientX; drag.y = e.clientY; drag.moved += Math.abs(dx) + Math.abs(dy);
      if (drag.moved < 4) return;
      rotY += dx * 0.008; rotX += dy * 0.008; vY = dx * 0.008; vX = dy * 0.008;
      hover = -1; showTip(-1);
      canvas.classList.add("dragging");
    });
    canvas.addEventListener("pointerup", (e) => {
      if (!drag || e.pointerId !== drag.id) return;
      const click = drag.moved < 4;
      drag = null;
      canvas.classList.remove("dragging");
      if (!click) return;
      const [mx, my] = local(e), i = pick(mx, my);
      i >= 0 ? nodes[i].emit("tap") : cy.emit("tap");
    });
    canvas.addEventListener("pointercancel", () => { drag = null; canvas.classList.remove("dragging"); });
    // a mouse wheel or a trackpad pinch (which arrives as a wheel with ctrlKey) zooms towards the pointer
    canvas.addEventListener("wheel", (e) => {
      e.preventDefault();
      const [mx, my] = local(e), d = e.deltaY * (e.deltaMode === 1 ? 33 : 1);
      zoomBy(Math.exp(-d * (e.ctrlKey ? 0.01 : 0.0015)), mx, my);
      hover = -1; showTip(-1);
    }, { passive: false });
    canvas.addEventListener("pointerleave", () => { if (!drag) { hover = -1; showTip(-1); } });

    return {
      run(on) {
        if (on && !raf) { last = 0; fit(); raf = requestAnimationFrame(frame); }
        if (!on && raf) { cancelAnimationFrame(raf); raf = 0; hover = -1; showTip(-1); }
      },
      select(id, px) { sel = id == null ? -1 : at.get(id) ?? -1; shift = px; },
      pause(on) { still = on; },
      zoom(f) { zoomBy(f); },
      reset() { rotY = START[0]; rotX = START[1]; vX = vY = 0; zoomTo = 1; oxTo = oyTo = 0; },
    };
  }

  // a fixed arrangement: the root files at the centre, each top folder on its own side, each folder
  // a cluster around its index; then a seeded force layout lets links pull files towards each other
  function layout3d(ids, E, H) {
    const folder = (id) => id.split("/").slice(0, -1).join("/");
    const home = { "": [0, 0, 0] };
    const tops = [...new Set(ids.filter((id) => id.includes("/")).map((id) => id.split("/")[0]))].sort();
    tops.forEach((t, k) => {
      const a = (2 * Math.PI * k) / tops.length, top = [Math.sin(a) * 0.5, 0, Math.cos(a) * 0.5];
      home[t] = top;
      const subs = [...new Set(ids.map(folder).filter((f) => f.startsWith(t + "/")))].sort();
      subs.forEach((f, j) => {
        const b = (2 * Math.PI * j) / subs.length + k;
        home[f] = [top[0] * 1.6 + Math.cos(b) * 0.6, Math.sin(b) * 0.6, top[2] * 1.6];
      });
    });
    let seed = 7;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const anchor = ids.map((id) => home[folder(id)] || [0, 0, 0]);
    const P = anchor.map((h) => h.map((v) => v + (rnd() - 0.5) * 0.3));
    const springs = E.map(([a, b]) => [a, b, 0.25, 0.04]).concat(H.map(([a, b]) => [a, b, 0.3, 0.02]));
    const n = P.length, ROUNDS = 300;
    for (let round = 0; round < ROUNDS; round++) {
      const F = P.map(() => [0, 0, 0]);
      for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
        const d = [0, 1, 2].map((k) => P[i][k] - P[j][k]);
        const f = 0.0004 / Math.max(1e-4, d[0] * d[0] + d[1] * d[1] + d[2] * d[2]);
        for (let k = 0; k < 3; k++) { F[i][k] += d[k] * f; F[j][k] -= d[k] * f; }
      }
      for (const [a, b, len, s] of springs) {
        const d = [0, 1, 2].map((k) => P[b][k] - P[a][k]), l = Math.hypot(...d) || 1e-4, f = (s * (l - len)) / l;
        for (let k = 0; k < 3; k++) { F[a][k] += d[k] * f; F[b][k] -= d[k] * f; }
      }
      const cool = 1 - round / ROUNDS;
      P.forEach((p, i) => {
        const m = [0, 1, 2].map((k) => F[i][k] + (anchor[i][k] - p[k]) * 0.03);
        const len = Math.hypot(...m), cap = len > 0.05 ? 0.05 / len : 1;
        for (let k = 0; k < 3; k++) p[k] += m[k] * cap * cool;
      });
    }
    const mid = [0, 1, 2].map((k) => P.reduce((s, p) => s + p[k], 0) / n);
    P.forEach((p) => { for (let k = 0; k < 3; k++) p[k] -= mid[k]; });
    const r = Math.max(...P.map((p) => Math.hypot(...p)));
    return P.map((p) => p.map((v) => v / r));
  }
})();
</script>
"""


def title_of(path):
    m = FM.match(path.read_text(encoding="utf-8"))
    return (yaml.safe_load(m.group(1)) or {}).get("title", path.stem) if m else path.stem


def add_routing(copy):
    """Index files and AGENTS.md become routing nodes linked to what they list, so they join the force layout."""
    for f in sorted(copy.rglob("index.md")):
        text = FM.sub("", f.read_text(encoding="utf-8"), count=1)
        folder = f.parent.relative_to(copy).as_posix()
        start = "." if folder == "." else folder
        links = [m.group(1) for m in map(LINK.search, text.splitlines()) if m]  # the entry; the rests-on and used-by links that follow it are the files' own edges
        lines = "\n".join(f"- [{p}]({os.path.relpath(p.lstrip('/').replace('index.md', '_index.md'), start)})" for p in links)
        title = "index.md" if folder == "." else f"{folder}/"
        f.with_name("_index.md").write_text(f"---\ntype: Index\ntitle: {json.dumps(title)}\n---\n# {title}\n\n{lines}\n", encoding="utf-8")
        f.unlink()
    agents = copy / "AGENTS.md"
    text = agents.read_text(encoding="utf-8")
    assert "persona.md" in text and "index.md" in text, "AGENTS.md no longer names persona.md and index.md"
    agents.write_text(f"---\ntype: Router\ntitle: AGENTS.md\n---\n{text.rstrip()}\n\n## Routes to\n\n- [persona.md](persona.md)\n- [index.md](_index.md)\n", encoding="utf-8")


def main():
    use_when = {}
    with tempfile.TemporaryDirectory() as tmp:
        copy = pathlib.Path(tmp) / "bundle"
        copy.mkdir()
        for name in KIT:  # README.md and reindex.py in context/organisation/ are for people, not files of the kit
            src, skip = BUNDLE / name, shutil.ignore_patterns(".*", "README.md", "*.py", "__pycache__")
            shutil.copytree(src, copy / name, ignore=skip) if src.is_dir() else shutil.copy2(src, copy / name)
        edges = 0
        for f in copy.rglob("*.md"):
            text = f.read_text(encoding="utf-8")
            m = FM.match(text)
            try:
                fm = (yaml.safe_load(m.group(1)) or {}) if m else {}
            except YAMLError as e:
                sys.exit(f"{f.relative_to(copy)}: {e}; see context/organisation/README.md for the header")
            if fm.get("use_when"):
                use_when[f.relative_to(copy).with_suffix("").as_posix()] = fm["use_when"]
            deps = fm.get("depends_on")
            if not deps:
                continue
            lines = [f"- [{title_of(copy / d.lstrip('/'))}]({os.path.relpath(copy / d.lstrip('/'), f.parent)})" for d in deps]
            f.write_text(text.rstrip() + "\n\n## Depends on\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
            edges += len(deps)
        add_routing(copy)
        counts = generate_visualization(copy, OUT, bundle_name="Futures Friction Kit")
    kit = {"routing": ROUTING, "useWhen": use_when,
           "colours": {"ink": INK, "node": NODE, "blue": BLUE, "peach": PEACH, "pink": PINK, "line": LINE}}
    page = OUT.read_text(encoding="utf-8")
    template = (VIEWER / "reference_agent" / "viewer" / "templates" / "viz.html").read_text(encoding="utf-8")
    # anchors in the vendored template; if an upstream update moves them, fail rather than ship an unstyled page.
    # Counted in the template, because a file body may hold the same tag (the three horizons figure has its own
    # style element), and the template's head comes before the bundle data, so the first match is the anchor.
    page = page.replace("<title>OKF Bundle Viewer</title>", "", 1)  # replaced by HEAD, which names the kit
    for anchor, patch in (("</head>", HEAD + "\n" + FONT), ("</style>", THEME_CSS),
                          ("<script>\nwindow.BUNDLE_NAME", THEME_JS.replace("__KIT__", json.dumps(kit).replace("</", "<\\/")))):
        assert template.count(anchor) == 1, f"viewer template changed: {anchor!r} not found once"
        page = page.replace(anchor, patch + anchor, 1)
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {counts['concepts']} files, {counts['edges']} edges "
          f"({edges} depends_on entries), {counts['bytes'] // 1024} KB")


if __name__ == "__main__":
    main()
