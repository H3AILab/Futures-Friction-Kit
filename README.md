<h1><img src="assets/logo.svg" alt="" height="40" align="top"> Futures Friction Kit</h1>

Most AI tools are built to remove friction: a question goes in and an answer comes out. The Futures Friction Kit adds friction on purpose. It is a free knowledge kit that turns the AI assistant a media organisation already uses into a thinking partner for its innovation work, one that pauses before it answers. It draws on the foresight methodology of the Copenhagen Institute for Futures Studies (CIFS) and on other expert knowledge of media and technology. When someone brings it a plan or an idea, the assistant first helps them find the assumption about the future that the idea depends on, and then tests the idea against the different futures that could follow. It never says which future will arrive, and it leaves the ideas and the writing to the people whose decision it is.

<img src="assets/logos.png" alt="Developed by the Copenhagen Institute for Futures Studies, as part of AI Medialab Denmark, funded by the Google News Initiative." width="100%">

## Install

There are four ways to add the kit to the AI you already use. The content is the same on every route; what differs is how your AI reaches it. Whichever you choose, the first reply should introduce itself as your Futures Friction Assistant.

<table>
<tr>
<td colspan="2" valign="top">

**Recommended**

### Connector (MCP)

The best experience: your AI reads the whole kit live and opens exactly the files a question needs. It takes about two minutes to set up and needs no sign-in. This is the address:

```text
https://mcp.mediafuturesfriction.com/
```

</td>
</tr>
<tr>
<td width="50%" valign="top">

**In an app**

1. In your AI's settings, open the connectors and add a custom connector.
2. Paste the address. Choose no sign-in if you are asked.
3. Start a new chat and write "Use the Futures Friction Kit".

</td>
<td width="50%" valign="top">

**In a terminal**

1. Open your coding agent, in the terminal or in your code editor.
2. Ask it to add the kit, with the address in your request: "Add the MCP server (the address) as futures-friction-kit (HTTP, no sign-in)".
3. Start a new session and write "Use the Futures Friction Kit".

</td>
</tr>
<tr>
<td colspan="2" valign="top">

To check that it works, ask "Can you tell me where you have this information from?" The answer should name the Futures Friction Kit. On a work account, an admin may have to add the connector for you. What they need to know: it needs no sign-in, its four tools only read (`start`, `read_index`, `read_file`, `search`), and the server's code, in the `mcp` folder on this page, stores nothing.

</td>
</tr>
</table>

<table>
<tr>
<td width="33%" valign="top">

**If you can't add connectors**

### Skill

One zip, added where your AI keeps its skills. It performs much like the connector.

1. Download [`futures-friction-kit-skill.zip`](installation-options/futures-friction-kit-skill.zip?raw=true).
2. Add it as a skill. In Claude, upload the zip as a skill in the settings. In a tool that reads skills from a folder on your computer, such as Claude Code, unzip it into that folder, `.claude/skills/`.
3. Describe a decision you face. The kit loads by itself.

A one-page [setup guide](installation-options/setup-guide-skill.pdf) shows the steps.

In a tool that works in a folder on your computer, also when that folder is an Obsidian vault, this is the route on which the assistant can save what it learns about your organisation.

</td>
<td width="33%" valign="top">

**If you're on a free plan**

### Lite kit

Four files you add to a project, for assistants that limit uploads. It works, but it is a lighter experience than the connector.

1. Download [`futures-friction-kit-lite.zip`](installation-options/futures-friction-kit-lite.zip?raw=true) and unzip it. Its `Read this` folder holds a one-page setup guide.
2. Create a project in your AI assistant.
3. From the folder `Upload this to your AI`, paste the text of `instructions (copy this).md` into the project's instructions, and upload `persona.md`, `canon.md` and `context.md`.
4. Describe a decision you face.

</td>
<td width="33%" valign="top">

**If you have a custom set-up**

### Full kit

Every file of the kit, for code editors, the terminal or your own tools, and the place to start if you want to adapt it.

1. On this page choose **Code**, then **Download ZIP**, and unzip it. Or fork the repository.
2. In a project, paste all the text of `AGENTS.md` into the project's instructions, since an uploaded file is only read when the assistant goes looking for it. Then upload `persona.md`, `index.md` and the folders `canon` and `context`. In a tool that works in a folder, have it read `AGENTS.md` first.
3. Describe a decision you face.

The rest of the download is for you and not for the assistant.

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
└── organisation/          for your organisation's own files; its README says how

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
└── evals.json             the tests the assistant is checked against; run them yourself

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

### Test the assistant yourself

`evals/evals.json` holds the tests the assistant is checked against: 54 short conversations, each with the checks a good reply must pass, such as never saying which future will arrive. The file starts with how to run them. Use them to see whether the kit works in your own AI tool, or to check your own changes before you share them.

## Add your organisation's own context

The kit arrives knowing futures methods and the media sector, and nothing about the organisation it is used in. Its questions become more specific once it knows what that organisation is and does today: its products and audiences, how it earns its money, the systems it depends on, and what earlier projects found. Plans and targets are a different thing. They belong in the conversation, where the assistant tests them, and not among the facts.

How you add it depends on how you installed the kit.

<table>
<tr>
<td width="33%" valign="top">

**Skill, in a tool that works in a folder**

### The assistant keeps it

There is nothing to set up.

1. Tell the assistant about your organisation, or hand it a document, in the middle of any conversation.
2. It writes down what describes your organisation, with every detail you gave it, as files in a folder called `organisation`, and tells you in one line what it kept.
3. From then on it reads that folder before anything else.

The folder sits next to your own work and not inside the kit, so replacing the kit with a newer copy never touches it. Each file is marked as written by an AI, with the date, so nobody mistakes it for something a person has checked.

You can also put files into `organisation` yourself and ask the assistant to take them in. `reindex.py`, which comes with the skill, keeps the folder's list and names any PDF or Word document that has not yet been written down.

</td>
<td width="33%" valign="top">

**Connector, Lite kit, or the skill in a chat app**

### You bring it along

1. Upload your documents to the project where you use the kit, or attach them to a conversation.
2. Say in a sentence what they are.

The assistant cannot save anything here: it knows what you have uploaded and nothing more. What you add to a project is there for every conversation in it; what you attach to one conversation ends with it.

</td>
<td width="33%" valign="top">

**Full kit, in a copy of your own**

### You build it in

The kit has a folder for this, `context/organisation`, with a short README that gives the steps.

1. Write one subject per file, as Markdown, with a lowercase file name joined by hyphens, such as `audiences.md`, beginning with the header shown below.
2. Run `python3 context/organisation/reindex.py` to rebuild the folder's index, which the assistant reads before anything else.
3. To see your files in the graph, run `python3 graph/graph.py` and open `graph/graph.html`.

In a tool that works in the folder, the assistant can do all three for you. A fork on GitHub is public, so keep these files in a private copy.

</td>
</tr>
</table>

For a copy of your own, this is the header of a file in `context/organisation`:

```yaml
---
type: Context
title: Audiences
description: One sentence stating what is the case.
status: stable
---
```

A plan, a draft, or anything you ask the assistant not to keep stays in the conversation. Share only what your organisation allows you to put into your AI tool.

## Licence

Everything in the kit written by CIFS is licensed under CC BY-NC 4.0: you may use, adapt, fork and share it free of charge, with credit, as long as an adaptation does not present itself as the official kit. Selling the kit or an adapted version, or charging for access to it, requires prior written permission from CIFS. Files drawn from others' reports, essays and articles keep their authors' terms. The full terms are in `LICENCE.txt` in the kit.
