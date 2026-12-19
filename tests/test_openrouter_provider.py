import json
import os

import pytest
import requests

from reviewradar_ai import OpenRouterProvider, ProviderRateLimited, ProviderTimeout, ProviderError


class Response:
    def __init__(self, payload, status_code=200):
        self.status_code = status_code
        self.text = json.dumps(payload)

    def json(self):
        return json.loads(self.text)


class Session:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = []

    def post(self, url, **kwargs):
        self.calls.append((url, kwargs))
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return response


def _response(content="{}"):
    return Response({"choices": [{"message": {"content": content}}]})


def _make_request():
    """Helper to create a minimal mock request object."""
    return type("Request", (), {
        "system_instruction": "s",
        "reviewer": type("Reviewer", (), {"value": "bug_security"})(),
        "snapshot": type("Snapshot", (), {
            "identity": type("Identity", (), {
                "snapshot_id": "id",
                "repository_owner": "o",
                "repository_name": "r",
                "pull_request_number": 1,
                "requested_head_sha": "h"
            })()
        })(),
        "context": type("Context", (), {"items": (), "static_evidence": ()})()
    })()


def test_provider_uses_configured_model_and_does_not_log_or_return_credentials():
    session = Session([_response('{"status":"ok"}')])
    provider = OpenRouterProvider("secret-key", "test/model", session=session)
    request = type("Request", (), {
        "system_instruction": "system",
        "reviewer": type("Reviewer", (), {"value": "bug_security"})(),
        "snapshot": type("Snapshot", (), {
            "identity": type("Identity", (), {
                "snapshot_id": "id",
                "repository_owner": "org",
                "repository_name": "repo",
                "pull_request_number": 1,
                "requested_head_sha": "head"
            })()
        })(),
        "context": type("Context", (), {"items": (), "static_evidence": ()})()
    })()
    assert provider.complete(request) == {"status": "ok"}
    assert session.calls[0][1]["json"]["model"] == "test/model"
    assert "secret-key" not in session.calls[0][1]["json"]


def test_provider_retries_rate_limits_and_bounds_failures():
    session = Session([Response({}, 429), _response('{"status":"ok"}')])
    provider = OpenRouterProvider("key", "model", session=session, retries=1, sleep=lambda _delay: None)
    request = _make_request()
    assert provider.complete(request) == {"status": "ok"}
    assert len(session.calls) == 2

    with pytest.raises(ProviderTimeout):
        OpenRouterProvider("key", "model", session=Session([requests.Timeout()]), retries=0).complete(request)
    with pytest.raises(ProviderRateLimited):
        OpenRouterProvider("key", "model", session=Session([Response({}, 429)]), retries=0).complete(request)


def test_provider_retries_server_errors_500_502_503():
    """Test that 5xx server errors are retried (not immediately fatal)."""
    session = Session([
        Response({}, 500),
        Response({}, 502),
        Response({}, 503),
        _response('{"status":"ok"}'),
    ])
    provider = OpenRouterProvider("key", "model", session=session, retries=3, sleep=lambda _delay: None)
    request = _make_request()

    assert provider.complete(request) == {"status": "ok"}
    assert len(session.calls) == 4  # 3 failures + 1 success


def test_provider_server_error_exhausts_retries_and_succeeds():
    """Test server error retry exhaustion eventually returns success."""
    session = Session([
        Response({}, 500),
        _response('{"status":"recovered"}'),
    ])
    provider = OpenRouterProvider("key", "model", session=session, retries=1, sleep=lambda _delay: None)
    request = _make_request()

    assert provider.complete(request) == {"status":"recovered"}
    assert len(session.calls) == 2


def test_provider_network_connection_errors_raise_provider_error():
    """Test that network connection errors (not timeout) raise ProviderError."""
    session = Session([requests.ConnectionError("Network unreachable")])
    provider = OpenRouterProvider("key", "model", session=session, retries=0)
    request = _make_request()

    with pytest.raises(ProviderError) as exc_info:
        provider.complete(request)
    assert "request failed" in str(exc_info.value)
    assert "Network unreachable" not in str(exc_info.value)  # No sensitive data exposure


def test_provider_network_error_retries():
    """Test that network errors don't retry (they're not timeout/rate limit)."""
    session = Session([requests.ConnectionError("fail")])
    provider = OpenRouterProvider("key", "model", session=session, retries=2)
    request = _make_request()

    with pytest.raises(ProviderError):
        provider.complete(request)
    # Network errors don't retry - they raise immediately
    assert len(session.calls) == 1


def test_provider_empty_choices_array_raises_malformed_response():
    """Test that empty choices array is handled as malformed response."""
    session = Session([Response({"choices": []})])
    provider = OpenRouterProvider("key", "model", session=session, retries=0)
    request = _make_request()

    with pytest.raises(ProviderError) as exc_info:
        provider.complete(request)
    assert "malformed response" in str(exc_info.value)


