from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.rest_share_point_smtp_settings_from_client_actions import RESTSharePointSmtpSettingsFromClientActions
    from ..models.rest_share_point_smtp_settings_from_client_links import RESTSharePointSmtpSettingsFromClientLinks


T = TypeVar("T", bound="RESTSharePointSmtpSettingsFromClient")


@_attrs_define
class RESTSharePointSmtpSettingsFromClient:
    """
    Attributes:
        user_password (str | Unset): Specifies a password.
        enable_notification (bool | None | Unset): Defines whether Veeam Explorer will send email notifications.
        server (str | Unset): Specifies the full DNS name or IP address of the SMTP server for sending email
            notifications.
        port (int | None | Unset): Specifies the port used for connection to the SMTP server.
        from_ (str | Unset): Specifies email address of the notification sender.
        use_authentication (bool | None | Unset): Defines whether the SMTP server requires authentication.
        use_ssl (bool | None | Unset): Defines whether Veeam Explorer uses a secure connection to transmit email
            notifications.
        username (str | Unset): Specifies the user name of the account used for authentication to the SMTP server.
        field_links (RESTSharePointSmtpSettingsFromClientLinks | Unset):
        field_actions (RESTSharePointSmtpSettingsFromClientActions | Unset):
    """

    user_password: str | Unset = UNSET
    enable_notification: bool | None | Unset = UNSET
    server: str | Unset = UNSET
    port: int | None | Unset = UNSET
    from_: str | Unset = UNSET
    use_authentication: bool | None | Unset = UNSET
    use_ssl: bool | None | Unset = UNSET
    username: str | Unset = UNSET
    field_links: RESTSharePointSmtpSettingsFromClientLinks | Unset = UNSET
    field_actions: RESTSharePointSmtpSettingsFromClientActions | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        user_password = self.user_password

        enable_notification: bool | None | Unset
        if isinstance(self.enable_notification, Unset):
            enable_notification = UNSET
        else:
            enable_notification = self.enable_notification

        server = self.server

        port: int | None | Unset
        if isinstance(self.port, Unset):
            port = UNSET
        else:
            port = self.port

        from_ = self.from_

        use_authentication: bool | None | Unset
        if isinstance(self.use_authentication, Unset):
            use_authentication = UNSET
        else:
            use_authentication = self.use_authentication

        use_ssl: bool | None | Unset
        if isinstance(self.use_ssl, Unset):
            use_ssl = UNSET
        else:
            use_ssl = self.use_ssl

        username = self.username

        field_links: dict[str, Any] | Unset = UNSET
        if not isinstance(self.field_links, Unset):
            field_links = self.field_links.to_dict()

        field_actions: dict[str, Any] | Unset = UNSET
        if not isinstance(self.field_actions, Unset):
            field_actions = self.field_actions.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if user_password is not UNSET:
            field_dict["userPassword"] = user_password
        if enable_notification is not UNSET:
            field_dict["enableNotification"] = enable_notification
        if server is not UNSET:
            field_dict["server"] = server
        if port is not UNSET:
            field_dict["port"] = port
        if from_ is not UNSET:
            field_dict["from"] = from_
        if use_authentication is not UNSET:
            field_dict["useAuthentication"] = use_authentication
        if use_ssl is not UNSET:
            field_dict["useSSL"] = use_ssl
        if username is not UNSET:
            field_dict["username"] = username
        if field_links is not UNSET:
            field_dict["_links"] = field_links
        if field_actions is not UNSET:
            field_dict["_actions"] = field_actions

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.rest_share_point_smtp_settings_from_client_actions import (
            RESTSharePointSmtpSettingsFromClientActions,  # noqa: PLC0415
        )
        from ..models.rest_share_point_smtp_settings_from_client_links import RESTSharePointSmtpSettingsFromClientLinks  # noqa: PLC0415

        d = dict(src_dict)
        user_password = d.pop("userPassword", UNSET)

        def _parse_enable_notification(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        enable_notification = _parse_enable_notification(d.pop("enableNotification", UNSET))

        server = d.pop("server", UNSET)

        def _parse_port(data: object) -> int | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(int | None | Unset, data)

        port = _parse_port(d.pop("port", UNSET))

        from_ = d.pop("from", UNSET)

        def _parse_use_authentication(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        use_authentication = _parse_use_authentication(d.pop("useAuthentication", UNSET))

        def _parse_use_ssl(data: object) -> bool | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(bool | None | Unset, data)

        use_ssl = _parse_use_ssl(d.pop("useSSL", UNSET))

        username = d.pop("username", UNSET)

        _field_links = d.pop("_links", UNSET)
        field_links: RESTSharePointSmtpSettingsFromClientLinks | Unset
        if isinstance(_field_links, Unset):
            field_links = UNSET
        else:
            field_links = RESTSharePointSmtpSettingsFromClientLinks.from_dict(_field_links)

        _field_actions = d.pop("_actions", UNSET)
        field_actions: RESTSharePointSmtpSettingsFromClientActions | Unset
        if isinstance(_field_actions, Unset):
            field_actions = UNSET
        else:
            field_actions = RESTSharePointSmtpSettingsFromClientActions.from_dict(_field_actions)

        rest_share_point_smtp_settings_from_client = cls(
            user_password=user_password,
            enable_notification=enable_notification,
            server=server,
            port=port,
            from_=from_,
            use_authentication=use_authentication,
            use_ssl=use_ssl,
            username=username,
            field_links=field_links,
            field_actions=field_actions,
        )

        rest_share_point_smtp_settings_from_client.additional_properties = d
        return rest_share_point_smtp_settings_from_client

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
