from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.rest_list_restore_statistics import RESTListRestoreStatistics
from ...models.rest_restore_to_list_config import RESTRestoreToListConfig
from ...types import Response


def _get_kwargs(
    restore_session_id: UUID,
    site_id: str,
    library_id: str,
    *,
    body: RESTRestoreToListConfig,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v7/RestoreSessions/{restore_session_id}/Organization/Sites/{site_id}/Libraries/{library_id}/restoreTo".format(
            restore_session_id=quote(str(restore_session_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            library_id=quote(str(library_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> RESTExceptionInfo | RESTListRestoreStatistics:
    if response.status_code == 200:
        response_200 = RESTListRestoreStatistics.from_dict(response.json())

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[RESTExceptionInfo | RESTListRestoreStatistics]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    restore_session_id: UUID,
    site_id: str,
    library_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RESTRestoreToListConfig,
) -> Response[RESTExceptionInfo | RESTListRestoreStatistics]:
    """Restore SharePoint Library to Another Location

     Restores a backed-up SharePoint document library with the specified ID to another location.

    Args:
        restore_session_id (UUID):
        site_id (str):
        library_id (str):
        body (RESTRestoreToListConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTListRestoreStatistics]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        site_id=site_id,
        library_id=library_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    restore_session_id: UUID,
    site_id: str,
    library_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RESTRestoreToListConfig,
) -> RESTExceptionInfo | RESTListRestoreStatistics | None:
    """Restore SharePoint Library to Another Location

     Restores a backed-up SharePoint document library with the specified ID to another location.

    Args:
        restore_session_id (UUID):
        site_id (str):
        library_id (str):
        body (RESTRestoreToListConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTListRestoreStatistics
    """

    return sync_detailed(
        restore_session_id=restore_session_id,
        site_id=site_id,
        library_id=library_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    restore_session_id: UUID,
    site_id: str,
    library_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RESTRestoreToListConfig,
) -> Response[RESTExceptionInfo | RESTListRestoreStatistics]:
    """Restore SharePoint Library to Another Location

     Restores a backed-up SharePoint document library with the specified ID to another location.

    Args:
        restore_session_id (UUID):
        site_id (str):
        library_id (str):
        body (RESTRestoreToListConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTListRestoreStatistics]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        site_id=site_id,
        library_id=library_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    restore_session_id: UUID,
    site_id: str,
    library_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RESTRestoreToListConfig,
) -> RESTExceptionInfo | RESTListRestoreStatistics | None:
    """Restore SharePoint Library to Another Location

     Restores a backed-up SharePoint document library with the specified ID to another location.

    Args:
        restore_session_id (UUID):
        site_id (str):
        library_id (str):
        body (RESTRestoreToListConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTListRestoreStatistics
    """

    return (
        await asyncio_detailed(
            restore_session_id=restore_session_id,
            site_id=site_id,
            library_id=library_id,
            client=client,
            body=body,
        )
    ).parsed
