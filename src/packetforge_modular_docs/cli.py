"""`packetforge docs ...` CLI."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from packetforge_modular_docs import assembler, linter
from packetforge_modular_docs.converter.md_to_adoc import convert_markdown_dir
from packetforge_modular_docs.recomposer import audit, build_graph, render_dot, render_mermaid
from packetforge_modular_docs.recomposer.graph import render_json as graph_json


@click.group(name="docs", help="Modular documentation tooling (Red Hat-style).")
def docs_group() -> None:
    pass


@docs_group.command("lint")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--format", "fmt", type=click.Choice(["text", "json", "junit"]), default="text")
def cmd_lint(path: Path, fmt: str) -> None:
    code, out = linter.run(path, fmt=fmt)  # type: ignore[arg-type]
    click.echo(out, nl=False)
    sys.exit(code)


@docs_group.command("validate")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--format", "fmt", type=click.Choice(["text", "json", "junit"]), default="text")
def cmd_validate(path: Path, fmt: str) -> None:
    code, out = linter.run(path, fmt=fmt)  # type: ignore[arg-type]
    click.echo(out, nl=False)
    sys.exit(code)


@docs_group.command("new")
@click.argument("type", type=click.Choice(["concept", "procedure", "reference", "assembly", "snippet"]))
@click.argument("name")
@click.option("--user-story", default=None)
@click.option("--out", type=click.Path(path_type=Path), default=Path("."))
def cmd_new(type: str, name: str, user_story: str | None, out: Path) -> None:
    from jinja2 import Environment, FileSystemLoader

    tpldir = Path(__file__).parent / "templates"
    env = Environment(loader=FileSystemLoader(str(tpldir)), autoescape=False)
    tpl = env.get_template(f"{type}.adoc.j2")

    title = name.replace("-", " ").capitalize()
    slug = name.lower().replace(" ", "-")
    rendered = tpl.render(
        title=title,
        slug=slug,
        intro=user_story or None,
        context=slug,
        includes=[],
    )
    prefix = {"concept": "con", "procedure": "proc", "reference": "ref",
              "assembly": "assembly", "snippet": "snip"}[type]
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"{prefix}-{slug}.adoc"
    target.write_text(rendered, encoding="utf-8")
    click.echo(f"Wrote {target}")


@docs_group.command("assemble")
@click.argument("assembly_file", type=click.Path(exists=True, path_type=Path))
@click.option("--format", "fmt", type=click.Choice(["adoc", "markdown"]), default="adoc")
def cmd_assemble(assembly_file: Path, fmt: str) -> None:
    flat = assembler.assemble(assembly_file)
    if fmt == "markdown":
        flat = assembler.to_markdown(flat)
    click.echo(flat)


@docs_group.command("convert")
@click.argument("markdown_dir", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--out", type=click.Path(path_type=Path), required=True)
def cmd_convert(markdown_dir: Path, out: Path) -> None:
    written = convert_markdown_dir(markdown_dir, out)
    click.echo(f"Wrote {len(written)} files under {out}")


@docs_group.command("audit")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--format", "fmt", type=click.Choice(["text", "json"]), default="text")
def cmd_audit(path: Path, fmt: str) -> None:
    rep = audit(path)
    if fmt == "json":
        click.echo(json.dumps(rep.to_dict(), indent=2))
    else:
        click.echo(f"Modules: {rep.total_modules} | Assemblies: {rep.total_assemblies} | "
                   f"Snippets: {rep.total_snippets}")
        click.echo(f"Orphans: {len(rep.orphans)}")
        for o in rep.orphans:
            click.echo(f"  - {o}")
        click.echo(f"Broken xrefs: {len(rep.broken_xrefs)}")
        for src, tgt in rep.broken_xrefs:
            click.echo(f"  - {src} -> {tgt}")
        click.echo(f"Most reused: {rep.most_reused}")
    sys.exit(0 if rep.passed else 1)


@docs_group.command("graph")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
@click.option("--format", "fmt", type=click.Choice(["mermaid", "dot", "json"]), default="mermaid")
def cmd_graph(path: Path, fmt: str) -> None:
    g = build_graph(Path(path))
    if fmt == "dot":
        click.echo(render_dot(g))
    elif fmt == "json":
        click.echo(graph_json(g))
    else:
        click.echo(render_mermaid(g))


@docs_group.command("stats")
@click.argument("path", type=click.Path(exists=True, path_type=Path))
def cmd_stats(path: Path) -> None:
    from packetforge_modular_docs.parser import parse_file
    from packetforge_modular_docs.validator import collect_files
    from packetforge_modular_docs.models import Module, Assembly, Snippet

    files = collect_files(Path(path))
    counts = {"concept": 0, "procedure": 0, "reference": 0, "assembly": 0, "snippet": 0}
    lengths: list[int] = []
    longest: tuple[str, int] = ("", 0)
    for f in files:
        try:
            n = parse_file(f)
        except Exception:  # noqa: BLE001
            continue
        n_lines = len(n.raw.splitlines())
        lengths.append(n_lines)
        if n_lines > longest[1]:
            longest = (str(f), n_lines)
        if isinstance(n, Module):
            counts[n.type.value] += 1
        elif isinstance(n, Assembly):
            counts["assembly"] += 1
        elif isinstance(n, Snippet):
            counts["snippet"] += 1
    click.echo(json.dumps({
        "counts": counts,
        "files": len(files),
        "avg_length": sum(lengths) // max(1, len(lengths)),
        "longest": {"path": longest[0], "lines": longest[1]},
    }, indent=2))


__all__ = ["docs_group"]
