from backend.schemas import FollowUpRequest


def test_follow_up_request_requires_a_detailed_question() -> None:
    try:
        FollowUpRequest(run_id="run", question="short")
    except ValueError:
        return
    raise AssertionError("Expected short follow-up question to fail validation")
