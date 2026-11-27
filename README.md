# David Lynch: A Small Static Site

A multi-page static website about director David Lynch: his biography,
filmography, *Twin Peaks*, and his artistic style. Built as a school
project.

## Pages

- **Home**: overview and navigation
- **Biography**: a timeline of his life and career
- **Filmography**: features, shorts, and TV, with filtering and sorting
- **Twin Peaks**: the series, the film, and *The Return* (spoilers
  collapsed)
- **Style**: recurring themes, sound, and visual motifs
- **Sources**: where the facts come from

## Tech

Plain HTML, CSS, and JavaScript. No frameworks, no build step, no
external requests, so it can be hosted on any basic web server.

## How it was made

I wrote the page structure, content requirements, and art direction in
[`prompt.txt`](prompt.txt), then used the Claude API (Anthropic) with a
small Python script ([`generate.py`](generate.py)) to generate the code
into the `site/` folder. I did it in two phases: first the shared design
(CSS, JS, homepage), then the remaining pages against the approved design.

What I did by hand:
- Chose the design direction and iterated on the prompt
- Fact-checked every date and credit 
- Edited all the text to my preferences and liking

