from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.rest_rbac_item_type import RESTRbacItemType
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.rest_rbac_group import RESTRbacGroup
    from ..models.rest_rbac_group_item_links import RESTRbacGroupItemLinks


T = TypeVar("T", bound="RESTRbacGroupItem")


@_attrs_define
class RESTRbacGroupItem:
    """
    Attributes:
        type_ (RESTRbacItemType | Unset): Type of the managed object.
        group (RESTRbacGroup | Unset):
        id (str | Unset): ID of the organization group.
        field_links (RESTRbacGroupItemLinks | Unset):
    """

    type_: RESTRbacItemType | Unset = UNSET
    group: RESTRbacGroup | Unset = UNSET
    id: str | Unset = UNSET
    field_links: RESTRbacGroupItemLinks | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        type_: str | Unset = UNSET
        if not isinstance(self.type_, Unset):
            type_ = self.type_.value

        group: dict[str, Any] | Unset = UNSET
        if not isinstance(self.group, Unset):
            group = self.group.to_dict()

        id = self.id

        field_links: dict[str, Any] | Unset = UNSET
        if not isinstance(self.field_links, Unset):
            field_links = self.field_links.to_dict()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if type_ is not UNSET:
            field_dict["type"] = type_
        if group is not UNSET:
            field_dict["group"] = group
        if id is not UNSET:
            field_dict["id"] = id
        if field_links is not UNSET:
            field_dict["_links"] = field_links

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.rest_rbac_group import RESTRbacGroup  # noqa: PLC0415
        from ..models.rest_rbac_group_item_links import RESTRbacGroupItemLinks  # noqa: PLC0415

        d = dict(src_dict)
        _type_ = d.pop("type", UNSET)
        type_: RESTRbacItemType | Unset
        if isinstance(_type_, Unset):
            type_ = UNSET
        else:
            type_ = RESTRbacItemType(_type_)

        _group = d.pop("group", UNSET)
        group: RESTRbacGroup | Unset
        if isinstance(_group, Unset):
            group = UNSET
        else:
            group = RESTRbacGroup.from_dict(_group)

        id = d.pop("id", UNSET)

        _field_links = d.pop("_links", UNSET)
        field_links: RESTRbacGroupItemLinks | Unset
        if isinstance(_field_links, Unset):
            field_links = UNSET
        else:
            field_links = RESTRbacGroupItemLinks.from_dict(_field_links)

        rest_rbac_group_item = cls(
            type_=type_,
            group=group,
            id=id,
            field_links=field_links,
        )

        rest_rbac_group_item.additional_properties = d
        return rest_rbac_group_item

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
