<h1><img src="assets/logo.svg" alt="" height="40" align="top"> Futures Friction Kit</h1>

Most AI tools are built to remove friction: a question goes in and an answer comes out. The Futures Friction Kit adds friction on purpose. It is a free knowledge kit that turns the AI assistant a media organisation already uses into a thinking partner for its innovation work, one that pauses before it answers. It draws on the foresight methodology of the Copenhagen Institute for Futures Studies (CIFS) and on other expert knowledge of media and technology. When someone brings it a plan or an idea, the assistant first helps them find the assumption about the future that the idea depends on, and then tests the idea against the different futures that could follow. It never says which future will arrive, and it leaves the ideas and the writing to the people whose decision it is.

<img src="assets/logos.png" alt="Developed by the Copenhagen Institute for Futures Studies, as part of AI Medialab Denmark, funded by the Google News Initiative." width="100%">

## Install

- **MCP**: connect your AI assistant to the kit online. Not available yet.
- **Skill**: for Claude and other AI tools that read skills.
- **Manual**: for any AI assistant with projects and file upload.

If your AI tool works in a folder on your computer, such as Claude Code, install the skill, also when that folder is an Obsidian vault. It is the only setup in which the assistant can save what it learns about your organisation, and `reindex.py`, the script that keeps those files listed, comes with it. The files on this page are the same kit laid open, for reading and for the manual route.

### Skill

1. On this page open the `installation-options` folder and download `futures-friction-kit-skill.zip`.
2. Add it to your AI tool as a skill. In Claude, upload the zip as a skill in the settings. In a tool that reads skills from a folder on your computer, such as Claude Code, unzip it into that folder, `.claude/skills/`.
3. Describe a decision you face. The kit loads by itself.

### Manual

1. On this page choose **Code**, then **Download ZIP**, and unzip it.
2. Create a project in your AI assistant.
3. Copy all the text of `AGENTS.md` and paste it into the project's instructions. It tells the assistant what to read and when, and an uploaded file is only read when the assistant goes looking for it.
4. Upload `persona.md`, `index.md` and the folders `canon` and `context`. The rest of the download, this README and the folders `graph` and `installation-options`, is for you and not for the assistant.
5. Describe a decision you face.

If your assistant limits how many files you can upload, download `futures-friction-kit-lite.zip` from the `installation-options` folder instead. Its `Read this` folder holds a one-page setup guide; from `Upload this to your AI`, paste the text of `instructions (copy this).md` as the instructions and upload `persona.md`, `canon.md` and `context.md`.

The logic of your AI system might change. If a step does not match, ask your AI.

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
└── organisation/          empty, reserved for an organisation's own files

installation-options/      the same kit, packaged
├── futures-friction-kit-skill.zip   as a skill; also holds reindex.py, the kit's one script,
│                                    which rebuilds the index of your organisation's files
└── futures-friction-kit-lite.zip    in three files, for assistants that limit uploads

mcp/                       the MCP server, which Cloudflare runs from this folder

graph/
├── graph.html             the kit drawn as a graph: download it and open it in a browser
└── apache-licence.md      the licence of the viewer the page is built upon

README.md                  this page
LICENCE.txt                what you may do with the kit
```

### Explore the kit as a graph

<img src="assets/graph.png" alt="The graph page: the kit drawn as a dot for every file and a line for every link, with a search field, a type filter, two views, and buttons to zoom and to pause the turning" align="right" width="46%">

`graph.html`, in the `graph` folder, is the whole kit as one interactive graph: some 140 files, with every relationship between them drawn as a line. It shows how the kit is built, and it lets you read any file exactly as your assistant will read it, before you hand the kit over.

- **Nodes** are files. The red ones are the routing layer the assistant navigates by: `AGENTS.md`, `persona.md` and the indexes. The dark ones are the knowledge they lead to.
- **Lines** are the relationships the kit declares: an index listing a file, or a file naming another under `depends_on` in its header because it rests on it.
- **Views**: the page opens in 3D, with `canon` and `context` on opposite sides and each folder clustered around its index. Switch to Force to lay the same graph out flat.
- **Controls**: drag to turn, scroll to zoom, search for a file and pick it from the list, or filter by type. Hover over a node to light up what it is linked to. Click it and the file opens beside the graph.

To start exploring, download `graph.html` and open it in your browser. A good first move is to search for a method you know and follow its lines to the concepts it rests on. There is nothing to install; the page needs an internet connection for the libraries it loads.

<br clear="right">

## Add your organisation's own context

The kit arrives knowing futures methods and the media sector, and nothing about the organisation it is used in. Its questions become more specific once it knows what that organisation is and does today: its products and audiences, how it earns its money, the systems it depends on, and what earlier projects found. Plans and targets are a different thing. They belong in the conversation, where the assistant tests them, and not among the facts.

**If you installed the skill in a tool that works in a folder on your computer**, such as Claude Code, there is nothing to set up. Tell the assistant about your organisation, or hand it a document, in the middle of any conversation. It writes down what describes your organisation, with every detail you gave it, as files in a folder called `organisation`, and it tells you in one line what it kept. It keeps that folder next to your own work and not inside the kit, so replacing the kit with a newer copy never touches it. Each file is marked as written by an AI, with the date, so nobody mistakes it for something a person has checked. A plan, a draft, or anything you ask it not to keep stays in the conversation.

**If you installed it any other way**, upload your documents to the same project as the kit, or attach them to a conversation, and say in a sentence what they are. The assistant cannot save anything here, so it knows what you have uploaded and nothing more.

Share only what your organisation allows you to put into your AI tool.

## Licence

The assistant instructions are licensed under CC BY-NC 4.0: you may use and adapt them and share them free of charge, with credit. Selling the kit or an adapted version, or charging for access to it, requires prior written permission from CIFS. Reports, extracts and interview material have their own terms. The full terms are in `LICENCE.txt` in the kit.
