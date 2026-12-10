// The kit over MCP: a stateless Streamable HTTP server, run as a Cloudflare Worker, that serves what
// build/release.py writes to skills.json; nothing in this file is specific to the kit.
//
// It speaks two eras of the protocol. Revision 2026-07-28 carries its metadata on every request and gets the
// Skills extension (io.modelcontextprotocol/skills) as well as tools. Clients on 2025-11-25, 2025-06-18 or
// 2025-03-26 open with initialize, as most chat apps still do, and get the same tools and resources without skills.
// The tools are for those apps: most of them cannot load skills from a server, but every one can call a tool.
//
// Written against https://modelcontextprotocol.io/specification/2026-07-28 (and its Versioning page on serving
// both eras) and https://modelcontextprotocol.io/extensions/skills/overview. Check a change with
// build/mcp_check.py, and with the official suite:  npx @modelcontextprotocol/conformance server --url <address>
import DATA from "./skills.json";
import GRAPH from "./graph.html"; // the kit drawn as a graph, shown to a browser that opens the address
import OG from "./og.png"; // the preview card a shared link shows, named in the graph page's og:image
import ICON from "./favicon.svg"; // the icon for the tab and for apps that list the connector

const VERSION = "2026-07-28";
const LEGACY = ["2025-11-25", "2025-06-18", "2025-03-26"]; // newest first; a legacy client asking for another gets the first
const META = "io.modelcontextprotocol/";
const SERVER_INFO = { name: DATA.name, version: DATA.version, ...(DATA.icons && { icons: DATA.icons }) };
const SERVER = { [META + "serverInfo"]: SERVER_INFO };
const CACHE = { ttlMs: 300000, cacheScope: "public" }; // the files change only when the Worker is deployed again
const SKILLS = new Map(DATA.skills.map((s) => [s.uri, s]));
const mime = (uri) => (uri.endsWith(".md") ? "text/markdown" : "text/plain");

