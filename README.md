# Web Page Composition Detection

Given a screenshot of a web page, this project returns two levels of information:

1. **Compositions**: forms, navigation, headers, footers, card grids, tables and modals.
2. **Elements** that make them up: fields, buttons, links, images and text.

Each detection has a type, a position and a confidence score, and can be drawn on top of the original image.

## The problem

An element detector answers "two text fields and a button".
This project aims to answer "a form, here".

This is harder because a composition has no fixed shape. It varies in appearance and function, and it often contains overlapping elements that only make sense together.
What defines it is the relationship between its parts, not how each part looks.


Knowing that there is a form, and not just its pieces, could help with accessibility, automated testing and code generation.

## Research question

Does knowing the elements help to detect compositions in web pages?

## Related work

Most of the work I found detects isolated elements. One example is PixelWeb
[`yang2025pixelweb`], with 100,000 annotated web pages.


Some studies already deal with groups:

- Xie et al. [`xie2022perceptual`] group elements without training, based on Gestalt principles.
- Xiao et al. [`xiao2024semantic`] train a detector of semantic groups in mobile interfaces.

This project is closer to the second, but it targets web pages and larger blocks, such as whole forms.

The keys refer to [`references.bib`](references.bib).

## Out of scope, for now

I start with websites only: reliable results on one type of interface are better than poor results on several. Left for later:

- mobile apps, desktop apps and kiosks;
- subtypes, such as telling a login form from a checkout form.
  
## Status

Early stage. The code  finds forms in a web page and draws a box around their title and content