---
name: udb-exercise
description: Solves a graded exercise following the teacher's method, as a whiteboard page (reasoned steps, drawing, sources) with formulas rendered offline. Use it for every homework or graded exercise.
---

# /udb-exercise

Call `method_get` first.
- `NOT_FOUND`: do **not** solve. Say which method is missing and offer `/udb-method`.
- `conflict`: **stop and ask**.

With a method, launch `methodist`. Before writing, read how the teacher solved the same kind of
problem (slides, board captures, recordings) and copy the teacher's notation and order. Then
build the page with `udb.rendering.exercise`.

## The page, top to bottom

1. **Question** in one line (`ask`), then `statement` and the givens (`data`, TeX, one per line).
2. **Drawing** (`figure`, raw SVG) whenever one helps: states A and B, free-body diagram,
   vectors, turning sense, reference level. Always draw one when the teacher would.
3. **The idea** (`idea`): the strategy in one or two sentences ("Piden un tiempo sin
   aceleración: primero energía, luego cinemática").
4. **Steps.** Each opens with one line of reasoning: `because` = a fact of the problem,
   `then` = what follows from it. Below it, the formulas:
   - one change per `Row`, in the teacher's notation (`h_{1i}`, not a generic `h`);
   - start from the general law and narrow it down (`\Delta E = 0` → `E_A = E_B` → ...);
   - `\cancel{...}` for terms that are zero, `\color{#2457c5}{v}` for quantities that are equal;
   - a margin note of four words or fewer, only when it adds something;
   - results with `box=True`.
5. **Answer** (`Answer`), with `tag="cálculo propio"` for anything not in the material.
6. **Basado en** (`based_on`): every source used, with link, minutes or slides, and what was
   taken from it. No "what the teacher checks" list.

```python
from udb.rendering.exercise import Answer, Exercise, Row, Source, Step, write

ex = Exercise(
    kicker="CDP · Tutoría 11 nov · Ejercicio 3", tab_label="Polea", title="Polea con dos masas",
    ask="¿Cuánto tarda m₁ en llegar al suelo?", statement="m₁ = 20 kg está a 4 m del suelo...",
    data=[r"m_1 = 20.0\ \text{kg}", r"h_{1i} = 4.00\ \text{m}", r"\Delta t = \ ?"],
    figure=SVG, idea="Piden un tiempo sin aceleración: primero energía, luego cinemática.",
    method="energia-rotacion-rodadura", classes=[19], not_applicable=[1, 2, 3],
    steps=[Step(because="El eje no tiene fricción y se suelta del reposo",
                then=r"la energía se conserva entre A y B, y \(K_A = 0\).", method_step=5,
                rows=[Row(r"\Delta E = 0"), Row(r"E_A = E_B"),
                      Row(r"\cancel{K_A} + U_A = K_B + U_B", "parte del reposo")]),
           ...],
    answer=[Answer(r"\Delta t = 1.95\ \text{s}", "Tiempo de caída")],
    based_on=[Source("Tutoría del 11 nov", url="https://...", what="min 22:36 a 43:42")])
write([ex], "vault/CDP/exercises/tutoria-11-nov.html", page_title="Tutoría 11 nov", subject="CDP")
```

Full example: `vault/CDP/exercises/build-tutoria-11-nov.py`.

## Rules

- Steps follow the method order; `method_step` on every step, `not_applicable` for method steps
  that do not apply. A step that needs another method (e.g. kinematics at the end of an energy
  problem) says so with `Step(method="cinematica-traslacion", method_step=4)`; that method must
  exist too. A shortcut is `Step(shortcut=True)`, never part of the solution.
- Several exercises of one guide are tabs of one page. Check every number with `assert`.
- Save the build script next to the HTML. `write` renders math to SVG and fails on raw TeX or
  external scripts. Finish with `method_check` on the HTML.

## Templates

The global template is `udb/rendering/templates/exercise.html.j2`. A subject overrides it with
files in `vault/<CODE>/templates/`:
- `exercise.css`: loaded after the global styles (colors, fonts, spacing).
- `exercise.html.j2`: `{% extends "base/exercise.html.j2" %}` and replace only the blocks that
  change: `header`, `problem`, `idea`, `board`, `answer`, `based`, `styles`.

Without those files the global template is used.
