from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.page_of_rest_one_drive_folder import PageOfRESTOneDriveFolder
from ...models.rest_exception_info import RESTExceptionInfo
from ...types import UNSET, Response, Unset


def _get_kwargs(
    restore_session_id: UUID,
    one_drive_id: str,
    folder_id: UUID,
    *,
    offset: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["offset"] = offset

    params["limit"] = limit

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/v7/RestoreSessions/{restore_session_id}/Organization/OneDrives/{one_drive_id}/Folders/{folder_id}/Versions".format(
            restore_session_id=quote(str(restore_session_id), safe=""),
            one_drive_id=quote(str(one_drive_id), safe=""),
            folder_id=quote(str(folder_id), safe=""),
        ),
        "params": params,
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> PageOfRESTOneDriveFolder | RESTExceptionInfo:
    if response.status_code == 200:
        response_200 = PageOfRESTOneDriveFolder.from_dict(response.json())

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[PageOfRESTOneDriveFolder | RESTExceptionInfo]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    restore_session_id: UUID,
    one_drive_id: str,
    folder_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    offset: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> Response[PageOfRESTOneDriveFolder | RESTExceptionInfo]:
    """Get All Versions of OneDrive Folder

     Returns a collection of versions of a backed-up OneDrive folder with the specified ID.

    When you get OneDrive folder versions, the server returns information about previous versions of the
    folder. To get the latest version, use either [Get OneDrive
    Folder](#tag/OneDriveFolder/operation/OneDriveFolder_GetById) or [Get Specific Version of OneDrive
    Folder](#tag/OneDriveFolder/operation/OneDriveFolder_GetByIdByVersionId).

    Args:
        restore_session_id (UUID):
        one_drive_id (str):
        folder_id (UUID):
        offset (int | Unset):
        limit (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PageOfRESTOneDriveFolder | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        one_drive_id=one_drive_id,
        folder_id=folder_id,
        offset=offset,
        limit=limit,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    restore_session_id: UUID,
    one_drive_id: str,
    folder_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    offset: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> PageOfRESTOneDriveFolder | RESTExceptionInfo | None:
    """Get All Versions of OneDrive Folder

     Returns a collection of versions of a backed-up OneDrive folder with the specified ID.

    When you get OneDrive folder versions, the server returns information about previous versions of the
    folder. To get the latest version, use either [Get OneDrive
    Folder](#tag/OneDriveFolder/operation/OneDriveFolder_GetById) or [Get Specific Version of OneDrive
    Folder](#tag/OneDriveFolder/operation/OneDriveFolder_GetByIdByVersionId).

    Args:
        restore_session_id (UUID):
        one_drive_id (str):
        folder_id (UUID):
        offset (int | Unset):
        limit (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PageOfRESTOneDriveFolder | RESTExceptionInfo
    """

    return sync_detailed(
        restore_session_id=restore_session_id,
        one_drive_id=one_drive_id,
        folder_id=folder_id,
        client=client,
        offset=offset,
        limit=limit,
    ).parsed


async def asyncio_detailed(
    restore_session_id: UUID,
    one_drive_id: str,
    folder_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    offset: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> Response[PageOfRESTOneDriveFolder | RESTExceptionInfo]:
    """Get All Versions of OneDrive Folder

     Returns a collection of versions of a backed-up OneDrive folder with the specified ID.

    When you get OneDrive folder versions, the server returns information about previous versions of the
    folder. To get the latest version, use either [Get OneDrive
    Folder](#tag/OneDriveFolder/operation/OneDriveFolder_GetById) or [Get Specific Version of OneDrive
    Folder](#tag/OneDriveFolder/operation/OneDriveFolder_GetByIdByVersionId).

    Args:
        restore_session_id (UUID):
        one_drive_id (str):
        folder_id (UUID):
        offset (int | Unset):
        limit (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[PageOfRESTOneDriveFolder | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        one_drive_id=one_drive_id,
        folder_id=folder_id,
        offset=offset,
        limit=limit,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    restore_session_id: UUID,
    one_drive_id: str,
    folder_id: UUID,
    *,
    client: AuthenticatedClient | Client,
    offset: int | Unset = UNSET,
    limit: int | Unset = UNSET,
) -> PageOfRESTOneDriveFolder | RESTExceptionInfo | None:
    """Get All Versions of OneDrive Folder

     Returns a collection of versions of a backed-up OneDrive folder with the specified ID.

    When you get OneDrive folder versions, the server returns information about previous versions of the
    folder. To get the latest version, use either [Get OneDrive
    Folder](#tag/OneDriveFolder/operation/OneDriveFolder_GetById) or [Get Specific Version of OneDrive
    Folder](#tag/OneDriveFolder/operation/OneDriveFolder_GetByIdByVersionId).

    Args:
        restore_session_id (UUID):
        one_drive_id (str):
        folder_id (UUID):
        offset (int | Unset):
        limit (int | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        PageOfRESTOneDriveFolder | RESTExceptionInfo
    """

    return (
        await asyncio_detailed(
            restore_session_id=restore_session_id,
            one_drive_id=one_drive_id,
            folder_id=folder_id,
            client=client,
            offset=offset,
            limit=limit,
        )
    ).parsed
