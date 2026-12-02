# axis3hub STAC extension

**axis3hub v0.2.0** formalizes the Hub's mandatory asset metadata in JSON
Schema. Missing or empty required asset fields fail validation. It supplements
core STAC and other extensions, retaining the existing `hub:*` field names.

- [Schema](json-schema/schema.json) — JSON Schema Draft 7
- [Changelog](CHANGELOG.md)
- [Tests and fixture provenance](tests/README.md)

## Required and optional fields

| Field | Location | Requirement in v0.2.0 |
| --- | --- | --- |
| `hub:processId` | Item `properties` | Optional string; UUID and non-UUID identifiers are supported. |
| `hub:engineId` | Item `properties` | Optional string. |
| `hub:thematicService` | Item `properties` | Optional string. |
| `hub:license` | Item `properties` | Optional legacy string; distinct from standard `license`. |
| `hub:relativePath` | Each Item asset | Required nonempty string. |
| `hub:checksum` | Each Item asset | Required nonempty string. |
| `hub:workspaceName` | Each supported vector Item asset | Required nonempty string. |
| `hub:layerName` | Each supported vector Item asset | Required nonempty string. |

All four asset-level fields must be nonempty strings when present. Raster,
thumbnail, and lineage assets do not need workspace/layer metadata.

### Which assets are covered?

Every entry directly under an Item's `assets` is treated as a physical asset,
including data files, thumbnails, and lineage files. Asset fields go directly
in that asset object, not inside a nested `properties` object.

An asset is treated as a vector when either:

- Its media `type` is `application/geo+json`, `application/x-geoparquet`,
  `application/x-parquet`, or `application/vnd.apache.parquet`.
- Its `hub:relativePath` ends in `.geojson` or `.parquet` (case-sensitive).

Media type is optional: the path also identifies vectors when `type` is absent
or generic. These rules cover the supported publication formats, not every
possible vector format.

| Scope | Behavior |
| --- | --- |
| Direct Item assets | Required fields apply to each entry. |
| Tile/query templates nested inside an asset | No physical-asset fields required on the template. |
| Standalone templates directly in `Item.assets` | Same required fields as other direct assets. |
| Collection `assets` and `item_assets` | Hub fields remain optional strings. |

An Item must contain an `assets` object. The schema allows `{}` because it
constrains asset metadata rather than asset count; the Hub's input validators
separately reject empty assets. Unrelated properties remain allowed.
`hub:legend` and `hub:legends` are not defined by this extension.

## Validate an Item locally

Use an **enriched Item**, such as output saved after Stageout processing or an
indexed catalogue Item. The original processor output normally lacks the
required asset fields and is not expected to pass v0.2.0.

1. From this repository, install the locked dependencies:

   ```bash
   uv sync --locked
   ```

2. Save this as `validate_item.py`:

   ```python
   import json
   import sys
   from pathlib import Path

   import pystac
   from pystac.validation import JsonSchemaSTACValidator

   schema = json.loads(Path("json-schema/schema.json").read_text(encoding="utf-8"))
   document = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
   item = pystac.Item.from_dict(document)
   validator = JsonSchemaSTACValidator()
   validator.schema_cache[schema["$id"]] = schema
   validator.validate_extension(
       item.to_dict(transform_hrefs=False),
       pystac.STACObjectType.ITEM,
       document["stac_version"],
       schema["$id"],
   )
   print(f"PASS: {item.id} complies with axis3hub v0.2.0")
   ```

3. Replace the path and run:

   ```bash
   uv run --locked python validate_item.py /absolute/path/to/enriched-item.json
   ```

A missing required field, empty asset Hub value, or invalid field type raises
`pystac.STACValidationError`. The script uses the actual local schema through
PySTAC's cache, so the new release URL need not be published yet. It does not
modify the Item or resolve catalogue root links. The explicit extension check
also works before the Item declares v0.2.0; it does not verify its declaration.

This validates **axis3hub only**. For core STAC and all declared extensions, use
`pystac.validation.validate_dict(document, validator=validator)`; other schemas
may require network access. Schema validation does not verify asset access,
checksum format or contents, GeoServer access, or execution-ID correctness.
Stageout currently generates SHA-256 checksums, but this schema only requires
a nonempty string.

## Declaration and Stageout integration

v0.2.0 enforces storage metadata on Item assets and publication metadata on
supported vector assets. Item-level Hub properties and Collection asset
definitions retain the scope described above.

The schema URL is:

```text
https://raw.githubusercontent.com/HellenicSpaceCenter/axis3-stac-extensions/axis3hub-v0.2.0/json-schema/schema.json
```

After publication, declare it once in the enriched Item's top-level
`stac_extensions`, preserving unrelated extension declarations. Do not deploy
this URL until it resolves to the reviewed schema.

Stageout generates these fields after validating processor output. Runtime
enforcement therefore requires Stageout to declare v0.2.0 and validate the
**enriched Item before catalogue registration**. Publishing this schema alone
does not add that check or deploy changes to Stageout or the processor.

## Test and publish

```bash
uv run --locked pytest -q
```

Tests cover required and empty fields, vector detection, Collection and
template scopes, and native PySTAC validation. They use local schemas and
require no catalogue, GeoServer, or published v0.2.0 URL.

To publish after review:

1. Merge the schema, tests, lockfile, and documentation into the approved release
   branch and finalize the changelog release entry.
2. Create and push `axis3hub-v0.2.0` on that approved, tested commit in TFS.
3. Confirm the mirror pipeline copies the tag to GitHub.
4. Download the raw schema URL above and compare it with
   `json-schema/schema.json` at the tag before adopting it in consumers.

A separate GitHub Release entry is optional. Dependencies are managed through
`pyproject.toml` and `uv.lock`; this repository does not publish a Python package.
