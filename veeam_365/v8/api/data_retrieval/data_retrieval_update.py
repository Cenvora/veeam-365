from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_data_retrieval_update_from_client import RESTDataRetrievalUpdateFromClient
from ...models.rest_exception_info import RESTExceptionInfo
from ...types import UNSET, Response, Unset


def _get_kwargs(
    data_retrieval_id: UUID,
    *,
    body: RESTDataRetrievalUpdateFromClient,
    force: bool | Unset = False,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    params: dict[str, Any] = {}

    params["force"] = force

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/v8/DataRetrievals/{data_retrieval_id}".format(
            data_retrieval_id=quote(str(data_retrieval_id), safe=""),
        ),
        "params": params,
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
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
    data_retrieval_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTDataRetrievalUpdateFromClient,
    force: bool | Unset = False,
) -> Response[Any | RESTExceptionInfo]:
    """Edit Data Retrieval Job Settings

     Modifies settings of a retrieval job with the specified ID.

    Args:
        data_retrieval_id (UUID):
        force (bool | Unset):  Default: False.
        body (RESTDataRetrievalUpdateFromClient):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        data_retrieval_id=data_retrieval_id,
        body=body,
        force=force,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    data_retrieval_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTDataRetrievalUpdateFromClient,
    force: bool | Unset = False,
) -> Any | RESTExceptionInfo | None:
    """Edit Data Retrieval Job Settings

     Modifies settings of a retrieval job with the specified ID.

    Args:
        data_retrieval_id (UUID):
        force (bool | Unset):  Default: False.
        body (RESTDataRetrievalUpdateFromClient):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | RESTExceptionInfo
    """

    return sync_detailed(
        data_retrieval_id=data_retrieval_id,
        client=client,
        body=body,
        force=force,
    ).parsed


async def asyncio_detailed(
    data_retrieval_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTDataRetrievalUpdateFromClient,
    force: bool | Unset = False,
) -> Response[Any | RESTExceptionInfo]:
    """Edit Data Retrieval Job Settings

     Modifies settings of a retrieval job with the specified ID.

    Args:
        data_retrieval_id (UUID):
        force (bool | Unset):  Default: False.
        body (RESTDataRetrievalUpdateFromClient):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        data_retrieval_id=data_retrieval_id,
        body=body,
        force=force,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    data_retrieval_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTDataRetrievalUpdateFromClient,
    force: bool | Unset = False,
) -> Any | RESTExceptionInfo | None:
    """Edit Data Retrieval Job Settings

     Modifies settings of a retrieval job with the specified ID.

    Args:
        data_retrieval_id (UUID):
        force (bool | Unset):  Default: False.
        body (RESTDataRetrievalUpdateFromClient):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | RESTExceptionInfo
    """

    return (
        await asyncio_detailed(
            data_retrieval_id=data_retrieval_id,
            client=client,
            body=body,
            force=force,
        )
    ).parsed
