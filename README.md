<h1><img src="assets/logo.svg" alt="" height="40" align="top"> Futures Friction Kit</h1>

Most AI tools are built to remove friction: a question goes in and an answer comes out. The Futures Friction Kit adds friction on purpose. It is a free knowledge kit that turns the AI assistant a media organisation already uses into a thinking partner for its innovation work, one that pauses before it answers. It draws on the foresight methodology of the Copenhagen Institute for Futures Studies (CIFS) and on other expert knowledge of media and technology. When someone brings it a plan or an idea, the assistant first helps them find the assumption about the future that the idea depends on, and then tests the idea against the different futures that could follow. It never says which future will arrive, and it leaves the ideas and the writing to the people whose decision it is.

<img src="assets/logos.png" alt="Developed by the Copenhagen Institute for Futures Studies, as part of AI Medialab Denmark, funded by the Google News Initiative." width="100%">

## Install

There are three ways to add the kit to the AI you already use. The content is the same on every route; what differs is how your AI reaches it, and how reliably it serves the kit's intended use. Whichever you choose, the first reply should introduce itself as your Futures Friction Assistant.

### Connector (MCP), recommended

The best experience: your AI reads the whole kit live and opens exactly the files a question needs. It takes about two minutes to set up and needs no sign-in. This is the address:

```text
https://mcp.mediafuturesfriction.com/
```

1. In your AI's settings, open the connectors and add a custom connector.
2. Paste the address. Choose no sign-in if you are asked.
3. Start a new chat and write "Use the Futures Friction Kit".

### Connector in a terminal

In a coding agent, in the terminal or in your code editor, paste this request:

```text
Add the MCP server https://mcp.mediafuturesfriction.com/ as futures-friction-kit (HTTP, no sign-in)
```

Then start a new session and write "Use the Futures Friction Kit".

To check that either works, ask "Can you tell me where you have this information from?" The answer should name the Futures Friction Kit. On a work account, an admin may have to add the connector for you. What they need to know: it needs no sign-in, its four tools only read (`start`, `read_index`, `read_file`, `search`), and the server's code, in the `mcp` folder on this page, stores nothing.

<table>
<tr>
<td width="50%" valign="top">

### Skill, if you can't add connectors

One zip, added where your AI keeps its skills. It performs much like the connector.

1. Download [`futures-friction-kit-skill.zip`](installation-options/futures-friction-kit-skill.zip?raw=true).
2. Add it as a skill. In Claude, upload the zip as a skill in the settings. In a tool that reads skills from a folder on your computer, such as Claude Code, unzip it into that folder, `.claude/skills/`.
3. Start a new chat and write "Use the Futures Friction Kit". In Claude Code you can also type `/futures-friction-kit`.

A one-page [setup guide](installation-options/setup-guide-skill.pdf) shows the steps.

</td>
<td width="50%" valign="top">

### Lite kit, if you're on a free plan

Four files you add to a project, for assistants that limit uploads. It works, but it is a lighter experience than the connector.

1. Download [`futures-friction-kit-lite.zip`](installation-options/futures-friction-kit-lite.zip?raw=true) and unzip it. Its `Read this` folder holds a one-page setup guide.
2. Create a project in your AI assistant.
3. From the folder `Upload this to your AI`, paste the text of `instructions (copy this).md` into the project's instructions, and upload `persona.md`, `canon.md` and `context.md`.
4. Describe a decision you face.

</td>
</tr>
</table>

AI tools change quickly. If a step does not match what you see, ask your AI.

## What is in the kit

The kit is a folder of plain text files, built on version 0.3 of the [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md), an open format for knowledge that people and AI can both read. Every one of the files can be opened and read on this page. It is arranged so that an AI opens only what a question needs: every folder has an index with one line for each file, and every file begins with a short header that says what kind of knowledge it holds, the claim it makes, when it helps and what it rests on.

```text
AGENTS.md                  what the assistant reads first: what to open, and when
persona.md                 who the assistant is and how it works
index.md                   the map of everything below
canon/                     how CIFS thinks
├── principles/
├── methods/
└── concepts/
context/                   what the world and the sector look like
├── megatrends/
├── signals/
├── sector/                what media organisations told us in interviews
└── organisation/          for your organisation's own files (beta); its README says how

installation-options/      the same kit, packaged
├── futures-friction-kit-skill.zip   as a skill; also holds reindex.py, the kit's one script,
│                                    which rebuilds the index of your organisation's files
├── setup-guide-skill.pdf            the skill's one-page setup guide
└── futures-friction-kit-lite.zip    in four files with a one-page setup guide, for assistants
                                     that limit uploads

mcp/                       the MCP server, which Cloudflare runs from this folder

graph/
├── graph.html             the kit drawn as a graph: download it and open it in a browser
├── graph.py               draws graph.html again, with your own files; needs only Python
├── okf_viewer/            the viewer it draws with
└── apache-licence.md      the licence of the viewer the page is built upon

evals/
└── evals.json             tests to check that a changed kit still holds to its principles

assets/                    the pictures on this page

README.md                  this page
LICENCE.txt                what you may do with the kit
```

