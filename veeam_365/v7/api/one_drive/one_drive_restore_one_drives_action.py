from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_bulk_restore_config import RESTBulkRestoreConfig
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.rest_share_point_bulk_restore_statistics import RESTSharePointBulkRestoreStatistics
from ...types import Response


def _get_kwargs(
    restore_session_id: UUID,
    *,
    body: RESTBulkRestoreConfig,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v7/RestoreSessions/{restore_session_id}/Organization/OneDrives/restore".format(
            restore_session_id=quote(str(restore_session_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> RESTExceptionInfo | RESTSharePointBulkRestoreStatistics:
    if response.status_code == 200:
        response_200 = RESTSharePointBulkRestoreStatistics.from_dict(response.json())

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[RESTExceptionInfo | RESTSharePointBulkRestoreStatistics]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    restore_session_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTBulkRestoreConfig,
) -> Response[RESTExceptionInfo | RESTSharePointBulkRestoreStatistics]:
    """Bulk Restore of OneDrives

     Performs a bulk restore of backed-up OneDrives.

    Args:
        restore_session_id (UUID):
        body (RESTBulkRestoreConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTSharePointBulkRestoreStatistics]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    restore_session_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTBulkRestoreConfig,
) -> RESTExceptionInfo | RESTSharePointBulkRestoreStatistics | None:
    """Bulk Restore of OneDrives

     Performs a bulk restore of backed-up OneDrives.

    Args:
        restore_session_id (UUID):
        body (RESTBulkRestoreConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTSharePointBulkRestoreStatistics
    """

    return sync_detailed(
        restore_session_id=restore_session_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    restore_session_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTBulkRestoreConfig,
) -> Response[RESTExceptionInfo | RESTSharePointBulkRestoreStatistics]:
    """Bulk Restore of OneDrives

     Performs a bulk restore of backed-up OneDrives.

    Args:
        restore_session_id (UUID):
        body (RESTBulkRestoreConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTSharePointBulkRestoreStatistics]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    restore_session_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTBulkRestoreConfig,
) -> RESTExceptionInfo | RESTSharePointBulkRestoreStatistics | None:
    """Bulk Restore of OneDrives

     Performs a bulk restore of backed-up OneDrives.

    Args:
        restore_session_id (UUID):
        body (RESTBulkRestoreConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTSharePointBulkRestoreStatistics
    """

    return (
        await asyncio_detailed(
            restore_session_id=restore_session_id,
            client=client,
            body=body,
        )
    ).parsed