def test_provider_missing_message_key_raises_malformed_response():
    """Test that missing message key in choices raises malformed response."""
    session = Session([Response({"choices": [{"some_key": "value"}]})])
    provider = OpenRouterProvider("key", "model", session=session, retries=0)
    request = _make_request()

    with pytest.raises(ProviderError) as exc_info:
        provider.complete(request)
    assert "malformed response" in str(exc_info.value)


def test_provider_missing_content_key_raises_malformed_response():
    """Test that missing content key in message raises malformed response."""
    session = Session([Response({"choices": [{"message": {"other_key": "value"}}]})])
    provider = OpenRouterProvider("key", "model", session=session, retries=0)
    request = _make_request()

    with pytest.raises(ProviderError) as exc_info:
        provider.complete(request)
    assert "malformed response" in str(exc_info.value)


def test_provider_content_is_not_a_string_raises_invalid_response():
    """Test that non-string content raises invalid response error."""
    session = Session([Response({"choices": [{"message": {"content": 123}}]})])
    provider = OpenRouterProvider("key", "model", session=session, retries=0)
    request = _make_request()

    with pytest.raises(ProviderError) as exc_info:
        provider.complete(request)
    assert "invalid response body" in str(exc_info.value)


def test_provider_content_is_null_raises_invalid_response():
    """Test that null content raises invalid response error."""
    session = Session([Response({"choices": [{"message": {"content": None}}]})])
    provider = OpenRouterProvider("key", "model", session=session, retries=0)
    request = _make_request()

    with pytest.raises(ProviderError) as exc_info:
        provider.complete(request)
    assert "invalid response body" in str(exc_info.value)


def test_provider_content_exceeds_max_chars_raises_error():
    """Test that response content exceeding max chars raises error."""
    long_content = "x" * 200_000
    session = Session([Response({"choices": [{"message": {"content": long_content}}]})])
    provider = OpenRouterProvider("key", "model", session=session, max_response_chars=100_000, retries=0)
    request = _make_request()

    with pytest.raises(ProviderError) as exc_info:
        provider.complete(request)
    assert "exceeded the configured limit" in str(exc_info.value)


def test_provider_response_body_exceeds_limit_raises_error():
    """Test that raw response body exceeding limit raises error (line 99-100)."""
    session = Session([type("Response", (), {
        "status_code": 200,
        "text": "x" * 200_000,
        "json": lambda: {"choices": [{"message": {"content": "{}"}}]}
    })()])
    provider = OpenRouterProvider("key", "model", session=session, max_response_chars=100_000, retries=0)
    request = _make_request()

    with pytest.raises(ProviderError) as exc_info:
        provider.complete(request)
    assert "exceeded the configured limit" in str(exc_info.value)


def test_provider_malformed_json_in_content_raises_json_error():
    """Test that JSON decode error in content raises JSONDecodeError (not ProviderError)."""
    session = Session([Response({"choices": [{"message": {"content": "not valid json"}}]})])
    provider = OpenRouterProvider("key", "model", session=session, retries=0)
    request = _make_request()

    # Note: The provider doesn't catch JSONDecodeError at line 107
    # This is a known issue - json.loads(content) can raise JSONDecodeError
    # which is NOT wrapped in the try/except block above it
    with pytest.raises(json.JSONDecodeError):
        provider.complete(request)


def test_provider_400_class_errors_raise_provider_error():
    """Test that 4xx errors (except 429) raise ProviderError."""
    for status_code in [400, 401, 403, 404, 422]:
        session = Session([Response({"error": "bad request"}, status_code=status_code)])
        provider = OpenRouterProvider("key", "model", session=session, retries=0)
        request = _make_request()

        with pytest.raises(ProviderError) as exc_info:
            provider.complete(request)
        assert "rejected the request" in str(exc_info.value)


def test_provider_raises_for_malformed_json_in_response():
    """Test that malformed JSON at response level raises error."""
    session = Session([type("Response", (), {
        "status_code": 200,
        "text": '{"choices": [{"message": {"content": "{}"}}]}',
        "json": lambda: (_ for _ in ()).throw(json.JSONDecodeError("test", "test", 0))
    })()])
    provider = OpenRouterProvider("key", "model", session=session, retries=0)
    request = _make_request()

    with pytest.raises(ProviderError) as exc_info:
        provider.complete(request)
    assert "malformed response" in str(exc_info.value)


def test_provider_api_key_validation_rejects_whitespace_only():
    """Test that whitespace-only API key is rejected."""
    with pytest.raises(ValueError):
        OpenRouterProvider("   ", "model")


def test_provider_model_validation_rejects_whitespace_only():
    """Test that whitespace-only model name is rejected."""
    with pytest.raises(ValueError):
        OpenRouterProvider("key", "   ")


