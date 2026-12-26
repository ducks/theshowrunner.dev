"""Render the static site from one ordered catalog. Only listed pages ship."""

import json
import re
from html import escape
from pathlib import Path

templates = Path("templates")
layout = (templates / "layout.html").read_text()
footer = '<a href="/">Showrunner</a><a href="https://github.com/ducks/showrunner">GitHub ↗</a>'


def page(path, title, description, content, credits=footer, image=""):
    current = ""
    if path.startswith("/shows/"):
        current = (
            ' aria-current="page"' if path == "/shows/" else ' aria-current="location"'
        )
    return layout.format(
        title=title,
        description=description,
        path=path,
        image=image,
        current=current,
        content=content,
        footer=credits,
    )


def cards(shows, heading):
    return "\n".join(
        f"""<a class="card" href="/shows/{show["slug"]}/">
          {show["cover"]}
          <div class="label">{i:02}　 /　 {show["status"]}</div>
          <{heading}>{show["title"]} ↗</{heading}>
          <p>{show["description"]}</p>
        </a>"""
        for i, show in enumerate(shows, 1)
    )


def render(destination):
    shows = json.loads(Path("shows.json").read_text())
    pages = {}
    for show in shows:
        slug = show["slug"]
        path = f"/shows/{slug}/"
        if path in pages or not re.fullmatch("[a-z0-9-]+", slug):
            raise ValueError(f"Invalid or duplicate show slug: {slug}")
        if not re.fullmatch("[a-z0-9-]+/[a-z0-9-]+", show["project"]):
            raise ValueError(f"Invalid project for {slug}")
        show.update({key: escape(value) for key, value in show.items()})
        show["cover"] = (templates / "covers" / f"{slug}.svg").read_text()
        show["action"] = (
            "Open archive" if show["status"] == "Archived" else "Open production repo"
        )
        feature = show.get("feature", "show.html")
        body = (templates / feature).read_text().format(**show)
        extra = {}
        if feature == "pilot.html":
            extra["credits"] = (
                "<span>Initialized empty repository.</span><span>A Moist production</span>"
            )
            extra["image"] = (
                '<meta property="og:image" content="https://theshowrunner.dev/room.webp">'
            )
        pages[path] = page(
            path, show["title"] + " · Showrunner", show["description"], body, **extra
        )

    pages["/"] = page(
        "/",
        "Showrunner · Reproducible fiction",
        "Stories as code. Track character knowledge, check continuity and compare productions with the Showrunner narrative compiler.",
        (templates / "home.html").read_text().format(cards=cards(shows, "h3")),
    )
    description = "Fictional productions from first drafts to the one that never aired."
    pages["/shows/"] = page(
        "/shows/",
        "Made with Showrunner · Shows",
        description,
        f"""<main class="catalog">
          <div class="label">Production catalog　 /　 01—{len(shows):02}</div>
          <h1>Made with Showrunner</h1>
          <p>{description}</p>
          <div class="cards">{cards(shows, "h2")}</div>
        </main>""",
    )
    for route, html in pages.items():
        target = destination / route.strip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html)


if __name__ == "__main__":
    render(Path("public"))
