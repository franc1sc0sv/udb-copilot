"""Solved exercises as a whiteboard page: problem, idea, reasoned steps, answer, sources.

Build the data with `Exercise`, `Step`, `Row`, `Answer` and `Source`, then call
`write(...)`. Each step opens with one line of reasoning: a fact of the problem
(`because`) and what follows from it (`then`). Below it go the formulas, one
change per row, in the teacher's notation. Formulas are TeX and are rendered
to inline SVG at build time, so the page needs no network.

The page comes from the global template `templates/exercise.html.j2`. A subject
can override it with `vault/<CODE>/templates/exercise.html.j2` (which may
`{% extends "base/exercise.html.j2" %}` and replace only some blocks) and can
restyle it with `vault/<CODE>/templates/exercise.css`, loaded after the global
styles. Without those files the global template is used.

    ex = Exercise(
        kicker="CDP · Tutoría 11 nov · Ejercicio 3", title="Polea con dos masas",
        ask="¿Cuánto tarda m₁ en llegar al suelo?", statement="...",
        data=[r"m_1 = 20.0\\ \\text{kg}", r"\\Delta t = \\ ?"], figure="<svg>...</svg>",
        idea="Piden un tiempo sin aceleración: primero energía, luego cinemática.",
        method="energia-rotacion-rodadura", classes=[19],
        steps=[Step(because="El eje no tiene fricción",
                    then="la energía se conserva entre A y B.", method_step=10,
                    rows=[Row(r"\\Delta E = 0"), Row(r"\\cancel{K_A} + U_A = K_B + U_B",
                                                     "se suelta del reposo")])],
        answer=[Answer(r"\\Delta t = 1.95\\ \\text{s}", "Tiempo de caída")],
        based_on=[Source("Tutoría del 11 nov", url="https://...", what="min 22:36 a 43:42")])
    write([ex], "vault/CDP/exercises/guia-2.html", page_title="Guía 2", subject="CDP")
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from jinja2 import ChoiceLoader, Environment, FileSystemLoader, PrefixLoader, select_autoescape
from markupsafe import Markup

from udb.rendering import math_svg
from udb.rendering.jinja import TEMPLATES

TEMPLATE = "exercise.html.j2"
SUBJECT_CSS = "exercise.css"


@dataclass
class Row:
    """One line on the board: a TeX formula (no delimiters) and a short margin note."""
    tex: str
    note: str = ""             # four words or fewer; may hold inline TeX in \( \)
    box: bool = False          # a result: drawn inside a red box
    gap: bool = False          # extra space above this row


@dataclass
class Step:
    """One block of the board. `because` is a fact of the problem; `then` what it implies."""
    because: str               # "El eje no tiene fricción" (plain text, inline TeX allowed)
    then: str                  # "la energía se conserva entre A y B."
    rows: list[Row] = field(default_factory=list)
    method_step: int | None = None
    method: str | None = None  # another method for this step only (e.g. kinematics at the end)
    warning: str | None = None
    svg: str | None = None     # a drawing this step needs, inserted as is
    svg_caption: str | None = None
    shortcut: bool = False     # a side shortcut, never part of the solution
    part: str = ""             # "a) Aceleración": opens a divider bar before this step
    part_answer: str = ""      # TeX; closes the part with its own answer box


@dataclass
class Answer:
    tex: str
    label: str = ""            # "Tiempo de caída"
    tag: str = ""              # "cálculo propio", for anything not in the course material


@dataclass
class Source:
    """One line of "Basado en": what was used, with a link when there is one."""
    label: str                 # "Tutoría del 11 nov"
    url: str = ""
    what: str = ""             # "ejercicio 3, min 22:36 a 43:42, diapositivas 5 a 7"


@dataclass
class Exercise:
    kicker: str
    title: str                 # plain text; inline TeX allowed in \( \)
    ask: str                   # the question in one line
    steps: list[Step]
    answer: list[Answer]
    based_on: list[Source]
    statement: str = ""
    data: list[str] = field(default_factory=list)   # TeX, one given per line
    figure: str | None = None  # raw SVG of the situation (always draw one when it helps)
    figure_caption: str | None = None
    idea: str = ""             # the strategy in one or two sentences
    tab_label: str = ""
    method: str | None = None  # slug of vault/<SUBJECT>/methods/<slug>.md
    classes: list[int] = field(default_factory=list)
    not_applicable: list[int] = field(default_factory=list)


def _subject_templates(subject: str | None) -> Path | None:
    if not subject:
        return None
    from udb.config.paths import subject_dir
    folder = subject_dir(subject) / "templates"
    return folder if folder.is_dir() else None


def _env(subject_folder: Path | None) -> Environment:
    loaders = [FileSystemLoader(str(subject_folder))] if subject_folder else []
    loaders += [PrefixLoader({"base": FileSystemLoader(str(TEMPLATES))}),
                FileSystemLoader(str(TEMPLATES))]
    return Environment(loader=ChoiceLoader(loaders), autoescape=select_autoescape(["html", "j2"]))


def meta(exercises: list[Exercise], subject: str | None) -> dict:
    """What `udb verify` and `udb status` read back from the page."""
    return {
        "type": "exercise", "subject": subject,
        "classes": sorted({c for e in exercises for c in e.classes}),
        "exercises": [{
            "title": e.tab_label or e.title, "method": e.method, "classes": e.classes,
            "not_applicable": e.not_applicable,
            "sources": [f"{s.label} · {s.what}" if s.what else s.label for s in e.based_on],
            "steps": [{"title": s.because, "method_step": s.method_step, "shortcut": s.shortcut,
                       **({"method": s.method} if s.method else {})}
                      for s in e.steps]} for e in exercises]}


def render(exercises: list[Exercise], page_title: str = "Ejercicios",
           subject: str | None = None) -> str:
    folder = _subject_templates(subject)
    extra_css = ""
    if folder and (folder / SUBJECT_CSS).is_file():
        extra_css = (folder / SUBJECT_CSS).read_text(encoding="utf-8")
    data = json.dumps(meta(exercises, subject), ensure_ascii=False).replace("</", "<\\/")
    sheets = []
    for e in exercises:
        n, numbered = 0, []
        for s in e.steps:
            n += 0 if s.shortcut else 1
            numbered.append((n, s))
        sheets.append({"ex": e, "steps": numbered,
                       "figure": Markup(e.figure) if e.figure else None})
    return _env(folder).get_template(TEMPLATE).render(
        page_title=page_title, subject=subject, sheets=sheets,
        extra_css=Markup(extra_css), meta_json=Markup(data))


def write(exercises: list[Exercise], out_path: Path | str, page_title: str = "Ejercicios",
          subject: str | None = None, offline_math: bool = True) -> Path:
    out_path = Path(out_path)
    html = render(exercises, page_title, subject)
    if offline_math:
        html = math_svg.render_html(html)
        issues = math_svg.problems(html)
        if issues:
            raise math_svg.MathError(f"{out_path.name}: " + ", ".join(issues))
    out_path.write_text(html, encoding="utf-8")
    return out_path
