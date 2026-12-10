# Your organisation's own files

This folder is for what your organisation is and does today: its products and audiences, how it earns its money, the systems it depends on, and what earlier projects found, with the conditions they depended on. The assistant reads it before anything else, and its questions become more specific. Plans and targets do not belong here; bring them to the conversation, where the assistant tests them.

## Add a file

Write one subject per file, as Markdown, with a lowercase name joined by hyphens, such as `audiences.md`. Begin it with this header, then write the subject in full, in your own terms, and end with a line saying where the material came from:

```yaml
---
type: Context
title: Audiences
description: One sentence stating what is the case.
status: stable
---
```

You may add `use_when:`, saying when the assistant should open the file, and `depends_on:`, a list of the kit files it rests on, such as `/canon/methods/three-horizons.md`.

A PDF or a Word document can sit here too, but the assistant finds only `.md` files. Write down what it holds in an `.md` file whose last line names the document.

## Rebuild the index

After adding or changing a file, run this from the kit's folder:

```
python3 context/organisation/reindex.py
```

It checks every header and rewrites `index.md`, the list the assistant reads. If a header is wrong, it says what to put right and changes nothing. It also names any document that has not yet been written down. It needs nothing but Python.

## See your files in the graph

Only the full kit, downloaded or forked from GitHub, has the graph. There, draw it again so that your files appear in it:

```
python3 graph/graph.py
```

Then open `graph/graph.html` in your browser. Like the index, it needs nothing but Python.

## Let the assistant do it

In a tool that works in this folder, tell the assistant about your organisation or hand it a document, and ask it to keep what matters. It writes each file in full as above, adds `generated: { by: futures-friction-assistant/<model>, at: <time> }` to the header to show that no person has checked it, rebuilds the index, and tells you in one line what it kept. A file you write yourself has no `generated` line.

Share only what your organisation allows you to put into your AI tool. A fork on GitHub is public, so keep these files in a private copy.
