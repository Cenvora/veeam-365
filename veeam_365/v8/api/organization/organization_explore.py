from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.rest_organization_explore_options import RESTOrganizationExploreOptions
from ...models.rest_restore_session import RESTRestoreSession
from ...types import Response


def _get_kwargs(
    organization_id: UUID,
    *,
    body: RESTOrganizationExploreOptions,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v8/Organizations/{organization_id}/explore".format(
            organization_id=quote(str(organization_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> RESTExceptionInfo | RESTRestoreSession:
    if response.status_code == 201:
        response_201 = RESTRestoreSession.from_dict(response.json())

        return response_201

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[RESTExceptionInfo | RESTRestoreSession]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    organization_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTOrganizationExploreOptions,
) -> Response[RESTExceptionInfo | RESTRestoreSession]:
    """Create Restore Session for Organization by Organization ID

     Creates and starts a restore session to explore and restore data from backups for an organization
    with the specified ID.

    Args:
        organization_id (UUID):
        body (RESTOrganizationExploreOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTRestoreSession]
    """

    kwargs = _get_kwargs(
        organization_id=organization_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    organization_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTOrganizationExploreOptions,
) -> RESTExceptionInfo | RESTRestoreSession | None:
    """Create Restore Session for Organization by Organization ID

     Creates and starts a restore session to explore and restore data from backups for an organization
    with the specified ID.

    Args:
        organization_id (UUID):
        body (RESTOrganizationExploreOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTRestoreSession
    """

    return sync_detailed(
        organization_id=organization_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    organization_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTOrganizationExploreOptions,
) -> Response[RESTExceptionInfo | RESTRestoreSession]:
    """Create Restore Session for Organization by Organization ID

     Creates and starts a restore session to explore and restore data from backups for an organization
    with the specified ID.

    Args:
        organization_id (UUID):
        body (RESTOrganizationExploreOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTRestoreSession]
    """

    kwargs = _get_kwargs(
        organization_id=organization_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    organization_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTOrganizationExploreOptions,
) -> RESTExceptionInfo | RESTRestoreSession | None:
    """Create Restore Session for Organization by Organization ID

     Creates and starts a restore session to explore and restore data from backups for an organization
    with the specified ID.

    Args:
        organization_id (UUID):
        body (RESTOrganizationExploreOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTRestoreSession
    """

    return (
        await asyncio_detailed(
            organization_id=organization_id,
            client=client,
            body=body,
        )
    ).parsed
