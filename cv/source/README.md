# CV source

Edit cv.json, then run the following command from the repository root:

    python3 cv/source/build.py --pdf

The generator refreshes the HTML, LaTeX and PDF from the same data. It requires Python 3 and pdfLaTeX with Latin Modern, graphicx, geometry, xcolor, titlesec and hyperref. To compile the generated LaTeX directly, run pdflatex from cv/source. Both versions use the existing website portrait at img/andrei.jpg.

Review the generated PDF and commit the updated files together. GitHub Pages serves the checked-in HTML and PDF; it does not need to run the generator.
