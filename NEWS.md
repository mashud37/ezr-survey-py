# ezrsurvey for Python 0.7.1 (unreleased)

Matches the R package `ezrsurvey` 0.7.1.

* Every function that writes now needs a path: `save_plot()`, `save_data()`, `save_output()`,
  `export_xlsx()`, `export_summary_xlsx()`, `report_save()`, `report_deck()`,
  `scaffold_report()`, and `dir` in `example_report()`.
* The `output_dir` option defaults to `"."`, so a bare file name is written in the working
  directory as named. Set it to a folder to collect bare names there.
* `crosstab_banner()` uses binary-encoded columns (an option label or blank) as banner groups when
  it chooses its own variables, and the columns of a multi-select block share one spanner named
  after the block. A multi-select stub is tabulated from its own columns only, so an unrelated
  column sharing the prefix stays out of it.

# ezrsurvey for Python 0.7.0 (unreleased)

The first release: the Python port of the R package `ezrsurvey` 0.7.0.

* Every one of the R package's 124 exports has a Python counterpart with the same name, arguments,
  defaults and results, documented with R's help text translated to Python.
* Results are checked against output written by the R package itself: tables, types, level
  order, messages and warnings, numbers to 1e-9. Base R's rounding, sorting and summation are
  reproduced so values on a rounding boundary come out as R's do.
* Charts are static plotnine figures whose layout decisions (orientation, order, wrapping, bar
  width, axis ceilings, label sizes) match the R package's.
* Decks and Word documents are built with python-pptx and python-docx on the same templates, and
  the Quarto skeletons run Python through Quarto's Jupyter engine.
* Options and YAML profiles are shared with the R package, in the same files and folders.
* The language-forced differences are listed in `CONVENTIONS.md`.
* It also carries the R package's fixes made after 0.7.0. `crosstab()` and `crosstab_banner()`
  handle a question called `value` or `n`. `calc_percentage()` and `crosstab()` keep a
  categorical's own answer order. `bin_numeric()`, `recode_age()` and `recode_generation()`
  return categoricals in band order, so "40-70k" comes before "100-150k".
