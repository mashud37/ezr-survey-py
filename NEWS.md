# ezrsurvey for Python 0.9.0 (unreleased)

* `pip install ezrsurvey` installs everything the package uses. The extras `drivers`, `excel`,
  `reports`, `quotes`, `repel`, `labelled`, and `all` are gone, and their packages are now
  ordinary dependencies.

# ezrsurvey for Python 0.8.0

Matches the R package `ezrsurvey` 0.8.0.

* `set_weights("anweight")` and `weights="anweight"` use a weight column that comes with the
  data, such as the European Social Survey's analysis weight, in place of a raking scheme. The
  column is scaled to mean 1 and `set_weights()` reports its design effect, as for raked weights.
* `diagnose()` and `precision_summary()` allow for weights: estimates are weighted and errors use
  the effective sample size. Both gain `weights`, and `diagnose()` gains an `n_eff` column.
* `calc_percentage_multi()` allows for weights: a check-all-that-apply table gains a `wpct` column
  when weights are active, and a `weights` argument, as in `calc_percentage()`. Banner tables and
  `export_summary_xlsx()` tabulate these questions unweighted.
* `read_labelled()` reads one `.sav` or `.dta` file through pyreadstat (the new `labelled`
  extra). Declared missing codes become missing, fully labelled columns become categoricals in
  code order, scales labelled only at their ends stay numeric, and the question wording is in
  `frame.attrs["labels"]`, because pandas columns carry no attributes. `factors` and `numbers`
  overrule the rule for the columns you name.
* `plot_nps()` labels detractors, passives and promoters with the shares `calc_nps()` reports.
  The labels were the sums of the rounded bars, which could be a point off.
* `calc_percentage()` and `calc_percentage_multi()` with `sort="desc"` or `"asc"` now order by the
  count, so answers that tie after rounding follow their real order.
* Printing a banner table wider than the console no longer raises `ValueError` on pandas 2:
  `attrs["banner_spanners"]` is now a dict of lists, not a DataFrame.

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
