"""Generate self-contained LaTeX from the GitHub manuscript. Requires Pandoc."""
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'arxiv'
OUT.mkdir(exist_ok=True)
header = r"""\documentclass[11pt,letterpaper]{article}
\usepackage[margin=1in]{geometry}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern,amsmath,amssymb,parskip,booktabs,graphicx,microtype}
\usepackage[unicode,colorlinks=true,urlcolor=blue,linkcolor=blue]{hyperref}
\urlstyle{same}
\setcounter{secnumdepth}{-1}
\setlength{\emergencystretch}{2em}
\newcommand{\tightlist}{\setlength{\itemsep}{2pt}\setlength{\parskip}{0pt}}
\hypersetup{pdftitle={@@TITLE@@},
pdfauthor={Koyar Afrasyab}}
\raggedbottom
\begin{document}
"""


def latex(s):
    s = s.replace("κ", r"$\kappa$")
    return subprocess.run(['pandoc', '-f', 'markdown+tex_math_dollars', '-t', 'latex',
                           '--wrap=none'], text=True, input=s, capture_output=True,
                          check=True).stdout.replace('−', '$-$')


def table(block):
    rows = [[x.strip() for x in line.strip('|').split('|')] for line in block.splitlines()]
    columns = ''.join('r' if x.endswith(':') else 'l' for x in rows.pop(1))
    cells = [x for row in rows for x in row]
    pieces = latex('\n\n'.join(cells)).strip().split('\n\n')
    if len(cells) != len(pieces):
        raise ValueError(block)
    lines = [r'\par\begingroup\small\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.13}',
             r'\noindent\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}'+columns+r'@{}}\toprule']
    for i, row in enumerate(rows):
        if i==1:
            lines.append(r'\midrule')
        vals = pieces[:len(row)]
        del pieces[:len(row)]
        if not i:
            vals = [r'\textbf{'+v+'}' for v in vals]
        lines.append(' & '.join(vals)+r' \\')
    lines.append(r'\bottomrule\end{tabular*}\par\endgroup')
    return '\n'.join(lines)


def render(page):
    output = []
    for block in page.strip().split('\n\n'):
        if block.startswith('## Author Contributions'):
            output.append(r"""\makeatletter
\renewcommand\subsection{\@startsection{subsection}{2}{\z@}{-2.15ex}{0.75ex}{\normalfont\large\bfseries}}
\makeatother""")
        if block.startswith('|'):
            output.append(table(block))
        elif block.startswith('!['):
            name = re.search(r'figures/(\w+)\.png', block).group(1)
            width = {'transitions': '.95', 'agreement': '.96', 'scenarios': '.94'}[name]
            output.append(r'\noindent\makebox[\linewidth]{\includegraphics[width='+width+r'\linewidth]{'+name+r'.pdf}}\par\nopagebreak')
        else:
            block = block.replace('<sup>1</sup>', '^1^').replace('α', '$\\alpha$').replace('κ', '$\\kappa$')
            tex = latex(block).strip()
            if page.strip().startswith('## References') and block.startswith('1. '):
                # Give each numbered entry a target for its in-text citations.
                lines = tex.splitlines()
                number = 0
                for index, line in enumerate(lines):
                    if line.strip() == r'\item':
                        number += 1
                        lines[index] = r'\item\hypertarget{ref' + str(number) + '}{}'
                if number != len(block.splitlines()):
                    raise ValueError('Check the numbered reference list')
                tex = '\n'.join(lines).replace(r'\tightlist', r'\tightlist\setlength{\itemsep}{6pt}')
                tex = r'\begingroup\small\raggedright' + '\n' + tex + '\n' + r'\endgroup'
            else:
                tex = re.sub(r'\{\[\}(\d+)\{\]\}', r'\\hyperlink{ref\1}{[\1]}', tex)
            if block.startswith('**Figure'):
                tex = r'{\small '+tex+r'\par}'
            if block.startswith('**Table'):
                tex += r'\par\nopagebreak'  # keep a caption with its table
            output.append(tex)
    return '\n\n'.join(output)


subprocess.run([sys.executable, str(HERE.parent / 'src/check_tables.py')], check=True)
pages = (HERE / 'DRAFT.md').read_text(encoding='utf-8').split('<!-- page -->')
header = header.replace('@@TITLE@@', latex(pages[0].splitlines()[0].removeprefix('# ')).strip())
body = '\n\n\\clearpage\n'.join(render(p) for p in pages)
# Keep the last word of the title whole at the line break.
body = body.replace(r'AI Chatbot Responses}\label', r'AI Chatbot \texorpdfstring{\mbox{Responses}}{Responses}}\label', 1)
(OUT / 'main.tex').write_text(header + body + '\n\\end{document}\n', encoding='utf-8')
