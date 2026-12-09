from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.rest_save_share_point_folders_options import RESTSaveSharePointFoldersOptions
from ...models.share_point_folder_save_folders_action_response_200 import SharePointFolderSaveFoldersActionResponse200
from ...types import Response


def _get_kwargs(
    restore_session_id: UUID,
    site_id: str,
    *,
    body: RESTSaveSharePointFoldersOptions,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v8/RestoreSessions/{restore_session_id}/Organization/Sites/{site_id}/Folders/save".format(
            restore_session_id=quote(str(restore_session_id), safe=""),
            site_id=quote(str(site_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> RESTExceptionInfo | SharePointFolderSaveFoldersActionResponse200:
    if response.status_code == 200:
        response_200 = SharePointFolderSaveFoldersActionResponse200.from_dict(response.content)

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[RESTExceptionInfo | SharePointFolderSaveFoldersActionResponse200]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    restore_session_id: UUID,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RESTSaveSharePointFoldersOptions,
) -> Response[RESTExceptionInfo | SharePointFolderSaveFoldersActionResponse200]:
    """Save SharePoint Folders

     Saves backed-up SharePoint library folders.

    SharePoint library folders are always saved in a ZIP archive. When you save library folders, the
    request command archives the library folders and places the ZIP archive in a temporary folder on the
    Veeam Backup for Microsoft 365 server. After that, the archive is transferred as application/octet-
    stream media to the client. To download, read or perform other actions with the octet-stream, use
    features of programming languages.

    If downloading of the octet-stream was interrupted for some reason, you can send the request again
    and download the file from the temporary folder.

    Args:
        restore_session_id (UUID):
        site_id (str):
        body (RESTSaveSharePointFoldersOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | SharePointFolderSaveFoldersActionResponse200]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        site_id=site_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    restore_session_id: UUID,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RESTSaveSharePointFoldersOptions,
) -> RESTExceptionInfo | SharePointFolderSaveFoldersActionResponse200 | None:
    """Save SharePoint Folders

     Saves backed-up SharePoint library folders.

    SharePoint library folders are always saved in a ZIP archive. When you save library folders, the
    request command archives the library folders and places the ZIP archive in a temporary folder on the
    Veeam Backup for Microsoft 365 server. After that, the archive is transferred as application/octet-
    stream media to the client. To download, read or perform other actions with the octet-stream, use
    features of programming languages.

    If downloading of the octet-stream was interrupted for some reason, you can send the request again
    and download the file from the temporary folder.

    Args:
        restore_session_id (UUID):
        site_id (str):
        body (RESTSaveSharePointFoldersOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | SharePointFolderSaveFoldersActionResponse200
    """

    return sync_detailed(
        restore_session_id=restore_session_id,
        site_id=site_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    restore_session_id: UUID,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RESTSaveSharePointFoldersOptions,
) -> Response[RESTExceptionInfo | SharePointFolderSaveFoldersActionResponse200]:
    """Save SharePoint Folders

     Saves backed-up SharePoint library folders.

    SharePoint library folders are always saved in a ZIP archive. When you save library folders, the
    request command archives the library folders and places the ZIP archive in a temporary folder on the
    Veeam Backup for Microsoft 365 server. After that, the archive is transferred as application/octet-
    stream media to the client. To download, read or perform other actions with the octet-stream, use
    features of programming languages.

    If downloading of the octet-stream was interrupted for some reason, you can send the request again
    and download the file from the temporary folder.

    Args:
        restore_session_id (UUID):
        site_id (str):
        body (RESTSaveSharePointFoldersOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | SharePointFolderSaveFoldersActionResponse200]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        site_id=site_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    restore_session_id: UUID,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RESTSaveSharePointFoldersOptions,
) -> RESTExceptionInfo | SharePointFolderSaveFoldersActionResponse200 | None:
    """Save SharePoint Folders

     Saves backed-up SharePoint library folders.

    SharePoint library folders are always saved in a ZIP archive. When you save library folders, the
    request command archives the library folders and places the ZIP archive in a temporary folder on the
    Veeam Backup for Microsoft 365 server. After that, the archive is transferred as application/octet-
    stream media to the client. To download, read or perform other actions with the octet-stream, use
    features of programming languages.

    If downloading of the octet-stream was interrupted for some reason, you can send the request again
    and download the file from the temporary folder.

    Args:
        restore_session_id (UUID):
        site_id (str):
        body (RESTSaveSharePointFoldersOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | SharePointFolderSaveFoldersActionResponse200
    """

    return (
        await asyncio_detailed(
            restore_session_id=restore_session_id,
            site_id=site_id,
            client=client,
            body=body,
        )
    ).parsed
