"""Write a page per series at /series/<slug>/ listing its posts newest first, plus a /series/ index."""

from operator import attrgetter

from pelican import signals
from pelican.utils import slugify


def series_url(name, settings):
    return f"series/{slugify(name, regex_subs=settings['SLUG_REGEX_SUBSTITUTIONS'])}/"


def add_series_urls(generators):
    # ponytail: relies on pelican-series filling article_series first, so "series" must precede this in PLUGINS
    generator = generators[0]
    for articles in generator.context["article_series"].values():
        for article in articles:
            article.series["url"] = series_url(article.series["name"], generator.settings)


def write_series_pages(generator, writer):
    template = generator.get_template("series_index")
    all_series = []
    for name, articles in sorted(generator.context["article_series"].items(), key=lambda s: s[0].lower()):
        if not name:
            continue
        url = series_url(name, generator.settings)
        writer.write_file(
            f"{url}index.html",
            template,
            generator.context,
            relative_urls=generator.settings["RELATIVE_URLS"],
            url=url,
            series_name=name,
            series_articles=sorted(articles, key=attrgetter("date"), reverse=True),
        )
        all_series.append({"name": name, "url": url, "count": len(articles)})
    writer.write_file(
        "series/index.html",
        generator.get_template("series_list"),
        generator.context,
        relative_urls=generator.settings["RELATIVE_URLS"],
        url="series/",
        all_series=all_series,
    )


def register():
    signals.all_generators_finalized.connect(add_series_urls)
    signals.article_writer_finalized.connect(write_series_pages)
