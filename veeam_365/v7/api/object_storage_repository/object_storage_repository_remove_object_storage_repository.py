from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_exception_info import RESTExceptionInfo
from ...types import Response


def _get_kwargs(
    repository_id: UUID,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/v7/objectstoragerepositories/{repository_id}".format(
            repository_id=quote(str(repository_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx2.Response) -> Any | RESTExceptionInfo:
    if response.status_code == 204:
        response_204 = cast(Any, None)
        return response_204

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[Any | RESTExceptionInfo]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    repository_id: UUID,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any | RESTExceptionInfo]:
    """Remove Object Storage

     Removes an object storage with the specified ID from the Veeam Backup for Microsoft 365
    infrastructure.

    Consider the following: <ul> <li>You cannot remove an object storage that is in use by an extended
    backup repository.</li> <li>When removing an object storage from the Veeam Backup for Microsoft 365
    infrastructure, the backup data will not be removed from this storage.</li> </ul>

    Args:
        repository_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        repository_id=repository_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    repository_id: UUID,
    *,
    client: AuthenticatedClient | Client,
) -> Any | RESTExceptionInfo | None:
    """Remove Object Storage

     Removes an object storage with the specified ID from the Veeam Backup for Microsoft 365
    infrastructure.

    Consider the following: <ul> <li>You cannot remove an object storage that is in use by an extended
    backup repository.</li> <li>When removing an object storage from the Veeam Backup for Microsoft 365
    infrastructure, the backup data will not be removed from this storage.</li> </ul>

    Args:
        repository_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | RESTExceptionInfo
    """

    return sync_detailed(
        repository_id=repository_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    repository_id: UUID,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any | RESTExceptionInfo]:
    """Remove Object Storage

     Removes an object storage with the specified ID from the Veeam Backup for Microsoft 365
    infrastructure.

    Consider the following: <ul> <li>You cannot remove an object storage that is in use by an extended
    backup repository.</li> <li>When removing an object storage from the Veeam Backup for Microsoft 365
    infrastructure, the backup data will not be removed from this storage.</li> </ul>

    Args:
        repository_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        repository_id=repository_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    repository_id: UUID,
    *,
    client: AuthenticatedClient | Client,
) -> Any | RESTExceptionInfo | None:
    """Remove Object Storage

     Removes an object storage with the specified ID from the Veeam Backup for Microsoft 365
    infrastructure.

    Consider the following: <ul> <li>You cannot remove an object storage that is in use by an extended
    backup repository.</li> <li>When removing an object storage from the Veeam Backup for Microsoft 365
    infrastructure, the backup data will not be removed from this storage.</li> </ul>

    Args:
        repository_id (UUID):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | RESTExceptionInfo
    """

    return (
        await asyncio_detailed(
            repository_id=repository_id,
            client=client,
        )
    ).parsed
