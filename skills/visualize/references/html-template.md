# HTML Artifact Template

Copy this skeleton and fill it in. Self-contained: one CSS block, Mermaid from CDN.
No other scripts, no build steps, no assets.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<script type="module">
  import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
  mermaid.initialize({ startOnLoad: true, theme: "dark", flowchart: { curve: "basis" } });
</script>
<style>
  :root { --bg:#0f1117; --panel:#181b24; --text:#e6e8ee; --muted:#9aa3b2;
          --accent:#6ea8fe; --ok:#4ade80; --warn:#fbbf24; --bad:#f87171;
          --border:#2a2f3d; }
  * { box-sizing: border-box; }
  body { margin:0; padding:2rem 1.5rem 3rem; background:var(--bg); color:var(--text);
         font:16px/1.5 system-ui, "Segoe UI", sans-serif; }
  .wrap { max-width:1100px; margin:0 auto; }
  header h1 { margin:0 0 .3rem; font-size:1.7rem; }
  header p.gist { margin:0 0 .8rem; color:var(--muted); font-size:1.05rem; }
  .badges span { display:inline-block; background:var(--panel); border:1px solid var(--border);
                 border-radius:999px; padding:.15rem .7rem; margin-right:.4rem; font-size:.85rem;
                 color:var(--muted); }
  section { background:var(--panel); border:1px solid var(--border); border-radius:12px;
            padding:1.2rem 1.4rem; margin:1.2rem 0; }
  section h2 { margin:0 0 .2rem; font-size:1.15rem; }
  section p.caption { margin:0 0 1rem; color:var(--muted); font-size:.95rem; }
  pre.mermaid { display:flex; justify-content:center; margin:0; }
  .cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:.8rem; }
  .card { background:var(--bg); border:1px solid var(--border); border-radius:10px; padding:.8rem 1rem; }
  .card h3 { margin:0 0 .3rem; font-size:.95rem; }
  .card .big { font-size:1.4rem; font-weight:600; }
  .card p { margin:.3rem 0 0; color:var(--muted); font-size:.85rem; }
  .ok { border-left:4px solid var(--ok); }
  .warn { border-left:4px solid var(--warn); }
  .bad { border-left:4px solid var(--bad); }
  .steps { display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:.8rem; }
  .step { background:var(--bg); border:1px solid var(--border); border-radius:10px; padding:.8rem 1rem; }
  .step .n { display:inline-block; background:var(--accent); color:#0b0e14; font-weight:700;
             border-radius:50%; width:1.5rem; height:1.5rem; text-align:center; line-height:1.5rem;
             margin-right:.4rem; }
  table { border-collapse:collapse; width:100%; font-size:.92rem; }
  th, td { border:1px solid var(--border); padding:.45rem .7rem; text-align:left; }
  th { background:var(--bg); }
  footer h2 { font-size:1rem; }
  footer ul { margin:.4rem 0 0; }
  code { background:#232733; padding:.1rem .35rem; border-radius:5px; font-size:.9em; }
</style>
</head>
<body>
<div class="wrap">

  <header>
    <h1>{TITLE}</h1>
    <p class="gist">{ONE-SENTENCE GIST}</p>
    <div class="badges"><span>{fact}</span><span>{fact}</span><span>{fact}</span></div>
  </header>

  <!-- Repeat per panel: caption teaches ONE idea, diagram shows it -->
  <section>
    <h2>{Panel title}</h2>
    <p class="caption">{One to two lines: what you're looking at and why it matters}</p>
    <pre class="mermaid">
flowchart LR
  A["{label}"] --> B["{label}"]
  B --> C{"decision?"}
  C -->|yes| D["{label}"]
  C -->|no| E["{label}"]
    </pre>
  </section>

  <!-- Stat / status cards: no mermaid needed -->
  <section>
    <h2>{Panel title}</h2>
    <p class="caption">{caption}</p>
    <div class="cards">
      <div class="card ok"><h3>{done thing}</h3><p>{detail}</p></div>
      <div class="card warn"><h3>{in progress}</h3><p>{detail}</p></div>
      <div class="card bad"><h3>{blocked/open}</h3><p>{detail}</p></div>
    </div>
  </section>

  <footer>
    <section>
      <h2>Remember</h2>
      <ul><li>{takeaway}</li><li>{takeaway}</li><li>{takeaway}</li></ul>
    </section>
  </footer>

</div>
</body>
</html>
```

## Mermaid safety rules (keep first-pass syntax valid)

- Wrap every node label in double quotes: `A["text (with) punctuation"]`.
- No `#`, `{`, `}` inside labels; backticks fine nowhere. Never start a label with a digit-only bare token unquoted.
- Decision nodes: `C{"question?"}` — question mark inside quotes is safe.
- Edge labels: `-->|yes|` with simple lowercase words only.
- Prefer `flowchart LR` (processes, pipelines) or `flowchart TB` (hierarchies). Subgraphs allowed:

```
subgraph sg1 ["Group name"]
  direction LR
  A["a"] --> B["b"]
end
```

- `xychart-beta` for bar/line charts (activity, timelines):

```
xychart-beta
  title "Commits per week"
  x-axis ["W01","W02","W03"]
  y-axis "commits"
  bar [4, 9, 2]
```

- `pie` for proportions: `pie title ... "name" : 40, "other" : 12`
- Keep graphs ≤ 25 nodes; merge or drop minor elements.
- If unsure about fancy syntax, downgrade to plain flowchart + cards (CSS). Cards never fail.
