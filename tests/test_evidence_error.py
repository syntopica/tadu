from tadu.evidence_error import EvidenceError


def test_keeps_code_and_message() -> None:
    error = EvidenceError("V020", "escapes")
    assert (error.code, error.message, str(error)) == ("V020", "escapes", "escapes")
