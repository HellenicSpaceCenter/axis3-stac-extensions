## [v0.2.1] - 2026-12-02

### Feature

- Added the unit tests stage in all the pipleines (#added-unit_tests)
- Added the pipleines SDLC feature (#pipleines-sdlc)

### Misc

- Add fragment in order to check that the pr_check pipeline is working as expected. 
  Keep the locked development dependencies synchronized so Azure schema tests can install and run successfully. (#fragment-check)


# Changelog

Changes to the axis3hub STAC extension are recorded here. Extension versions
are independent of the reference implementation document version.

## [0.2.0]

### Changed

- Require nonempty relative paths and checksums on STAC item's assets, plus workspace
  and layer names on supported vector assets.
- Keep nested templates outside physical-asset requirements and Collection
  asset definitions optional. STAC Item property requirements remain unchanged.
- Add JSON Schema and native PySTAC rejection tests and document migration
  and Stageout validation after enrichment.
- Use the new axis3hub-v0.2.0 schema identifier; v0.1.0 remains immutable.

## [0.1.0]

### Added

- Define the initial `axis3hub` extension with a JSON Schema Draft 7 schema.
- Document and validate the eight existing `hub:*` fields: `hub:processId`,
  `hub:engineId`, `hub:thematicService`, `hub:license`,
  `hub:relativePath`, `hub:checksum`, `hub:workspaceName`, and `hub:layerName`.
- Support Item properties, Item and Collection assets, and Collection Item
  Asset Definitions in their existing metadata locations.
- Use processor commit `8d0bff0` (7 September 2026) as the compatibility cutoff;
  exclude the inline legend metadata introduced afterward.
- Document the intended `0.1.0` schema identifier and extension declaration.
- Add schema tests and a GitHub Actions validation workflow.
- Add the complete catalogue Item `SS-FR-FD-B_20261001T080122d985Z` as a fixture
  with consumer-style compatibility, declaration, and invalid field type tests.
- Document local validation and extension adoption using the catalogue example.
- Manage validation and test dependencies through `pyproject.toml` and `uv.lock`,
  replacing `requirements-dev.txt` and aligning local and CI test commands.
- Add PySTAC native Item and Collection validation tests covering core STAC,
  axis3hub metadata, STAC item serialization, and invalid `hub` field types. The
  tests load the axis3hub schema from the repository into PySTAC's schema cache,
  so validation runs without downloading the extension schema or requiring its
  public release URL to be available.
- Document native PySTAC validation and add its development dependency.

### Compatibility

- Preserve the existing `hub` prefix, field names, and metadata locations.
- Keep Hub fields optional so historical metadata can omit newer fields.
- Permit additional metadata alongside core STAC fields and other extensions.

v0.2.0 is prepared locally and is not yet published. On release, record its
release date and create the immutable `axis3hub-v0.2.0` tag after review.
