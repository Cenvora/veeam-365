from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.teams_post_download_exported_posts_response_200 import TeamsPostDownloadExportedPostsResponse200
from ...types import UNSET, Response


def _get_kwargs(
    restore_session_id: UUID,
    team_id: UUID,
    request_export_id: UUID,
    *,
    auth_code: str,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["authCode"] = auth_code

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v7/RestoreSessions/{restore_session_id}/organization/teams/{team_id}/posts/operatorExport/{request_export_id}".format(
            restore_session_id=quote(str(restore_session_id), safe=""),
            team_id=quote(str(team_id), safe=""),
            request_export_id=quote(str(request_export_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> RESTExceptionInfo | TeamsPostDownloadExportedPostsResponse200:
    if response.status_code == 200:
        response_200 = TeamsPostDownloadExportedPostsResponse200.from_dict(response.content)

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[RESTExceptionInfo | TeamsPostDownloadExportedPostsResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    restore_session_id: UUID,
    team_id: UUID,
    request_export_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    auth_code: str,
) -> Response[RESTExceptionInfo | TeamsPostDownloadExportedPostsResponse200]:
    """Get Exported Posts by Restore Operator

     Returns a file in the HTML format which contains exported posts.

    Args:
        restore_session_id (UUID):
        team_id (UUID):
        request_export_id (UUID):
        auth_code (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | TeamsPostDownloadExportedPostsResponse200]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        team_id=team_id,
        request_export_id=request_export_id,
        auth_code=auth_code,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    restore_session_id: UUID,
    team_id: UUID,
    request_export_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    auth_code: str,
) -> RESTExceptionInfo | TeamsPostDownloadExportedPostsResponse200 | None:
    """Get Exported Posts by Restore Operator

     Returns a file in the HTML format which contains exported posts.

    Args:
        restore_session_id (UUID):
        team_id (UUID):
        request_export_id (UUID):
        auth_code (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | TeamsPostDownloadExportedPostsResponse200
    """

    return sync_detailed(
        restore_session_id=restore_session_id,
        team_id=team_id,
        request_export_id=request_export_id,
        client=client,
        auth_code=auth_code,
    ).parsed


async def asyncio_detailed(
    restore_session_id: UUID,
    team_id: UUID,
    request_export_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    auth_code: str,
) -> Response[RESTExceptionInfo | TeamsPostDownloadExportedPostsResponse200]:
    """Get Exported Posts by Restore Operator

     Returns a file in the HTML format which contains exported posts.

    Args:
        restore_session_id (UUID):
        team_id (UUID):
        request_export_id (UUID):
        auth_code (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | TeamsPostDownloadExportedPostsResponse200]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        team_id=team_id,
        request_export_id=request_export_id,
        auth_code=auth_code,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    restore_session_id: UUID,
    team_id: UUID,
    request_export_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    auth_code: str,
) -> RESTExceptionInfo | TeamsPostDownloadExportedPostsResponse200 | None:
    """Get Exported Posts by Restore Operator

     Returns a file in the HTML format which contains exported posts.

    Args:
        restore_session_id (UUID):
        team_id (UUID):
        request_export_id (UUID):
        auth_code (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | TeamsPostDownloadExportedPostsResponse200
    """

    return (
        await asyncio_detailed(
            restore_session_id=restore_session_id,
            team_id=team_id,
            request_export_id=request_export_id,
            client=client,
            auth_code=auth_code,
        )
    ).parsed
