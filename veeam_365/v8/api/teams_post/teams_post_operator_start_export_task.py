from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.rest_operator_start_export_task_options import RESTOperatorStartExportTaskOptions
from ...models.rest_operator_start_export_task_response import RESTOperatorStartExportTaskResponse
from ...types import Response


def _get_kwargs(
    restore_session_id: UUID,
    team_id: UUID,
    *,
    body: RESTOperatorStartExportTaskOptions,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v8/RestoreSessions/{restore_session_id}/organization/teams/{team_id}/posts/operatorStartExportTask".format(
            restore_session_id=quote(str(restore_session_id), safe=""),
            team_id=quote(str(team_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> RESTExceptionInfo | RESTOperatorStartExportTaskResponse:
    if response.status_code == 200:
        response_200 = RESTOperatorStartExportTaskResponse.from_dict(response.json())

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[RESTExceptionInfo | RESTOperatorStartExportTaskResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    restore_session_id: UUID,
    team_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTOperatorStartExportTaskOptions,
) -> Response[RESTExceptionInfo | RESTOperatorStartExportTaskResponse]:
    """Get Export by Restore Operator Task ID

     Creates a task to export posts and returns the task ID.

    Args:
        restore_session_id (UUID):
        team_id (UUID):
        body (RESTOperatorStartExportTaskOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTOperatorStartExportTaskResponse]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        team_id=team_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    restore_session_id: UUID,
    team_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTOperatorStartExportTaskOptions,
) -> RESTExceptionInfo | RESTOperatorStartExportTaskResponse | None:
    """Get Export by Restore Operator Task ID

     Creates a task to export posts and returns the task ID.

    Args:
        restore_session_id (UUID):
        team_id (UUID):
        body (RESTOperatorStartExportTaskOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTOperatorStartExportTaskResponse
    """

    return sync_detailed(
        restore_session_id=restore_session_id,
        team_id=team_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    restore_session_id: UUID,
    team_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTOperatorStartExportTaskOptions,
) -> Response[RESTExceptionInfo | RESTOperatorStartExportTaskResponse]:
    """Get Export by Restore Operator Task ID

     Creates a task to export posts and returns the task ID.

    Args:
        restore_session_id (UUID):
        team_id (UUID):
        body (RESTOperatorStartExportTaskOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTOperatorStartExportTaskResponse]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        team_id=team_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    restore_session_id: UUID,
    team_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTOperatorStartExportTaskOptions,
) -> RESTExceptionInfo | RESTOperatorStartExportTaskResponse | None:
    """Get Export by Restore Operator Task ID

     Creates a task to export posts and returns the task ID.

    Args:
        restore_session_id (UUID):
        team_id (UUID):
        body (RESTOperatorStartExportTaskOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTOperatorStartExportTaskResponse
    """

    return (
        await asyncio_detailed(
            restore_session_id=restore_session_id,
            team_id=team_id,
            client=client,
            body=body,
        )
    ).parsed
