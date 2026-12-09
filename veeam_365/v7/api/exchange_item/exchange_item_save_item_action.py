from http import HTTPStatus
from typing import Any
from urllib.parse import quote
from uuid import UUID

import httpx2

from ...client import AuthenticatedClient, Client
from ...models.exchange_item_save_item_action_response_200 import ExchangeItemSaveItemActionResponse200
from ...models.rest_exception_info import RESTExceptionInfo
from ...types import Response


def _get_kwargs(
    restore_session_id: UUID,
    mailbox_id: UUID,
    item_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/v7/RestoreSessions/{restore_session_id}/organization/mailboxes/{mailbox_id}/items/{item_id}/save".format(
            restore_session_id=quote(str(restore_session_id), safe=""),
            mailbox_id=quote(str(mailbox_id), safe=""),
            item_id=quote(str(item_id), safe=""),
        ),
    }

    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> ExchangeItemSaveItemActionResponse200 | RESTExceptionInfo:
    if response.status_code == 200:
        response_200 = ExchangeItemSaveItemActionResponse200.from_dict(response.content)

        return response_200

    response_default = RESTExceptionInfo.from_dict(response.json())

    return response_default


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[ExchangeItemSaveItemActionResponse200 | RESTExceptionInfo]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    restore_session_id: UUID,
    mailbox_id: UUID,
    item_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[ExchangeItemSaveItemActionResponse200 | RESTExceptionInfo]:
    """Save Mailbox Item

     Saves a backed-up item with the specified ID to a file in the MSG format (Outlook Message File).

    When you save a backed-up item, the request command saves the item to a file in the MSG format and
    transfers it to application/octet-stream media.

    If downloading of the octet-stream was interrupted for some reason, you can send the request again
    and download the file from the temporary folder.

    Args:
        restore_session_id (UUID):
        mailbox_id (UUID):
        item_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ExchangeItemSaveItemActionResponse200 | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        mailbox_id=mailbox_id,
        item_id=item_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


def sync(
    restore_session_id: UUID,
    mailbox_id: UUID,
    item_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> ExchangeItemSaveItemActionResponse200 | RESTExceptionInfo | None:
    """Save Mailbox Item

     Saves a backed-up item with the specified ID to a file in the MSG format (Outlook Message File).

    When you save a backed-up item, the request command saves the item to a file in the MSG format and
    transfers it to application/octet-stream media.

    If downloading of the octet-stream was interrupted for some reason, you can send the request again
    and download the file from the temporary folder.

    Args:
        restore_session_id (UUID):
        mailbox_id (UUID):
        item_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ExchangeItemSaveItemActionResponse200 | RESTExceptionInfo
    """

    return sync_detailed(
        restore_session_id=restore_session_id,
        mailbox_id=mailbox_id,
        item_id=item_id,
        client=client,
    ).parsed


async def asyncio_detailed(
    restore_session_id: UUID,
    mailbox_id: UUID,
    item_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[ExchangeItemSaveItemActionResponse200 | RESTExceptionInfo]:
    """Save Mailbox Item

     Saves a backed-up item with the specified ID to a file in the MSG format (Outlook Message File).

    When you save a backed-up item, the request command saves the item to a file in the MSG format and
    transfers it to application/octet-stream media.

    If downloading of the octet-stream was interrupted for some reason, you can send the request again
    and download the file from the temporary folder.

    Args:
        restore_session_id (UUID):
        mailbox_id (UUID):
        item_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[ExchangeItemSaveItemActionResponse200 | RESTExceptionInfo]
    """

    kwargs = _get_kwargs(
        restore_session_id=restore_session_id,
        mailbox_id=mailbox_id,
        item_id=item_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)


async def asyncio(
    restore_session_id: UUID,
    mailbox_id: UUID,
    item_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> ExchangeItemSaveItemActionResponse200 | RESTExceptionInfo | None:
    """Save Mailbox Item

     Saves a backed-up item with the specified ID to a file in the MSG format (Outlook Message File).

    When you save a backed-up item, the request command saves the item to a file in the MSG format and
    transfers it to application/octet-stream media.

    If downloading of the octet-stream was interrupted for some reason, you can send the request again
    and download the file from the temporary folder.

    Args:
        restore_session_id (UUID):
        mailbox_id (UUID):
        item_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        ExchangeItemSaveItemActionResponse200 | RESTExceptionInfo
    """

    return (
        await asyncio_detailed(
            restore_session_id=restore_session_id,
            mailbox_id=mailbox_id,
            item_id=item_id,
            client=client,
        )
    ).parsed
