# Python site generator

This folder **writes the website**. The page you see at [ashishanshoo.github.io](https://ashishanshoo.github.io) (`index.html`) is not typed by hand. This Python script generates it from the 3 files below.

```
content.yaml  ─┐
               ├──►  build.py  ──►  index.html  ──►  the website
templates/    ─┘    (Python +        (generated)
  index.html.j2      Jinja2)
  style.css
```

| File | What it holds | Open it to see… |
|---|---|---|
| [`content.yaml`](content.yaml) | **All the words** on the site: name, jobs, skills, phone, email | the whole site as plain data, no HTML |
| [`templates/index.html.j2`](templates/index.html.j2) | **The layout**: HTML with placeholders like `{{ person.name }}` | where each piece of data goes |
| [`templates/style.css`](templates/style.css) | **The design**: colours, fonts, dark mode, phone layout | how it looks |
| [`build.py`](build.py) | **The glue**: reads the YAML, fills the template, writes `index.html` | the Python logic and safety checks |

## One example, start to finish

**1. The data**, in `content.yaml` (written once):
```yaml
contact:
  phone: +91 98158 87272
```

**2. The template**, in `templates/index.html.j2` (says *where* it goes; `| digits` keeps only the numbers):
```jinja
<a class="btn call" href="tel:+{{ c.phone | digits }}" title="{{ c.phone }}">
```

**3. The result**, in the generated `index.html`:
```html
<a class="btn call" href="tel:+919815887272" title="+91 98158 87272">
```

The phone number is typed **once** but appears in 4 places: the call link, the hover text, the WhatsApp link and the Contact button. Change it in the YAML and all four update.

## How to change the website

```bash
# 1. edit site-src/content.yaml   (e.g. add a skill, change a job)
python3 site-src/build.py         # 2. regenerate index.html
git commit -am "Update" && git push   # 3. GitHub tests it and publishes it if all tests pass
```

## Safety checks built in

- **Forgot to rebuild?** CI runs `build.py --check` and blocks publishing if `index.html` doesn't match the YAML.
- **Typo in a field name?** The build stops and names the field, instead of leaving a blank on the page.
- **YAML mistake that empties a value?** The build stops and names the field, e.g. `content.stats[2]`.
- **Special characters** like `&` or `<` in the text are escaped automatically, so they can't break the page.

The tests that check the generated page are in [`../tests`](../tests). For the full explanation, see [`docs/HOW-IT-WORKS.md`](../docs/HOW-IT-WORKS.md).
