# DEM element reference

The DEM is a typed YAML model. Each element kind is a Pydantic v2 class with
the **common envelope** below plus kind-specific fields.

## Common envelope

| Field | Type | Description |
| --- | --- | --- |
| `kind` | str | Discriminator — Pydantic class name. |
| `id` | str | Globally unique identifier matching `^[A-Z][A-Z0-9_\-:.]*$`. |
| `version` | str | Semver-like; defaults to `0.1.0`. |
| `description` | str | Human-readable description. |
| `source_file` | str | Source file path (auto-populated by the store). |
| `provenance` | object | `created_by`, `created_at`, `last_modified_at`, `parent_baseline`. |
| `traces_to` | list[str] | DEM IDs this element traces to. |
| `standards` | list[StandardClause] | Standard-clause references. |
| `tags` | list[str] | Free-form filters. |

## Element kinds

::: packetforge_arch.dem.models
    options:
      show_root_heading: false
      show_source: false
      members_order: source
      filters: ["!^_"]

## Enumerations

::: packetforge_arch.dem.enums
    options:
      show_root_heading: false
      show_source: false
      members_order: source