// the kit by its own paths (canon/methods/backcasting.md), taken from the skills' files; a file served in two skills,
// such as an index, is the same text in both
const KIT = new Map();
for (const [uri, text] of Object.entries(DATA.files)) {
  const path = uri.split("/").slice(3).join("/");
  if (path !== "SKILL.md") KIT.set(path, text);
}
const field = (text, key) => (new RegExp(`^${key}: (.*)$`, "m").exec(text.split("\n---\n")[0])?.[1] ?? "").replace(/^["']|["']$/g, "");

class RpcError extends Error {
  constructor(code, message, status = 200, data) { super(message); Object.assign(this, { code, status, data }); }
}
const unknown = (what, uri) => new RpcError(-32602, `${what} ${uri}`, 200, { uri });
const onePage = (p) => { if (p.cursor !== undefined) throw new RpcError(-32602, "Invalid cursor: this list has one page"); };

// ---------- tools ----------

const kitPath = (s) => String(s ?? "").trim().replace(/^\/+|\/+$/g, "");
const text = (t, isError = false) => ({ content: [{ type: "text", text: t }], ...(isError && { isError: true }) });
const TOOLS = {
  start: () => text(DATA.start.intro + DATA.start.files.map((p) => `\n\n<!-- /${p} -->\n\n${KIT.get(p)}`).join("")),
  read_index: (a) => {
    const folder = kitPath(a.folder).replace(/\/?index\.md$/, ""), path = folder ? `${folder}/index.md` : "index.md";
    return KIT.has(path) ? text(`<!-- /${path} -->\n\n${KIT.get(path)}`)
      : text(`No index at /${path}. Folders with an index: ${[...KIT.keys()].filter((k) => k.endsWith("index.md"))
        .map((k) => "/" + k.slice(0, -"index.md".length)).join(", ")}`, true);
  },
  read_file: (a) => {
    let path = kitPath(a.path);
    if (path && !path.endsWith(".md") && !path.endsWith(".txt")) path += ".md";
    return KIT.has(path) ? text(`<!-- /${path} -->\n\n${KIT.get(path)}`)
      : text(`No file at /${path} in the kit. Find files through an index with read_index, or with search.`, true);
  },
  search: (a) => {
    const words = String(a.query ?? "").toLowerCase().match(/[\p{L}\p{N}]{3,}/gu) ?? [];
    const hits = [];
    for (const [path, t] of KIT) {
      if (path.endsWith("index.md") || !path.endsWith(".md")) continue;
      const title = field(t, "title").toLowerCase(), use = field(t, "use_when").toLowerCase(), desc = field(t, "description").toLowerCase();
      const body = t.toLowerCase();
      const score = words.reduce((s, w) => s + 4 * title.includes(w) + 2 * use.includes(w) + desc.includes(w)
        + Math.min(3, body.split(w).length - 1) / 3, 0);
      if (score > 0) hits.push([score, path, t]);
    }
    hits.sort((x, y) => y[0] - x[0] || x[1].localeCompare(y[1]));
    if (!hits.length) return text("No file matches. Start from an index with read_index, for example canon/methods or context/sector.");
    return text(hits.slice(0, 8).map(([, p, t]) => `- /${p}: ${field(t, "title")}. Open it when ${field(t, "use_when") || field(t, "description")}`)
      .join("\n") + "\n\nRead a file with read_file and its path.");
  },
};
function callTool(p) {
  const tool = DATA.tools.find((t) => t.name === p.name);
  if (!tool) throw new RpcError(-32602, `Unknown tool: ${p.name}`);
  return TOOLS[p.name](p.arguments ?? {});
}
const toolList = () => DATA.tools.map(({ name, title, description, inputSchema }) =>
  ({ name, title, description, inputSchema, annotations: { readOnlyHint: true, openWorldHint: false } }));

// ---------- methods ----------

const resourceList = () => DATA.skills.map((s) => ({ uri: s.uri, name: s.frontmatter.name, description: s.frontmatter.description,
  mimeType: "text/markdown", size: s.resources.find((r) => r.uri === s.uri).size })); // only the SKILL.md files, so a picker stays short
const readResource = (p) => {
  if (typeof p.uri !== "string" || !Object.hasOwn(DATA.files, p.uri)) throw unknown("Resource not found:", p.uri);
  return { contents: [{ uri: p.uri, mimeType: mime(p.uri), text: DATA.files[p.uri] }] };
};

const MODERN = {
  "server/discover": () => ({
    supportedVersions: [VERSION, ...LEGACY],
    capabilities: { tools: {}, resources: {}, extensions: { [META + "skills"]: {} } },
    instructions: DATA.instructions,
    ttlMs: 3600000, cacheScope: "public",
  }),
  "skills/list": (p) => (onePage(p), { skills: DATA.skills, ...CACHE }),
  "skills/get": (p) => {
    if (!SKILLS.has(p.uri)) throw unknown("No skill is served at", p.uri);
    return { skill: SKILLS.get(p.uri), ...CACHE };
  },
  "tools/list": (p) => (onePage(p), { tools: toolList(), ...CACHE }),
  "tools/call": (p) => callTool(p),
  "resources/list": (p) => (onePage(p), { resources: resourceList(), ...CACHE }),
  "resources/templates/list": (p) => (onePage(p), { resourceTemplates: [], ...CACHE }),
  "resources/read": (p) => ({ ...readResource(p), ...CACHE }),
};

const OLD = { // the methods a client before 2026-07-28 uses, in that era's shapes
  initialize: (p) => ({
    protocolVersion: LEGACY.includes(p.protocolVersion) ? p.protocolVersion : LEGACY[0],
    capabilities: { tools: {}, resources: {} },
    serverInfo: SERVER_INFO,
    instructions: DATA.instructions,
  }),
  ping: () => ({}),
  "tools/list": (p) => (onePage(p), { tools: toolList() }),
  "tools/call": (p) => callTool(p),
  "resources/list": (p) => (onePage(p), { resources: resourceList() }),
  "resources/templates/list": (p) => (onePage(p), { resourceTemplates: [] }),
  "resources/read": (p) => readResource(p),
};

// a header value the client had to encode, as =?base64?...?=, compares by what it decodes to
function decoded(value) {
  const m = /^=\?base64\?(.*)\?=$/.exec(value ?? "");
  if (!m) return value;
  try { return new TextDecoder("utf-8", { fatal: true }).decode(Uint8Array.from(atob(m[1]), (c) => c.charCodeAt(0))); }
  catch { return null; }
}

function handle(request, msg) {
  const params = msg.params ?? {}, meta = params._meta ?? {}, header = (n) => request.headers.get(n);
  const mismatch = (text) => new RpcError(-32020, "Header mismatch: " + text, 400);
  const version = meta[META + "protocolVersion"], sent = header("MCP-Protocol-Version");
  // the era is the request's: modern requests carry their version in _meta; legacy ones never do
  if (version === undefined && (msg.method === "initialize" || !sent || LEGACY.includes(sent))) {
    if (!Object.hasOwn(OLD, msg.method)) throw new RpcError(-32601, "Method not found: " + msg.method, 404);
    return OLD[msg.method](params);
  }
  const caps = meta[META + "clientCapabilities"];
  if (!sent) throw mismatch("the MCP-Protocol-Version header is missing");
  if (typeof version !== "string" || !caps || typeof caps !== "object") {
    throw new RpcError(-32602, "Invalid params: _meta must carry the protocol version and the client capabilities", 400);
  }
  if (sent !== version) throw mismatch("MCP-Protocol-Version does not match the request body");
  if (version !== VERSION) throw new RpcError(-32022, "Unsupported protocol version", 400, { supported: [VERSION, ...LEGACY], requested: version });
  if (header("Mcp-Method") !== msg.method) throw mismatch("Mcp-Method is missing or does not match the request body");
  const named = { "resources/read": params.uri, "tools/call": params.name }[msg.method];
  if (named !== undefined && decoded(header("Mcp-Name")) !== named) throw mismatch("Mcp-Name is missing or does not match the request body");
  if (!Object.hasOwn(MODERN, msg.method)) throw new RpcError(-32601, "Method not found: " + msg.method, 404);
  return { resultType: "complete", ...MODERN[msg.method](params), _meta: SERVER };
}

const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
const failed = (e, id) => {
  if (!(e instanceof RpcError)) e = new RpcError(-32603, "Internal error", 500);
  const error = { code: e.code, message: e.message, ...(e.data && { data: e.data }) };
  return json(e.status, { jsonrpc: "2.0", ...(id !== undefined && { id }), error });
};

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    // the bare address is the endpoint, and /mcp stays an alias; with a KEY set, the address itself is the secret
    const base = env.KEY ? `/${env.KEY}` : "", path = url.pathname.replace(/\/+$/, "");
    const asset = { "/og.png": [OG, "image/png"], "/favicon.svg": [ICON, "image/svg+xml"] }[path]; // public, also with a KEY
    if (asset && request.method === "GET") return new Response(asset[0], { headers: { "Content-Type": asset[1], "Cache-Control": "public, max-age=86400" } });
    if (path !== base && path !== `${base}/mcp`) return new Response("Not found\n", { status: 404 });
    // a browser asking for a page gets the graph; an AI tool asks for JSON or an event stream, never HTML
    if (request.method === "GET" && (request.headers.get("Accept") ?? "").includes("text/html")) {
      return new Response(GRAPH, { headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=300" } });
    }
    // no stream to open (GET) and no session to end (DELETE), in either era
    if (request.method !== "POST") return new Response(null, { status: 405, headers: { Allow: "POST" } });
    const origin = request.headers.get("Origin"); // sent by browsers only; Claude and other clients call from their own servers
    if (origin && origin !== url.origin) return failed(new RpcError(-32600, "Origin not allowed", 403));
    let msg;
    try { msg = await request.json(); } catch { return failed(new RpcError(-32700, "Parse error", 400)); }
    if (!msg || msg.jsonrpc !== "2.0" || typeof msg.method !== "string") return failed(new RpcError(-32600, "Invalid request", 400));
    if (msg.id === undefined) return new Response(null, { status: 202 }); // a notification: accepted, nothing to answer
    try { return json(200, { jsonrpc: "2.0", id: msg.id, result: handle(request, msg) }); } catch (e) { return failed(e, msg.id); }
  },
};
