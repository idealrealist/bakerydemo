import pytest
from django.test import Client

from tests.helpers.http import assert_response, request, soup, text
from tests.support.cases import Case, ids

from django.apps import apps

PATH = "/contact-us/"
VALID = {"subject": "Hi", "your_name": "Kim", "your_email": "kim@example.com", "purpose": "Question", "body": "Hello"}
THANKS = "We've received your message and will get back to you shortly."


def submissions() -> int:
    return apps.get_model("wagtailforms", "FormSubmission").objects.count()


def without(key):
    return {k: v for k, v in VALID.items() if k != key}


def rejected(resp) -> bool:
    """거부의 외부 관측: 감사 화면이 아니라 문의 폼이 다시 나온다.

    주의(레거시 관측): 템플릿은 subject 오류만 화면에 출력한다(form_page.html). 다른 필드 오류 문구는 보이지 않는다.
    """
    return soup(resp).select_one(".form-page form") is not None and THANKS not in resp.content.decode("utf-8")


FORM_CASES = [
    Case("T-CONTACT-001-FUNC-001", "normal", {"path": PATH},
         {"status": 200, "h1": "Contact Us",
          "fields": ["subject", "your_name", "your_email", "purpose", "body", "csrfmiddlewaretoken"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-CONTACT-001")
@pytest.mark.parametrize("case", FORM_CASES, ids=ids(FORM_CASES))
def test_contact_form_has_fields_and_csrf(client, case):
    # Given: 기준 데이터의 문의 폼(필드 5개)
    # When: 문의 페이지를 연다
    resp = request(client, case.when)
    # Then: POST 폼에 필드 5개·목적 선택지 3개·CSRF 토큰
    assert_response(resp, {k: v for k, v in case.then.items() if k != "fields"})
    form = soup(resp).select_one(".form-page form")
    assert form["method"].upper() == "POST"
    names = {el["name"] for el in form.select("[name]")}
    assert set(case.then["fields"]) <= names
    assert [text(o) for o in form.select('select[name="purpose"] option') if o.get("value")] == ["Comment", "Question", "Feedback"]


SUBMIT_CASES = [
    Case("T-CONTACT-002-INT-001", "normal", {"path": PATH, "method": "post", "data": VALID},
         {"status": 200, "contains": ["Thanks!", THANKS]}),
]


@pytest.mark.int
@pytest.mark.feature("F-CONTACT-002")
@pytest.mark.parametrize("case", SUBMIT_CASES, ids=ids(SUBMIT_CASES))
def test_contact_valid_submission_saves_and_thanks(client, case):
    # Given: 기준 제출 1건
    before = submissions()
    # When: 올바른 값을 제출한다
    resp = request(client, case.when)
    # Then: 감사 화면, 제출 1건 증가
    assert_response(resp, case.then)
    assert submissions() == before + 1


REQUIRED_CASES = [
    Case(tid, "missing", {"path": PATH, "method": "post", "data": without(key)}, {"status": 200}, given={"missing": key})
    for tid, key in [("T-CONTACT-003-FUNC-001", "subject"), ("T-CONTACT-003-FUNC-002", "your_name"),
                     ("T-CONTACT-003-FUNC-003", "your_email"), ("T-CONTACT-003-FUNC-004", "purpose"),
                     ("T-CONTACT-003-FUNC-005", "body")]
]


@pytest.mark.func
@pytest.mark.feature("F-CONTACT-003")
@pytest.mark.parametrize("case", REQUIRED_CASES, ids=ids(REQUIRED_CASES))
def test_contact_missing_required_field_is_rejected(client, case):
    # Given: 필드 하나가 빠진 제출
    before = submissions()
    # When: 제출한다
    resp = request(client, case.when)
    # Then: 폼이 오류와 함께 다시 나오고 저장되지 않는다
    assert_response(resp, case.then)
    assert rejected(resp), f"{case.given['missing']} 누락인데 폼이 다시 나오지 않음"
    if case.given["missing"] == "subject":
        assert soup(resp).select_one('.form-page [role="alert"]') is not None, "subject 오류 문구가 보이지 않음"
    assert submissions() == before


FORMAT_CASES = [
    Case("T-CONTACT-004-FUNC-001", "invalid", {"path": PATH, "method": "post", "data": {**VALID, "your_email": "abc"}}, {"status": 200}),
    Case("T-CONTACT-004-FUNC-002", "invalid", {"path": PATH, "method": "post", "data": {**VALID, "purpose": "Other"}}, {"status": 200}),
]


@pytest.mark.func
@pytest.mark.feature("F-CONTACT-004")
@pytest.mark.parametrize("case", FORMAT_CASES, ids=ids(FORMAT_CASES))
def test_contact_bad_format_is_rejected(client, case):
    # Given: 형식이 틀린 값
    before = submissions()
    # When: 제출한다
    resp = request(client, case.when)
    # Then: 오류, 저장 안 함
    assert_response(resp, case.then)
    assert rejected(resp)
    assert submissions() == before


LENGTH_CASES = [
    Case("T-CONTACT-005-FUNC-001", "boundary_below", {"path": PATH, "method": "post", "data": {**VALID, "subject": "s" * 255}},
         {"status": 200, "contains": [THANKS]}, given={"saved": 1}),
    Case("T-CONTACT-005-FUNC-002", "boundary_above", {"path": PATH, "method": "post", "data": {**VALID, "subject": "s" * 256}},
         {"status": 200, "not_contains": [THANKS]}, given={"saved": 0}),
]


@pytest.mark.func
@pytest.mark.feature("F-CONTACT-005")
@pytest.mark.parametrize("case", LENGTH_CASES, ids=ids(LENGTH_CASES))
def test_contact_single_line_length_boundary(client, case):
    # Given: 255자/256자 제목
    before = submissions()
    # When: 제출한다
    resp = request(client, case.when)
    # Then: 255자는 저장, 256자는 거부
    assert_response(resp, case.then)
    assert submissions() == before + case.given["saved"]


CSRF_CASES = [
    Case("T-CONTACT-006-FUNC-001", "permission", {"path": PATH, "method": "post", "data": VALID}, {"status": 403}),
]


@pytest.mark.func
@pytest.mark.feature("F-CONTACT-006")
@pytest.mark.parametrize("case", CSRF_CASES, ids=ids(CSRF_CASES))
def test_contact_without_csrf_is_forbidden(case):
    # Given: CSRF 검사를 하는 클라이언트, 토큰 없음
    csrf_client = Client(enforce_csrf_checks=True)
    before = submissions()
    # When: 제출한다
    resp = request(csrf_client, case.when)
    # Then: 403, 저장 안 함
    assert_response(resp, case.then)
    assert submissions() == before
