import pytest

from studytracker.db import REPORT_CREDIT, REPORT_EXAM
from studytracker.errors import GradeOutOfRangeError
from studytracker.services import GradeService


@pytest.mark.parametrize(
    ("raw_grade", "report_form", "expected"),
    [
        (" 5 ", REPORT_EXAM, "5"),
        (" Зачет ", REPORT_CREDIT, "зачёт"),
    ],
)
def test_valid_grade_is_normalized(raw_grade, report_form, expected):
    assert GradeService._check_grade(raw_grade, report_form) == expected


@pytest.mark.parametrize(
    ("raw_grade", "report_form"),
    [
        ("6", REPORT_EXAM),
        ("5", REPORT_CREDIT),
    ],
)
def test_invalid_grade_raises_st001(raw_grade, report_form):
    with pytest.raises(GradeOutOfRangeError) as error:
        GradeService._check_grade(raw_grade, report_form)

    assert error.value.code == "ST001"
    assert error.value.field == "grade"

