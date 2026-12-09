from http import HTTPStatus
from typing import Any, cast
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.rest_remove_audit_items_options import RESTRemoveAuditItemsOptions
from ...types import Response


def _get_kwargs(
    organization_id: UUID,
    *,
    body: RESTRemoveAuditItemsOptions,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v7/Organizations/{organization_id}/AuditItems/remove".format(
            organization_id=quote(str(organization_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx2.Response) -> Any | RESTExceptionInfo:
    if response.status_code == 200:
        response_200 = cast(Any, None)
        return response_200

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
    organization_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    body: RESTRemoveAuditItemsOptions,
) -> Response[Any | RESTExceptionInfo]:
    """Remove Audit Items

     Removes audit items from a list of users and groups for which Veeam Backup for Microsoft 365 sends
    audit notifications.

    Args:
        organization_id (UUID):
        body (RESTRemoveAuditItemsOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | RESTExceptionInfo]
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
    body: RESTRemoveAuditItemsOptions,
) -> Any | RESTExceptionInfo | None:
    """Remove Audit Items

     Removes audit items from a list of users and groups for which Veeam Backup for Microsoft 365 sends
    audit notifications.

    Args:
        organization_id (UUID):
        body (RESTRemoveAuditItemsOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | RESTExceptionInfo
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
    body: RESTRemoveAuditItemsOptions,
) -> Response[Any | RESTExceptionInfo]:
    """Remove Audit Items

     Removes audit items from a list of users and groups for which Veeam Backup for Microsoft 365 sends
    audit notifications.

    Args:
        organization_id (UUID):
        body (RESTRemoveAuditItemsOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any | RESTExceptionInfo]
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
    body: RESTRemoveAuditItemsOptions,
) -> Any | RESTExceptionInfo | None:
    """Remove Audit Items

     Removes audit items from a list of users and groups for which Veeam Backup for Microsoft 365 sends
    audit notifications.

    Args:
        organization_id (UUID):
        body (RESTRemoveAuditItemsOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Any | RESTExceptionInfo
    """

    return (
        await asyncio_detailed(
            organization_id=organization_id,
            client=client,
            body=body,
        )
    ).parsed
