"""v0.2.0 Item asset requirements and v0.1.0 compatibility boundaries."""

import json
from pathlib import Path

import pytest
from jsonschema import Draft7Validator, ValidationError

from test_catalogue_item import ASSET_KEYS, VECTOR_KEY


@pytest.mark.parametrize('field', ['hub:relativePath', 'hub:checksum'])
@pytest.mark.parametrize('asset_key', ASSET_KEYS)
def test_each_physical_asset_requires_storage_metadata(catalogue_item, extension_validator, asset_key, field):
    del catalogue_item['assets'][asset_key][field]
    with pytest.raises(ValidationError):
        extension_validator.validate(catalogue_item)


@pytest.mark.parametrize('field', ['hub:workspaceName', 'hub:layerName'])
def test_vector_requires_both_publication_fields(catalogue_item, extension_validator, field):
    del catalogue_item['assets'][VECTOR_KEY][field]
    with pytest.raises(ValidationError):
        extension_validator.validate(catalogue_item)


def test_vector_missing_both_publication_fields_is_rejected(catalogue_item, extension_validator):
    asset = catalogue_item['assets'][VECTOR_KEY]
    del asset['hub:workspaceName']
    del asset['hub:layerName']
    assert not extension_validator.is_valid(catalogue_item)


@pytest.mark.parametrize('field', ['hub:relativePath', 'hub:checksum', 'hub:workspaceName', 'hub:layerName'])
def test_empty_required_values_are_rejected(catalogue_item, extension_validator, field):
    catalogue_item['assets'][VECTOR_KEY][field] = ''
    assert not extension_validator.is_valid(catalogue_item)


@pytest.mark.parametrize('media_type,suffix', [
    ('application/geo+json', '.bin'),
    ('application/x-geoparquet', '.bin'),
    ('application/x-parquet', '.bin'),
    ('application/vnd.apache.parquet', '.bin'),
    ('application/octet-stream', '.geojson'),
    ('application/octet-stream', '.parquet'),
    (None, '.geojson'),
    (None, '.parquet'),
])
def test_vector_detection_does_not_depend_on_publication_fields(extension_validator, media_type, suffix):
    asset = {'href': 'https://example.org/data', 'hub:relativePath': 'c/i/data' + suffix,
             'hub:checksum': 'a' * 64}
    if media_type is not None:
        asset['type'] = media_type
    item = {'type': 'Feature', 'properties': {}, 'assets': {'data': asset}}
    assert not extension_validator.is_valid(item)
    asset.update({'hub:workspaceName': 'internal', 'hub:layerName': 'layer'})
    extension_validator.validate(item)


@pytest.mark.parametrize('media_type,suffix', [
    ('image/tiff; application=geotiff; profile=cloud-optimized', '.tif'),
    ('image/png', '.png'),
    ('text/plain', '.txt'),
    (None, '.txt'),
])
def test_nonvector_assets_need_no_geoserver_metadata(extension_validator, media_type, suffix):
    asset = {'href': 'https://example.org/data', 'hub:relativePath': 'c/i/file' + suffix,
             'hub:checksum': 'a' * 64}
    if media_type is not None:
        asset['type'] = media_type
    item = {'type': 'Feature', 'properties': {}, 'assets': {'data': asset}}
    extension_validator.validate(item)


def test_nested_templates_need_no_physical_metadata(catalogue_item, extension_validator):
    asset = catalogue_item['assets'][VECTOR_KEY]
    asset['tiles-template'] = {'href': 'https://example.org/{z}/{x}/{y}',
                               'type': 'image/png', 'templated': True}
    asset['query-template'] = {'href': 'https://example.org/point/{lat}/{lon}'}
    extension_validator.validate(catalogue_item)
    # An entry in Item.assets is a physical asset under this contract, not a
    # nested template: moving a template there must not bypass requirements.
    catalogue_item['assets']['standalone-template'] = asset['tiles-template']
    assert not extension_validator.is_valid(catalogue_item)


@pytest.mark.parametrize('scope', ['assets', 'item_assets'])
def test_collection_definitions_keep_hub_metadata_optional(extension_validator, scope):
    collection = {'type': 'Collection', scope: {'data': {'type': 'application/geo+json'}}}
    extension_validator.validate(collection)
    collection[scope]['data']['hub:checksum'] = 123
    assert not extension_validator.is_valid(collection)


def test_item_requires_assets_object(extension_validator):
    assert not extension_validator.is_valid({'type': 'Feature', 'properties': {}})
    assert not extension_validator.is_valid({'type': 'Feature', 'properties': {}, 'assets': []})
    # The contract constrains existing assets, not the number of assets.
    extension_validator.validate({'type': 'Feature', 'properties': {}, 'assets': {}})


def test_item_hub_properties_remain_optional(catalogue_item, extension_validator):
    catalogue_item['properties'] = {}
    extension_validator.validate(catalogue_item)


def test_legacy_asset_passes_v010_but_fails_v020(extension_validator):
    old = json.loads((Path(__file__).parent / 'fixtures/axis3hub-v0.1.0-schema.json').read_text())
    Draft7Validator.check_schema(old)
    item = {'type': 'Feature', 'properties': {}, 'assets': {'data': {'href': 'file.tif'}}}
    Draft7Validator(old).validate(item)
    assert not extension_validator.is_valid(item)


def test_release_identifier_is_v020(extension_schema):
    assert extension_schema['$id'] == (
        'https://raw.githubusercontent.com/HellenicSpaceCenter/'
        'axis3-stac-extensions/axis3hub-v0.2.0/json-schema/schema.json'
    )
