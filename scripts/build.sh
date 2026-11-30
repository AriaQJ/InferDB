#!/bin/bash
set -eu
module load texlive/2023
(
    cd report
    pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
    bibtex main >/dev/null
    pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
    pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
)
(
    cd presentation
    pdflatex -interaction=nonstopmode -halt-on-error slides.tex >/dev/null
    pdflatex -interaction=nonstopmode -halt-on-error slides.tex >/dev/null
)

