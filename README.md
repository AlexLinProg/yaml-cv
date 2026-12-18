# yaml-cv

Small command line tool: you write your resume once in a YAML file and get a clean one page HTML and a PDF for print.
I made it because editing a resume in Word or Google Docs every time is boring, and the layout always breaks somewhere.

No accounts, no online services. The HTML is one file (styles and photo are inside), so you can just send it or put it
on any hosting.

## What it does
- builds HTML from `resume.yaml`
- PDF through Chrome or Chromium that you already have (or just press Print in the browser, print styles are there)
- 3 themes: `classic`, `modern` (dark header and side column), `minimal` (black and white)
- your own theme from a folder
- optional photo, empty sections are skipped
- clear errors if something is missing in the YAML

## How to run
Python 3.10+.

```
pip install .
yamlcv init resume.yaml       # starter file with all fields
yamlcv build resume.yaml      # saves resume.html next to it
```

Without install it also works from the repo folder: `pip install -r requirements.txt`, then
`python -m yamlcv build examples/resume.yaml`.

Options for `build`:
- `-t, --theme` - theme name or path to a theme folder
- `-o, --output` - where to save the HTML
- `--pdf` - also save PDF next to the HTML

`yamlcv themes` shows built-in themes.

## The YAML
Only `name` is required. Full example is in [examples/resume.yaml](examples/resume.yaml), short version:

```yaml
name: Jane Doe
title: Backend Developer
email: jane.doe@example.com
photo: photo.jpg        # path is relative to the yaml file
theme: modern           # same as --theme

experience:
  - role: Backend Developer
    company: Acme Corp
    start: 2023-03      # shown as "Mar 2023"
    end: present
    highlights:
      - Built a REST API for the order system

skills:
  - group: Languages
    items: [Python, SQL]
```

Sections: `links`, `summary`, `experience`, `education`, `skills`, `projects`, `languages`.

## PDF
`yamlcv build resume.yaml --pdf` looks for Chrome, Chromium or Edge and prints the page in headless mode.
If your browser is somewhere unusual, set the path:

```
YAMLCV_BROWSER=/path/to/chrome yamlcv build resume.yaml --pdf
```

No browser at all - open the HTML and press Print, then "Save as PDF". Page size is A4.

## Own theme
Make a folder with `style.css` and pass it: `yamlcv build resume.yaml -t ./my-theme`.
Easiest way is to copy one of `yamlcv/themes/*` and change colors. If you want a different layout,
put your own `resume.html` (Jinja2 template) in the same folder, otherwise the default one is used.

## Tests
```
pip install -e ".[dev]"
pytest
```

## What next
Maybe more themes and a watch mode that rebuilds the page when the YAML changes. Ideas are welcome)
