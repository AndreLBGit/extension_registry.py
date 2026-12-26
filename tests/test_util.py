from zipfile import ZipFile

import pytest

from ocdsextensionregistry import ExtensionVersion
from ocdsextensionregistry.exceptions import UnknownLatestVersion
from ocdsextensionregistry.util import _resolve, _resolve_zip, get_latest_version


def test_resolve_file_uri(tmp_path):
    path = tmp_path / "extension versions #1.csv"
    path.write_text("Id,Version", encoding="utf-8")

    assert _resolve(path.as_uri()) == "Id,Version"


@pytest.mark.parametrize("archive", [False, True])
def test_resolve_zip_file_uri(tmp_path, archive):
    path = tmp_path / "my extension"
    if archive:
        path = path.with_suffix(".zip")
        with ZipFile(path, "w") as z:
            z.writestr("zip/extension.json", "{}")
    else:
        path.mkdir()
        (path / "extension.json").write_text("{}", encoding="utf-8")

    with _resolve_zip(path.as_uri()) as z:
        assert z.read("zip/extension.json") == b"{}"


def test_get_latest_version_one():
    versions = [
        ExtensionVersion(arguments(Version="1")),
    ]

    assert get_latest_version(versions).version == "1"


def test_get_latest_version_master():
    versions = [
        ExtensionVersion(arguments(Version="1")),
        ExtensionVersion(arguments(Date=None)),
        ExtensionVersion(arguments(Date="1000-01-01", Version="master")),
    ]

    assert get_latest_version(versions).version == "master"


def test_get_latest_version_default():
    versions = [
        ExtensionVersion(arguments(Version="1")),
        ExtensionVersion(arguments(Date=None)),
        ExtensionVersion(arguments(Date="1000-01-01", Version="1.1")),
    ]

    assert get_latest_version(versions).version == "1.1"


def test_get_latest_version_dated():
    versions = [
        ExtensionVersion(arguments(Version="1")),
        ExtensionVersion(arguments(Date=None)),
        ExtensionVersion(arguments(Date="1000-01-01")),
    ]

    assert get_latest_version(versions).version == "1"


def test_get_latest_version_dateless():
    versions = [
        ExtensionVersion(arguments(Date=None)),
        ExtensionVersion(arguments(Date=None, Version="1")),
    ]

    with pytest.raises(UnknownLatestVersion) as excinfo:
        get_latest_version(versions)

    assert str(excinfo.value) == ""


def arguments(**kwargs):
    data = {
        "Id": "location",
        "Date": "2019-02-25",
        "Version": "v1.1.4",
        "Base URL": "https://raw.githubusercontent.com/open-contracting-extensions/ocds_location_extension/v1.1.4/",
        "Download URL": "https://api.github.com/repos/open-contracting-extensions/ocds_location_extension/zipball/v1.1.4",
    }

    data.update(kwargs)
    return data
