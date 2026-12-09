import datetime
from http import HTTPStatus
from typing import Any

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.page_of_rest_job_session import PageOfRESTJobSession
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.rest_job_session_type import RESTJobSessionType
from ...types import UNSET, Response, Unset


def _get_kwargs(
    *,
    job_type: RESTJobSessionType | Unset = UNSET,
    end_time_lower_bound: datetime.datetime | Unset = UNSET,
    limit: int | Unset = UNSET,
    offset: int | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_job_type: str | Unset = UNSET
    if not isinstance(job_type, Unset):
        json_job_type = job_type.value

    params["jobType"] = json_job_type

    json_end_time_lower_bound: str | Unset = UNSET
    if not isinstance(end_time_lower_bound, Unset):
        json_end_time_lower_bound = end_time_lower_bound.isoformat()
    params["endTimeLowerBound"] = json_end_time_lower_bound

    params["limit"] = limit

    params["offset"] = offset

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v6/JobSessions",
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> PageOfRESTJobSession | RESTExceptionInfo:
    if response.status_code == 200:
        response_200 = PageOfRESTJobSession.from_dict(response.json())

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[PageOfRESTJobSession | RESTExceptionInfo]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    *,
    client: AuthenticatedClient | Client,
    job_type: RESTJobSessionType | Unset = UNSET,
    end_time_lower_bound: datetime.datetime | Unset = UNSET,
    limit: int | Unset = UNSET,
    offset: int | Unset = UNSET,
) -> Response[PageOfRESTJobSession | RESTExceptionInfo]:
    """
    Args:
        job_type (RESTJobSessionType | Unset):
        end_time_lower_bound (datetime.datetime | Unset):
        limit (int | Unset):
        offset (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PageOfRESTJobSession | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        job_type=job_type,
        end_time_lower_bound=end_time_lower_bound,
        limit=limit,
        offset=offset,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    *,
    client: AuthenticatedClient | Client,
    job_type: RESTJobSessionType | Unset = UNSET,
    end_time_lower_bound: datetime.datetime | Unset = UNSET,
    limit: int | Unset = UNSET,
    offset: int | Unset = UNSET,
) -> PageOfRESTJobSession | RESTExceptionInfo | None:
    """
    Args:
        job_type (RESTJobSessionType | Unset):
        end_time_lower_bound (datetime.datetime | Unset):
        limit (int | Unset):
        offset (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PageOfRESTJobSession | RESTExceptionInfo
    """

    return sync_detailed(
        client=client,
        job_type=job_type,
        end_time_lower_bound=end_time_lower_bound,
        limit=limit,
        offset=offset,
    ).parsed


async def asyncio_detailed(
    *,
    client: AuthenticatedClient | Client,
    job_type: RESTJobSessionType | Unset = UNSET,
    end_time_lower_bound: datetime.datetime | Unset = UNSET,
    limit: int | Unset = UNSET,
    offset: int | Unset = UNSET,
) -> Response[PageOfRESTJobSession | RESTExceptionInfo]:
    """
    Args:
        job_type (RESTJobSessionType | Unset):
        end_time_lower_bound (datetime.datetime | Unset):
        limit (int | Unset):
        offset (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PageOfRESTJobSession | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        job_type=job_type,
        end_time_lower_bound=end_time_lower_bound,
        limit=limit,
        offset=offset,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    *,
    client: AuthenticatedClient | Client,
    job_type: RESTJobSessionType | Unset = UNSET,
    end_time_lower_bound: datetime.datetime | Unset = UNSET,
    limit: int | Unset = UNSET,
    offset: int | Unset = UNSET,
) -> PageOfRESTJobSession | RESTExceptionInfo | None:
    """
    Args:
        job_type (RESTJobSessionType | Unset):
        end_time_lower_bound (datetime.datetime | Unset):
        limit (int | Unset):
        offset (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PageOfRESTJobSession | RESTExceptionInfo
    """

    return (
        await asyncio_detailed(
            client=client,
            job_type=job_type,
            end_time_lower_bound=end_time_lower_bound,
            limit=limit,
            offset=offset,
        )
    ).parsed
