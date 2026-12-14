#!/usr/bin/env python3
"""Render a Quarto post (index.qmd in a Hugo page bundle) into the index.md that Hugo reads.

    python3 tools/qmd2hugo.py content/posts/<slug>/index.qmd

Write the post in index.qmd: headings, @fig-... cross-references, [@key] citations from
references.bib, and figures as Quarto figure divs whose media is a raw HTML block:

    ::: {#fig-walk layout-ncol=2}            <- optional panels, each its own figure div
    ::: {#fig-walk-gd}
    ```{=html}
    <video autoplay loop muted playsinline preload="metadata"><source src="walk-gd.mp4" type="video/mp4"></video>
    ```
    Gradient descent                          <- panel subtitle, becomes "(a) Gradient descent"
    :::
    Caption of the whole figure.
    :::

Quarto numbers the figures and links citations; its Hugo writer then flattens figures into
tables and plain text and drops the reference anchors. This script puts them back:
  1. figure divs  -> <figure id=...> with a <figcaption class="fig-cap"> (panels in a .fig-grid),
  2. "Figure 2 (a)" -> "Figure 2a",
  3. the reference list -> HTML with id="ref-<key>" anchors and DOI links, so citations are clickable.
"""
import re
import subprocess
import sys
from pathlib import Path


def to_html(md):
    """Inline Markdown (captions) to HTML; $math$ stays for KaTeX in the browser."""
    out = subprocess.run(['quarto', 'pandoc', '-f', 'markdown', '-t', 'html', '--wrap=none', '--mathjax'],
                         input=md, capture_output=True, text=True, check=True).stdout.strip()
    out = re.sub(r'<span class="math inline">\\\((.*?)\\\)</span>', r'$\1$', out)
    return re.sub(r'^<p>(.*)</p>$', r'\1', out, flags=re.S)


def block_end(s, start):
    """Index just past the </div> that closes the <div ...> opening at `start`."""
    depth, i = 0, start
    for m in re.finditer(r'<div\b|</div>', s[start:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return start + m.end()
    raise ValueError('unclosed div at %d' % start)


def caption_parts(text):
    m = re.search(r'Figure\s(\d+)\.\s*(.*)', text.strip(), flags=re.S)    # Quarto puts a no-break space after 'Figure'
    return m.group(1), m.group(2).strip()


def figure_html(block):
    fid = re.match(r'<div id="(fig-[^"]+)">', block).group(1)
    if '<table>' in block:                                   # panels laid out by Quarto as a table
        # each panel: its own div, one line of media (<video> or <img>), then "(a) subtitle"
        cells = re.findall(r'<div id="(fig-[^"]+)">\n(<(?:video|img)[^\n]*)\n\(([a-z])\) ([^\n]*)\n</div>', block)
        num, cap = caption_parts(block[block.rindex('</table>') + 8:].rsplit('</div>', 1)[0])   # one table per row
        panels = '\n'.join(f'<div class="subfig" id="{i}">{media.strip()}<div class="subcap">({l}) {to_html(t)}</div></div>'
                           for i, media, l, t in cells)
        body = f'<div class="fig-grid">\n{panels}\n</div>'
    else:
        inner = block[block.index('>') + 1:block.rindex('</div>')]
        k = re.search(r'\n\s*Figure\s\d+\.', inner).start()
        body, (num, cap) = inner[:k].strip(), caption_parts(inner[k:])
    return (f'<figure id="{fid}" class="post-fig">\n{body}\n'
            f'<figcaption class="fig-cap"><strong>Figure {num}.</strong> {to_html(cap)}</figcaption>\n</figure>')


def references_html(bib):
    doc = f"---\nbibliography: {bib}\nnocite: '@*'\nlink-citations: true\n---\n\n::: {{#refs}}\n:::\n"
    html = subprocess.run(['quarto', 'pandoc', '-f', 'markdown', '-t', 'html', '--citeproc', '--wrap=none'],
                          input=doc, capture_output=True, text=True, check=True, cwd=bib.parent).stdout
    return re.sub(r'(https://doi\.org/[^\s<"]+)(?=\.?</div>)', r'<a href="\1">\1</a>', html.strip())


def main(qmd):
    qmd = Path(qmd).resolve(); d = qmd.parent
    subprocess.run(['quarto', 'render', qmd.name, '--to', 'hugo-md'], cwd=d, check=True)
    md_path = d / (qmd.stem + '.md'); s = md_path.read_text()
    # 1. figures
    pos = 0
    while (m := re.search(r'^<div id="fig-[^"]+">', s[pos:], flags=re.M)):
        a = pos + m.start(); b = block_end(s, a)
        new = figure_html(s[a:b]); s = s[:a] + new + s[b:]; pos = a + len(new)
    # 2. panel references: "Figure 2 (a)" -> "Figure 2a"
    s = re.sub(r'Figure\s(\d+)\s\(([a-z])\)', r'Figure \1\2', s)
    s = re.sub(r'(class="quarto-xref">Figure\s\d+)</a>\s\(([a-z])\)', r'\1\2</a>', s)
    s = re.sub(r'Figure\xa0(\d+)', r'Figure \1', s)
    # 3. reference list with anchors
    # Quarto prints the list as plain paragraphs after the heading; replace them (or an empty refs div)
    r = s.find('<div id="refs">')
    if r < 0 and (h := re.search(r'^## References\s*$', s, flags=re.M)):
        r = h.end() + 1
    if r >= 0:
        s = s[:r] + '\n' + references_html(d / 'references.bib') + '\n'
    # Quarto-only keys do not belong in Hugo's front matter
    fm_end = s.index('\n---', 3)
    fm = re.sub(r'^(format|bibliography|link-citations|crossref|filters|suppress-bibliography):.*?(?=^\S|\Z)', '',
                s[:fm_end + 1], flags=re.M | re.S)
    s = fm.rstrip('\n') + s[fm_end:]
    s = s.replace('---\n', f'---\n# GENERATED from {qmd.name} by tools/qmd2hugo.py. Edit {qmd.name}, not this file.\n', 1)
    md_path.write_text(s)
    print('wrote', md_path)


if __name__ == '__main__':
    main(sys.argv[1])
