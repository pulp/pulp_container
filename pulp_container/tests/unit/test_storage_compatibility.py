from types import SimpleNamespace

import pytest

from pulp_container.app.redirects import (
    AzureStorageRedirects,
    FileStorageRedirects,
    S3StorageRedirects,
)
from pulp_container.app.registry_api import Blobs, Manifests


@pytest.mark.parametrize("view", [Blobs, Manifests])
@pytest.mark.parametrize(
    "storage_class, backend, redirects_class",
    [
        ("pulpcore.vendor.storages.backends.s3.S3Storage", "s3", S3StorageRedirects),
        (
            "pulpcore.vendor.storages.backends.azure_storage.AzureStorage",
            "azure",
            AzureStorageRedirects,
        ),
        ("storages.backends.s3boto3.S3Boto3Storage", None, S3StorageRedirects),
        ("storages.backends.s3.S3Storage", None, S3StorageRedirects),
        ("storages.backends.azure_storage.AzureStorage", None, AzureStorageRedirects),
        ("pulpcore.app.models.storage.FileSystem", None, FileStorageRedirects),
    ],
)
def test_redirect_selection_supports_new_and_legacy_backends(
    monkeypatch, view, storage_class, backend, redirects_class
):
    """Select the same redirect strategy across supported pulpcore releases."""
    domain = SimpleNamespace(storage_class=storage_class, redirect_to_object_storage=True)
    if backend is not None:
        domain.storage_backend = backend
    monkeypatch.setattr("pulp_container.app.registry_api.get_domain", lambda: domain)
    assert view().redirects_class is redirects_class


def test_redirect_selection_respects_domain_setting(monkeypatch):
    """Use Pulp when the Domain disables object-storage redirects."""
    domain = SimpleNamespace(storage_class="unrecognized", redirect_to_object_storage=False)
    monkeypatch.setattr("pulp_container.app.registry_api.get_domain", lambda: domain)
    assert Blobs().redirects_class is FileStorageRedirects


def test_redirect_selection_rejects_unknown_backend(monkeypatch):
    """Unknown storage services do not receive provider-specific redirects."""
    domain = SimpleNamespace(storage_class="unrecognized", redirect_to_object_storage=True)
    monkeypatch.setattr("pulp_container.app.registry_api.get_domain", lambda: domain)
    with pytest.raises(NotImplementedError):
        Blobs()
