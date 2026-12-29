"""Transport failures classified by the original exception type."""

import httpx

from core.models import FofaError, FofaErrorCode

INTERRUPTIONS = (httpx.RemoteProtocolError, httpx.NetworkError, httpx.TimeoutException, ConnectionResetError)


def transport_error() -> FofaError:
    return FofaError(FofaErrorCode.TRANSPORT_ERROR, "Remote connection interrupted or timed out.", retryable=True)
