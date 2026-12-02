# Extension test design

Run `uv sync --locked`, then `uv run --locked pytest -q`. CI uses the committed
lockfile and the same tests. The suite validates the local v0.2.0 

## Contract tests

Existing eight-field type tests, Item-property compatibility tests, and
Collection scope tests. New tests cover:

- Missing paths/checksums on every physical asset in the catalogue fixture.
- Missing either or both GeoServer fields on supported vector assets.
- Empty required values and existing invalid-type cases.
- Vector identification by media type or `.geojson`/`.parquet` path suffix,
  including absent/generic media types; deleting the publication fields cannot
  bypass the rule.
- Valid raster, thumbnail, and lineage assets without GeoServer fields.
- Nested templates without paths/checksums; a standalone Item asset cannot use
  the template shape to bypass physical-asset requirements.
- Optional, typed Hub fields on Collection `assets` and `item_assets`.
- A required Item `assets` object, without a minimum asset count.
- Unchanged optional Item properties and the new canonical schema identifier.

`fixtures/axis3hub-v0.1.0-schema.json` is an unmodified test-only snapshot from
Git tag `axis3hub-v0.1.0`. A legacy asset lacking Hub metadata validates against
that released contract and fails v0.2.0

## Catalogue fixture

`fixtures/SS-FR-FD-B_20261001T080122d985Z.json` is the complete catalogue snapshot
supplied for review. It is unchanged: it includes geometry, properties, six
extension declarations, links, five physical assets, authentication metadata,
and nested tile/query templates. Its seven distinct Hub field names occur 15
times. It uses standard `license`, not `hub:license`; synthetic tests retain
coverage of that eighth legacy field.

The snapshot already has the required asset metadata and passes v0.2.0 without
renaming fields or normalizing values. Its lineage asset omits media type and
remains valid. Tests validate it as received and after adding the new declaration
to a copy, and reject numeric values at all 15 Hub field occurrences. Each test
loads fresh JSON. Passing this particular historical snapshot does not imply
that every historical Item satisfies v0.2.0.

## Native PySTAC validation

`test_pystac_validation.py` constructs real PySTAC Items, Assets, and Collections.
`Item.validate()` and `Collection.validate()` exercise core STAC and axis3hub.
Tests cover serialization, invalid core metadata, all eight invalid Hub types,
and missing/empty required asset fields. Collection tests confirm that both
asset scopes can omit generated metadata.

`JsonSchemaSTACValidator.schema_cache` maps the real candidate URL to the local
schema. Core schemas come from PySTAC's bundled cache. Validation methods/results
are not mocked. The unchanged catalogue snapshot is also loaded as a PySTAC Item
and checked with `validate_extension()` for axis3hub only, retaining its other
declarations and serializing hrefs without resolving catalogue links.

## Limits

The catalogue checks do not validate core STAC or its six unrelated extensions.
The native synthetic tests do validate core STAC. No tests retrieve imagery,
authenticate to a catalogue, inspect actual files, verify checksum integrity,
contact GeoServer, publish tags, or prove runtime Stageout enforcement. Public
schema resolution and post-enrichment enforcement must be verified separately
when releasing and adopting v0.2.0.
