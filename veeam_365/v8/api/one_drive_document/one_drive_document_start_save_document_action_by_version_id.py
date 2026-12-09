from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.rest_exception_info import RESTExceptionInfo
from ...models.rest_start_export_to_object_storage_response import RESTStartExportToObjectStorageResponse
from ...models.rest_start_save_one_drive_document_options import RESTStartSaveOneDriveDocumentOptions
from ...types import Response


def _get_kwargs(
    restore_session_id: UUID,
    one_drive_id: str,
    document_id: UUID,
    version_id: int,
    *,
    body: RESTStartSaveOneDriveDocumentOptions,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v8/RestoreSessions/{restore_session_id}/Organization/OneDrives/{one_drive_id}/Documents/{document_id}/Versions/{version_id}/startSave".format(
            restore_session_id=quote(str(restore_session_id), safe=""),
            one_drive_id=quote(str(one_drive_id), safe=""),
            document_id=quote(str(document_id), safe=""),
            version_id=quote(str(version_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> RESTExceptionInfo | RESTStartExportToObjectStorageResponse:
    if response.status_code == 200:
        response_200 = RESTStartExportToObjectStorageResponse.from_dict(response.json())

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[RESTExceptionInfo | RESTStartExportToObjectStorageResponse]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    restore_session_id: UUID,
    one_drive_id: str,
    document_id: UUID,
    version_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: RESTStartSaveOneDriveDocumentOptions,
) -> Response[RESTExceptionInfo | RESTStartExportToObjectStorageResponse]:
    """Get Save Version of OneDrive Document Operation ID

     Creates and starts an asynchronous operation to save a specific version of a backed-up OneDrive
    document with the specified ID to Azure Blob Storage and returns the operation ID.

    Args:
        restore_session_id (UUID):
        one_drive_id (str):
        document_id (UUID):
        version_id (int):
        body (RESTStartSaveOneDriveDocumentOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTStartExportToObjectStorageResponse]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        one_drive_id=one_drive_id,
        document_id=document_id,
        version_id=version_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    restore_session_id: UUID,
    one_drive_id: str,
    document_id: UUID,
    version_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: RESTStartSaveOneDriveDocumentOptions,
) -> RESTExceptionInfo | RESTStartExportToObjectStorageResponse | None:
    """Get Save Version of OneDrive Document Operation ID

     Creates and starts an asynchronous operation to save a specific version of a backed-up OneDrive
    document with the specified ID to Azure Blob Storage and returns the operation ID.

    Args:
        restore_session_id (UUID):
        one_drive_id (str):
        document_id (UUID):
        version_id (int):
        body (RESTStartSaveOneDriveDocumentOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTStartExportToObjectStorageResponse
    """

    return sync_detailed(
        restore_session_id=restore_session_id,
        one_drive_id=one_drive_id,
        document_id=document_id,
        version_id=version_id,
        client=client,
        body=body,
    ).parsed


async def asyncio_detailed(
    restore_session_id: UUID,
    one_drive_id: str,
    document_id: UUID,
    version_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: RESTStartSaveOneDriveDocumentOptions,
) -> Response[RESTExceptionInfo | RESTStartExportToObjectStorageResponse]:
    """Get Save Version of OneDrive Document Operation ID

     Creates and starts an asynchronous operation to save a specific version of a backed-up OneDrive
    document with the specified ID to Azure Blob Storage and returns the operation ID.

    Args:
        restore_session_id (UUID):
        one_drive_id (str):
        document_id (UUID):
        version_id (int):
        body (RESTStartSaveOneDriveDocumentOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[RESTExceptionInfo | RESTStartExportToObjectStorageResponse]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        one_drive_id=one_drive_id,
        document_id=document_id,
        version_id=version_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    restore_session_id: UUID,
    one_drive_id: str,
    document_id: UUID,
    version_id: int,
    *,
    client: AuthenticatedClient | Client,
    body: RESTStartSaveOneDriveDocumentOptions,
) -> RESTExceptionInfo | RESTStartExportToObjectStorageResponse | None:
    """Get Save Version of OneDrive Document Operation ID

     Creates and starts an asynchronous operation to save a specific version of a backed-up OneDrive
    document with the specified ID to Azure Blob Storage and returns the operation ID.

    Args:
        restore_session_id (UUID):
        one_drive_id (str):
        document_id (UUID):
        version_id (int):
        body (RESTStartSaveOneDriveDocumentOptions):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        RESTExceptionInfo | RESTStartExportToObjectStorageResponse
    """

    return (
        await asyncio_detailed(
            restore_session_id=restore_session_id,
            one_drive_id=one_drive_id,
            document_id=document_id,
            version_id=version_id,
            client=client,
            body=body,
        )
    ).parsed