### Explore the kit as a graph

<img src="assets/graph.png" alt="The graph page: the kit drawn as a dot for every file and a line for every link, with a search field, a type filter, two views, and buttons to zoom and to pause the turning" align="right" width="46%">

The graph draws the whole kit: a dot for every file and a line for every link. Use it to see how the kit is built, and to read any file as your assistant will read it.

- **Red dots** are the files the assistant finds its way by: `AGENTS.md`, `persona.md` and the indexes. **Dark dots** are the knowledge they lead to.
- **Lines** join an index to the files it lists, and a file to the files it rests on.
- **To explore**, drag to turn, scroll to zoom, and search or filter by type. Hover over a dot to light up its links; click it to read the file.

Open the [live graph](https://mcp.mediafuturesfriction.com), or download `graph/graph.html` and open it in your browser.

<br clear="right">

## Add your organisation's own context (beta)

The assistant's questions become more specific once it knows what your organisation is and does today: its products and audiences, how it earns its money, the systems it depends on, and what earlier projects found. This beta feature helps you do that, and it is where we see the future of contextual knowledge work going; however, it is not what this kit was designed and tested to do.

It does not work with the connector, the Lite kit or the skill in a chat app. There the assistant keeps nothing between conversations; it only reads what you upload or attach.

It works in two set-ups.

<table>
<tr>
<td width="50%" valign="top">

### The skill, in a tool that works in a folder

The assistant keeps it, and there is nothing to set up. This works in a tool such as Claude Code, also when the folder is an Obsidian vault.

1. Tell the assistant about your organisation, or hand it a document, in the middle of any conversation.
2. It writes down what describes your organisation, with every detail you gave it, as files in a folder called `organisation`, and tells you in one line what it kept.
3. From then on it reads that folder before anything else.

You can also put files into `organisation` yourself and ask the assistant to take them in. `reindex.py`, which comes with the skill, keeps the folder's list and names any PDF or Word document that has not yet been written down.

</td>
<td width="50%" valign="top">

### The full kit, in a copy of your own

You build it in, in the folder `context/organisation`, whose README gives the steps.

1. Choose **Code**, then **Download ZIP**, on this page. Use it in a tool that works in a folder, reading `AGENTS.md` first.
2. Write one subject per Markdown file, named like `audiences.md`, starting with the header shown below.
3. Run `python3 context/organisation/reindex.py` to rebuild the index the assistant reads first.
4. Run `python3 graph/graph.py` and open `graph/graph.html` to see your files in the graph. Both scripts need only Python.

In a tool that works in the folder, the assistant can do steps 2 to 4 for you.

</td>
</tr>
</table>

This is the header of a file in `context/organisation`:

```yaml
---
type: Context
title: Audiences
description: One sentence stating what is the case.
status: stable
---
```

Share only what your organisation allows you to put into your AI tool.

## Privacy policy

This policy covers the kit's connector, the MCP server at `https://mcp.mediafuturesfriction.com`, run by the Copenhagen Institute for Futures Studies (CIFS). Last updated 11 December 2026.

- **What the server receives.** When your AI assistant uses the kit, it asks the server for the kit's own files: which index or file to read, or which words to search for. Your assistant chooses those words, and they may echo words from your question. Nothing else from your conversation reaches the server: not your messages, your documents or your account.
- **No sign-in and no personal data.** The connector needs no account, sets no cookies and asks for no personal information.
- **Nothing stored.** The server keeps no record of requests: it answers each one and keeps nothing. Its code is public, in the `mcp` folder of this repository.
- **Hosting.** The server runs on Cloudflare, which processes technical connection data, such as IP addresses, to deliver and protect the service, under [Cloudflare's privacy policy](https://www.cloudflare.com/privacypolicy/).
- **Your own material.** What you share with your AI assistant, including your organisation's own material, stays with that assistant and is governed by its provider's terms, not by this kit.
- **Questions.** Write to [h3ailab@cifs.dk](mailto:h3ailab@cifs.dk).

## Licence

Everything in the kit written by CIFS is licensed under CC BY-NC 4.0: you may use, adapt, fork and share it free of charge, with credit, as long as an adaptation does not present itself as the official kit. Selling the kit or an adapted version, or charging for access to it, requires prior written permission from CIFS. Files drawn from others' reports, essays and articles keep their authors' terms. The full terms are in `LICENCE.txt` in the kit.
