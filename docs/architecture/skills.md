# Skills

A **Skill** is a reusable bundle of system prompt, tools, schema, and defaults
that can be applied to a request without changing the client. Skills compose
into both `TaskPacket`s (authoring side) and gateway requests (runtime side).

## Skill bundle structure

A skill lives under a directory (default: `examples/skills/<name>/`):

```
examples/skills/code-review/
├── skill.yaml          # name, description, tags, defaults
├── system.md           # system prompt
├── tools.json          # optional tool registry snippet
└── response_schema.json  # optional structured-output schema
```

The loader is in `packetforge.skills.registry.SkillRegistry`.

## How a skill applies to a gateway request

```mermaid
sequenceDiagram
    participant C as Client
    participant GW as Gateway
    participant SR as SkillRegistry
    participant T as Translation

    C->>GW: POST /v1/chat/completions {"skill": "code-review", ...}
    GW->>SR: resolve(header_value, body)
    SR-->>GW: BoundSkill(skill, source)
    GW->>GW: apply_skill(body, skill)
    Note over GW: prepends system prompt,<br/>fills temperature/response_format<br/>only if not set in body
    GW->>T: openai_to_internal(body)
```

Two ways to bind:

1. **Header** — `x-packetforge-skill: code-review` (highest precedence).
2. **Body** — `{"skill": "code-review", ...}`.

If both are present the header wins.

## Precedence rules

When a skill is bound, its values are applied with this precedence
(highest first):

1. Explicit values already in the request body (caller wins).
2. Header-bound skill defaults.
3. Body-bound skill defaults.
4. Gateway defaults (model alias, etc.).

Concretely, for the system prompt:

- Chat Completions: the skill prompt is **prepended** to any existing system
  message (or inserted as a new system block at index 0).
- Responses: the skill prompt is **prepended** to `instructions`.

For `temperature` and `response_format`: applied only if absent from the body.

## How a skill applies to a TaskPacket

A `TaskPacket` may declare `skill: code-review` in its YAML. At packet-execute
time the same `apply_skill` helper merges the skill defaults into the prompt
the execution core builds. This means a skill is portable across:

- direct adapter calls (no gateway),
- gateway calls from OpenCode / `openai-py`,
- the `/v1/responses` surface,

without diverging behaviour.

See [ADR-0014](../adrs/0014-dual-endpoints-skills.md) for the rationale.
