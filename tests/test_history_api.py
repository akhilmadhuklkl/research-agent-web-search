from fastapi import HTTPException

from backend import main


def test_history_endpoint_validates_limit() -> None:
    try:
        main.get_research_history(0)
    except HTTPException as error:
        assert error.status_code == 422
    else:
        raise AssertionError("Expected invalid history limit to fail")
