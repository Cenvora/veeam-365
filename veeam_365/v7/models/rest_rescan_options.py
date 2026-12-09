from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.rest_item_guid_id import RESTItemGuidId


T = TypeVar("T", bound="RESTRescanOptions")


@_attrs_define
class RESTRescanOptions:
    """
    Attributes:
        proxies (list[RESTItemGuidId] | Unset): Specifies IDs of backup proxy servers that you want to rescan. For more
            information on how to get such IDs, see [Get Backup Proxy Servers](#tag/Proxy/operation/Proxy_GetProxies).
    """

    proxies: list[RESTItemGuidId] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        proxies: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.proxies, Unset):
            proxies = []
            for proxies_item_data in self.proxies:
                proxies_item = proxies_item_data.to_dict()
                proxies.append(proxies_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if proxies is not UNSET:
            field_dict["proxies"] = proxies

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.rest_item_guid_id import RESTItemGuidId  # noqa: PLC0415

        d = dict(src_dict)
        _proxies = d.pop("proxies", UNSET)
        proxies: list[RESTItemGuidId] | Unset = UNSET
        if _proxies is not UNSET:
            proxies = []
            for proxies_item_data in _proxies:
                proxies_item = RESTItemGuidId.from_dict(proxies_item_data)

                proxies.append(proxies_item)

        rest_rescan_options = cls(
            proxies=proxies,
        )

        rest_rescan_options.additional_properties = d
        return rest_rescan_options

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
