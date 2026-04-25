# Packet lifecycle

A `TaskPacket` flows through seven stages, with the bounded refinement loop
the only optional one.

```mermaid
sequenceDiagram
    participant U as User / CLI
    participant C as compiler
    participant E as Execution core
    participant A as ExecutionAdapter
    participant V as Validators / Evaluators
    participant R as Refinement loop
    participant P as Publisher

    U->>C: outline / spec input
    C->>C: parse + decompose
    C->>E: materialised TaskPacket(s)
    E->>A: PromptV3 (system + user blocks, tools, response_format)
    A-->>E: completion + finish_reason + usage
    E->>V: validate output against output_contract
    alt output passes acceptance_criteria
        V-->>E: ok
    else needs refinement
        V-->>R: failure report
        R->>A: retry with critique block (bounded N)
        A-->>R: revised completion
        R-->>V: re-validate
    end
    V->>P: accepted output
    P-->>U: published artefact (mkdocs page, file, etc.)
```

## Stage notes

1. **Parse** — the input may be a YAML packet, a Markdown outline, or a JSON
   blob. Anything that is not already a `TaskPacket` goes through the compiler.
2. **Decompose** — the compiler splits an outline into one packet per
   `decomposition_unit` (typically one section of a document).
3. **Materialise packet** — every packet has a stable `id`, a `purpose`, an
   `evidence_scope`, `constraints`, an `output_contract` (JSON Schema), and
   `acceptance_criteria`.
4. **Execute** — the execution core invokes the chosen `ExecutionAdapter`. The
   adapter is the **only** piece that knows whether the call is local
   (`MockAdapter`), a direct OpenAI-compatible HTTP client (`OpenAICompatAdapter`),
   or LiteLLM-routed (`LiteLLMAdapter`).
5. **Validate** — the validators check the response against the output
   contract; the evaluators score it against acceptance criteria.
6. **Refine** *(optional)* — if validation fails and refinement is enabled,
   the loop sends a critique block to the adapter, bounded by a max-iterations
   knob. See [ADR-0004](../adrs/0004-langgraph-optional-refinement.md).
7. **Publish** — accepted output is handed to a publisher
   (`packetforge.publishing.mkdocs_writer` ships by default).

The lifecycle is deterministic on a fixed seed and a deterministic adapter,
which is what makes the regression corpus reliable.
