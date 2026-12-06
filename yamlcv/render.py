from jinja2 import Environment, PackageLoader, select_autoescape


def render_html(data):
    env = Environment(
        loader=PackageLoader("yamlcv", "templates"),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template("resume.html")
    return template.render(**data)
