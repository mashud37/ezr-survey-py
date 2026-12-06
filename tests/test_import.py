"""Port R's test-import.R: stacking a folder of exports, column blocks, file-name metadata and question rows."""

import warnings

import pandas as pd
import pytest

import ezrsurvey as ez


def test_read_folder_stacks_and_tags_the_source(tmp_path):
    pd.DataFrame({"id": [1, 2], "x": ["a", "b"]}).to_csv(tmp_path / "one.csv", index=False)
    pd.DataFrame({"id": [3, 4], "x": ["c", "d"]}).to_csv(tmp_path / "two.csv", index=False)
    out = ez.read_folder(str(tmp_path))
    assert len(out) == 4
    assert "file" in out.columns
    assert set(out["file"]) == {"one.csv", "two.csv"}
    assert all(isinstance(value, str) for value in out["id"])


def test_read_folder_errors_helpfully(tmp_path):
    with pytest.raises(ValueError):
        ez.read_folder(str(tmp_path / "does-not-exist"))


def test_select_prefix_keeps_id_and_prefixed_columns():
    out = ez.select_prefix(ez.podracing_survey, "demo_", keep="respondent_id")
    assert out.columns[0] == "respondent_id"
    assert all(name.startswith("demo_") for name in out.columns[1:])


def test_select_suffix_keeps_id_and_suffixed_columns():
    out = ez.select_suffix(ez.podracing_survey, "_com", keep="respondent_id")
    assert out.columns[0] == "respondent_id"
    assert set(out.columns[1:]) == {"nps_com", "show_com"}


def test_parse_filename_splits_metadata():
    out = ez.parse_filename(pd.DataFrame({"file": ["podracing_wave1_NA_2026.csv"]}), into=["survey", "wave", "locale", "year"])
    assert out["survey"].tolist() == ["podracing"]
    assert out["year"].tolist() == ["2026"]
    assert "file" in out.columns


def test_a_second_header_row_is_reported(tmp_path):
    (tmp_path / "export.csv").write_text(
        'id,gender,satisfaction\n"Response ID","What is your gender please?","How satisfied were you?"\n'
        "1,Male,Good\n2,Female,Ok\n",
        encoding="utf-8",
    )
    with pytest.warns(UserWarning, match="question wording"):
        ez.read_folder(str(tmp_path))
    assert len(ez.read_folder(str(tmp_path), question_row=False)) == 3
    dropped = ez.read_folder(str(tmp_path), question_row=True)
    assert len(dropped) == 2
    assert dropped["gender"].iloc[0] == "Male"


def test_an_ordinary_export_is_not_mistaken_for_one(tmp_path):
    ez.podracing_survey.head(3).to_csv(tmp_path / "a.csv", index=False)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        ez.read_folder(str(tmp_path))


def write_spss(tmp_path):
    pyreadstat = pytest.importorskip("pyreadstat")
    path = str(tmp_path / "survey.sav")
    frame = pd.DataFrame({
        "gender": [2.0, 1.0, 9.0, 2.0],
        "life": [0.0, 7.0, 10.0, 77.0],
        "age": [34.0, 51.0, 27.0, 68.0],
        "happy": [0.0, 4.0, 10.0, 88.0],
        "left_school": [16.0, 18.0, 96.0, 16.0],
        "children": [0.0, 2.0, 99.0, 1.0],
    })
    happy_labels = {0.0: "Extremely unhappy", 10.0: "Extremely happy", 88.0: "Don't know"}
    happy_labels.update({float(code): str(code) for code in range(1, 10)})
    pyreadstat.write_sav(
        frame, path,
        column_labels={"gender": "Gender of respondent", "life": "How satisfied with life as a whole"},
        variable_value_labels={
            "gender": {1.0: "Male", 2.0: "Female", 9.0: "No answer"},
            "life": {0.0: "Extremely dissatisfied", 10.0: "Extremely satisfied", 77.0: "Refusal"},
            "happy": happy_labels,
            "left_school": {96.0: "Still at college or university"},
        },
        missing_ranges={"gender": [9.0], "life": [77.0], "happy": [88.0], "children": [99.0]},
    )
    return path


def values_of(series):
    return [None if pd.isna(value) else value for value in series]


def test_read_labelled_reads_an_spss_file_with_its_labels(tmp_path):
    out = ez.read_labelled(write_spss(tmp_path))
    assert values_of(out["children"]) == [0, 2, None, 1]
    assert isinstance(out["gender"].dtype, pd.CategoricalDtype)
    assert list(out["gender"].cat.categories) == ["Male", "Female"]
    assert values_of(out["gender"]) == ["Female", "Male", None, "Female"]
    assert pd.api.types.is_float_dtype(out["life"])
    assert values_of(out["life"]) == [0, 7, 10, None]
    assert out.attrs["labels"]["life"] == "How satisfied with life as a whole"
    assert out.attrs["labels"]["gender"] == "Gender of respondent"
    assert values_of(out["age"]) == [34, 51, 27, 68]
    assert pd.api.types.is_float_dtype(out["happy"])
    assert values_of(out["happy"]) == [0, 4, 10, None]


def test_read_labelled_reads_a_stata_file_with_its_labels(tmp_path):
    pyreadstat = pytest.importorskip("pyreadstat")
    path = str(tmp_path / "survey.dta")
    frame = pd.DataFrame({"gender": [2.0, 1.0, "a", 2.0], "life": [0.0, 7.0, 10.0, "a"]})
    pyreadstat.write_dta(
        frame, path,
        variable_value_labels={
            "gender": {1: "Male", 2: "Female", "a": "Refusal"},
            "life": {0: "Extremely dissatisfied", 10: "Extremely satisfied", "a": "Refusal"},
        },
        missing_user_values={"gender": ["a"], "life": ["a"]},
    )
    out = ez.read_labelled(path)
    assert list(out["gender"].cat.categories) == ["Male", "Female"]
    assert values_of(out["gender"]) == ["Female", "Male", None, "Female"]
    assert pd.api.types.is_float_dtype(out["life"])
    assert values_of(out["life"]) == [0, 7, 10, None]


def test_read_labelled_refuses_other_file_types(tmp_path):
    pytest.importorskip("pyreadstat")
    path = tmp_path / "survey.csv"
    path.write_text("a,b\n")
    with pytest.raises(ValueError, match=r"SPSS \(\.sav\) and Stata \(\.dta\)"):
        ez.read_labelled(str(path))


def test_factors_and_numbers_overrule_the_rule_for_the_columns_named(tmp_path):
    path = write_spss(tmp_path)
    out = ez.read_labelled(path, factors=["happy", "left_school"], numbers="gender")
    assert values_of(out["gender"]) == [2, 1, None, 2]
    assert list(out["happy"].cat.categories) == ["Extremely unhappy"] + [str(code) for code in range(1, 10)] + ["Extremely happy"]
    assert values_of(out["happy"]) == ["Extremely unhappy", "4", "Extremely happy", None]
    assert list(out["left_school"].cat.categories) == ["16", "18", "Still at college or university"]
    with pytest.raises(ValueError, match="named in both `factors` and `numbers`: gender"):
        ez.read_labelled(path, factors="gender", numbers="gender")
