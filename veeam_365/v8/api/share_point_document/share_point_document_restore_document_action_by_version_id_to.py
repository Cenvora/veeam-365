from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_async_restore_response import RESTAsyncRestoreResponse
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.rest_restore_to_version_config import RESTRestoreToVersionConfig
from ...types import Response


def _get_kwargs(
    restore_session_id: UUID,
    site_id: str,
    document_id: str,
    version_id: int,
    *,
    body: RESTRestoreToVersionConfig,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v8/RestoreSessions/{restore_session_id}/Organization/Sites/{site_id}/Documents/{document_id}/Versions/{version_id}/restoreTo".format(
            restore_session_id=quote(str(restore_session_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            document_id=quote(str(document_id), safe=""),
            version_id=quote(str(version_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> RESTAsyncRestoreResponse | RESTExceptionInfo:
    if response.status_code == 200:
        response_200 = RESTAsyncRestoreResponse.from_dict(response.json())

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[RESTAsyncRestoreResponse | RESTExceptionInfo]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    restore_session_id: UUID,
    site_id: str,
    document_id: str,
    version_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: RESTRestoreToVersionConfig,
) -> Response[RESTAsyncRestoreResponse | RESTExceptionInfo]:
    """Restore Version of SharePoint Document to Another Location

     Restores a specific version of a backed-up SharePoint document to another location.

    Args:
        restore_session_id (UUID):
        site_id (str):
        document_id (str):
        version_id (int):
        body (RESTRestoreToVersionConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTAsyncRestoreResponse | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        site_id=site_id,
        document_id=document_id,
        version_id=version_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    restore_session_id: UUID,
    site_id: str,
    document_id: str,
    version_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: RESTRestoreToVersionConfig,
) -> RESTAsyncRestoreResponse | RESTExceptionInfo | None:
    """Restore Version of SharePoint Document to Another Location

     Restores a specific version of a backed-up SharePoint document to another location.

    Args:
        restore_session_id (UUID):
        site_id (str):
        document_id (str):
        version_id (int):
        body (RESTRestoreToVersionConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTAsyncRestoreResponse | RESTExceptionInfo
    """

    return sync_detailed(
        restore_session_id=restore_session_id,
        site_id=site_id,
        document_id=document_id,
        version_id=version_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    restore_session_id: UUID,
    site_id: str,
    document_id: str,
    version_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: RESTRestoreToVersionConfig,
) -> Response[RESTAsyncRestoreResponse | RESTExceptionInfo]:
    """Restore Version of SharePoint Document to Another Location

     Restores a specific version of a backed-up SharePoint document to another location.

    Args:
        restore_session_id (UUID):
        site_id (str):
        document_id (str):
        version_id (int):
        body (RESTRestoreToVersionConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTAsyncRestoreResponse | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        site_id=site_id,
        document_id=document_id,
        version_id=version_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    restore_session_id: UUID,
    site_id: str,
    document_id: str,
    version_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: RESTRestoreToVersionConfig,
) -> RESTAsyncRestoreResponse | RESTExceptionInfo | None:
    """Restore Version of SharePoint Document to Another Location

     Restores a specific version of a backed-up SharePoint document to another location.

    Args:
        restore_session_id (UUID):
        site_id (str):
        document_id (str):
        version_id (int):
        body (RESTRestoreToVersionConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTAsyncRestoreResponse | RESTExceptionInfo
    """

    return (
        await asyncio_detailed(
            restore_session_id=restore_session_id,
            site_id=site_id,
            document_id=document_id,
            version_id=version_id,
            client=client,
            body=body,
        )
    ).parsed
