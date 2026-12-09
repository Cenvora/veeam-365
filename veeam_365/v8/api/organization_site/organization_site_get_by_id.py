from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.organization_site_get_by_id_data_source import OrganizationSiteGetByIdDataSource
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.rest_site import RESTSite
from ...types import UNSET, Response, Unset


def _get_kwargs(
    organization_id: UUID,
    site_id: str,
    *,
    data_source: OrganizationSiteGetByIdDataSource | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_data_source: str | Unset = UNSET
    if not isinstance(data_source, Unset):
        json_data_source = data_source.value

    params["dataSource"] = json_data_source

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v8/Organizations/{organization_id}/Sites/{site_id}".format(
            organization_id=quote(str(organization_id), safe=""),
            site_id=quote(str(site_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(*, client: AuthenticatedClient | Client, response: httpx2.Response) -> RESTExceptionInfo | RESTSite:
    if response.status_code == 200:
        response_200 = RESTSite.from_dict(response.json())

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[RESTExceptionInfo | RESTSite]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    organization_id: UUID,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    data_source: OrganizationSiteGetByIdDataSource | Unset = UNSET,
) -> Response[RESTExceptionInfo | RESTSite]:
    """Get SharePoint Site

     Returns a resource representation of an organization site with the specified ID.

    Args:
        organization_id (UUID):
        site_id (str):
        data_source (OrganizationSiteGetByIdDataSource | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTSite]
    """

    kwargs = _get_kwargs(
        organization_id=organization_id,
        site_id=site_id,
        data_source=data_source,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    organization_id: UUID,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    data_source: OrganizationSiteGetByIdDataSource | Unset = UNSET,
) -> RESTExceptionInfo | RESTSite | None:
    """Get SharePoint Site

     Returns a resource representation of an organization site with the specified ID.

    Args:
        organization_id (UUID):
        site_id (str):
        data_source (OrganizationSiteGetByIdDataSource | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTSite
    """

    return sync_detailed(
        organization_id=organization_id,
        site_id=site_id,
        client=client,
        data_source=data_source,
    ).parsed


async def asyncio_detailed(
    organization_id: UUID,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    data_source: OrganizationSiteGetByIdDataSource | Unset = UNSET,
) -> Response[RESTExceptionInfo | RESTSite]:
    """Get SharePoint Site

     Returns a resource representation of an organization site with the specified ID.

    Args:
        organization_id (UUID):
        site_id (str):
        data_source (OrganizationSiteGetByIdDataSource | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTSite]
    """

    kwargs = _get_kwargs(
        organization_id=organization_id,
        site_id=site_id,
        data_source=data_source,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    organization_id: UUID,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    data_source: OrganizationSiteGetByIdDataSource | Unset = UNSET,
) -> RESTExceptionInfo | RESTSite | None:
    """Get SharePoint Site

     Returns a resource representation of an organization site with the specified ID.

    Args:
        organization_id (UUID):
        site_id (str):
        data_source (OrganizationSiteGetByIdDataSource | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTSite
    """

    return (
        await asyncio_detailed(
            organization_id=organization_id,
            site_id=site_id,
            client=client,
            data_source=data_source,
        )
    ).parsed
