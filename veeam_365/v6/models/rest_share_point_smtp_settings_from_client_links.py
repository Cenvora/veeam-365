from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.rest_link_hal import RESTLinkHAL


T = TypeVar("T", bound="RESTSharePointSmtpSettingsFromClientLinks")


@_attrs_define
class RESTSharePointSmtpSettingsFromClientLinks:
    additional_properties: dict[str, RESTLinkHAL] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:

        field_dict: dict[str, Any] = {}
        for prop_name, prop in self.additional_properties.items():
            field_dict[prop_name] = prop.to_dict()

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.rest_link_hal import RESTLinkHAL  # noqa: PLC0415

        d = dict(src_dict)
        rest_share_point_smtp_settings_from_client_links = cls()

        additional_properties = {}
        for prop_name, prop_dict in d.items():
            additional_property = RESTLinkHAL.from_dict(prop_dict)

            additional_properties[prop_name] = additional_property

        rest_share_point_smtp_settings_from_client_links.additional_properties = additional_properties
        return rest_share_point_smtp_settings_from_client_links

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> RESTLinkHAL:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: RESTLinkHAL) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
