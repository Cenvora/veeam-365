from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.rest_export_to_object_storage_options import RESTExportToObjectStorageOptions
    from ..models.rest_one_drive_document import RESTOneDriveDocument


T = TypeVar("T", bound="RESTStartSaveOneDriveDocumentsOptions")


@_attrs_define
class RESTStartSaveOneDriveDocumentsOptions:
    """
    Attributes:
        object_storage (RESTExportToObjectStorageOptions | Unset):
        documents (list[RESTOneDriveDocument] | Unset): Specifies IDs of the OneDrive documents that you want to save.
            For more information on how to get such IDs, see [Get OneDrive
            Documents](OneDriveDocument#operation/OneDriveDocument_Get).
    """

    object_storage: RESTExportToObjectStorageOptions | Unset = UNSET
    documents: list[RESTOneDriveDocument] | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        object_storage: dict[str, Any] | Unset = UNSET
        if not isinstance(self.object_storage, Unset):
            object_storage = self.object_storage.to_dict()

        documents: list[dict[str, Any]] | Unset = UNSET
        if not isinstance(self.documents, Unset):
            documents = []
            for documents_item_data in self.documents:
                documents_item = documents_item_data.to_dict()
                documents.append(documents_item)

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update({})
        if object_storage is not UNSET:
            field_dict["objectStorage"] = object_storage
        if documents is not UNSET:
            field_dict["documents"] = documents

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.rest_export_to_object_storage_options import RESTExportToObjectStorageOptions  # noqa: PLC0415
        from ..models.rest_one_drive_document import RESTOneDriveDocument  # noqa: PLC0415

        d = dict(src_dict)
        _object_storage = d.pop("objectStorage", UNSET)
        object_storage: RESTExportToObjectStorageOptions | Unset
        if isinstance(_object_storage, Unset):
            object_storage = UNSET
        else:
            object_storage = RESTExportToObjectStorageOptions.from_dict(_object_storage)

        _documents = d.pop("documents", UNSET)
        documents: list[RESTOneDriveDocument] | Unset = UNSET
        if _documents is not UNSET:
            documents = []
            for documents_item_data in _documents:
                documents_item = RESTOneDriveDocument.from_dict(documents_item_data)

                documents.append(documents_item)

        rest_start_save_one_drive_documents_options = cls(
            object_storage=object_storage,
            documents=documents,
        )

        rest_start_save_one_drive_documents_options.additional_properties = d
        return rest_start_save_one_drive_documents_options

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