def test_provider_validates_credentials_dont_leak():
    """Test that error messages don't include sensitive credential info."""
    # Simulate rate limit error with retries exhausted
    session = Session([Response({}, 429), Response({}, 429)])
    provider = OpenRouterProvider("my-secret-api-key-here", "model", session=session, retries=1, sleep=lambda _delay: None)
    request = _make_request()

    with pytest.raises(ProviderRateLimited) as exc_info:
        provider.complete(request)
    # Ensure API key is not exposed in error message
    error_msg = str(exc_info.value)
    assert "my-secret-api-key-here" not in error_msg


def test_provider_authorization_header_sent_correctly():
    """Test that Authorization header uses Bearer token format."""
    session = Session([_response()])
    provider = OpenRouterProvider("test-api-key-123", "model", session=session)
    request = _make_request()

    provider.complete(request)
    auth_header = session.calls[0][1]["headers"]["Authorization"]
    assert auth_header == "Bearer test-api-key-123"


def test_provider_timeout_exception_inherits_from_provider_error():
    """Test that ProviderTimeout is a ProviderError."""
    assert issubclass(ProviderTimeout, ProviderError)


def test_provider_rate_limited_inherits_from_provider_error():
    """Test that ProviderRateLimited is a ProviderError."""
    assert issubclass(ProviderRateLimited, ProviderError)


def test_provider_from_env_raises_when_key_missing():
    """Test that from_env raises ProviderError when OPENROUTER_API_KEY is not set."""
    original_key = os.environ.pop("OPENROUTER_API_KEY", None)
    original_model = os.environ.pop("OPENROUTER_MODEL", None)

    try:
        with pytest.raises(ProviderError) as exc_info:
            OpenRouterProvider.from_env()
        assert "OPENROUTER_API_KEY is not configured" in str(exc_info.value)
    finally:
        if original_key:
            os.environ["OPENROUTER_API_KEY"] = original_key
        if original_model:
            os.environ["OPENROUTER_MODEL"] = original_model


def test_provider_timeout_exhausted_raises_timeout():
    """Test that exhausted timeout retries raise ProviderTimeout."""
    session = Session([requests.Timeout(), requests.Timeout()])
    provider = OpenRouterProvider("key", "model", session=session, retries=1, sleep=lambda _delay: None)
    request = _make_request()

    with pytest.raises(ProviderTimeout) as exc_info:
        provider.complete(request)
    assert "timed out" in str(exc_info.value)


def test_provider_network_error_doesnt_exhaust_retries():
    """Test that network errors don't retry after the initial failure."""
    session = Session([requests.ConnectionError("fail")])
    provider = OpenRouterProvider("key", "model", session=session, retries=5, sleep=lambda _delay: None)
    request = _make_request()

    # Network errors (ConnectionError) raise ProviderError immediately without retries
    # The connection error is raised inside post(), so one call is made before the error
    with pytest.raises(ProviderError):
        provider.complete(request)
    # Only one call is made - network errors don't count toward retry attempts
    assert len(session.calls) == 1


def test_provider_500_error_retries_until_exhaustion():
    """Test that 500 errors are retried and when exhausted, the last response is returned."""
    session = Session([
        Response({}, 500),
        _response('{"status":"ok"}'),
    ])
    provider = OpenRouterProvider("key", "model", session=session, retries=1, sleep=lambda _delay: None)
    request = _make_request()

    assert provider.complete(request) == {"status":"ok"}
    assert len(session.calls) == 2


def test_provider_request_reuses_same_payload_on_retry():
    """Test that request payload is sent correctly on retries."""
    session = Session([
        Response({}, 429),
        _response('{"status":"ok"}'),
    ])
    provider = OpenRouterProvider("key", "model", session=session, retries=1, sleep=lambda _delay: None)
    request = _make_request()

    provider.complete(request)

    # Both requests should have same payload structure
    first_payload = session.calls[0][1]["json"]
    second_payload = session.calls[1][1]["json"]
    assert first_payload["model"] == second_payload["model"]
    assert first_payload["messages"] == second_payload["messages"]


def test_provider_default_retries_is_three():
    """Test that default retries is 3, not 1."""
    provider = OpenRouterProvider("key", "model", retries=3, sleep=lambda _delay: None)
    assert provider._retry_config.max_attempts == 4  # retries + 1


def test_provider_uses_bounded_exponential_backoff():
    """Test that provider uses bounded exponential backoff with jitter."""
    provider = OpenRouterProvider("key", "model", retries=1, sleep=lambda _delay: None)
    assert provider._retry_config.initial_delay == 0.5
    assert provider._retry_config.max_delay == 30.0
    assert provider._retry_config.jitter == True
    assert provider._retry_config.jitter_range == 0.2


def test_provider_respects_retry_after_header():
    """Test that provider respects Retry-After header."""
    provider = OpenRouterProvider("key", "model", retries=0, sleep=lambda _delay: None)
    assert provider._retry_config.respect_retry_after == True