# Trades index

Every fork in the road, with the option we picked and why. Each page follows
the same six-section layout: **Context**, **Options**, **Criteria**,
**Scoring**, **Decision**, **Consequences**.

| Trade                                                                                          | Decision                                                       |
|-----------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| [packet-vs-autonomous](packet-vs-autonomous.md)                                                | Deterministic packets                                          |
| [pydanticai-vs-raw](pydanticai-vs-raw.md)                                                      | PydanticAI optional, raw default                               |
| [litellm-vs-direct](litellm-vs-direct.md)                                                      | Direct httpx default, LiteLLM extra                            |
| [langgraph-vs-custom](langgraph-vs-custom.md)                                                  | LangGraph optional for refinement                              |
| [gateway-shim-vs-full-provider](gateway-shim-vs-full-provider.md)                              | OpenAI-compatible shim                                         |
| [retrieval-pluggable](retrieval-pluggable.md)                                                  | Pluggable, no default                                          |
| [mkdocs-vs-sphinx-vs-docusaurus](mkdocs-vs-sphinx-vs-docusaurus.md)                            | MkDocs Material                                                |
| [sse-vs-websocket-vs-chunked](sse-vs-websocket-vs-chunked.md)                                  | SSE                                                            |
| [fastapi-vs-litestar](fastapi-vs-litestar.md)                                                  | FastAPI                                                        |
| [openapi-vs-jsonschema-vs-grpc](openapi-vs-jsonschema-vs-grpc.md)                              | OpenAPI 3.1 + JSON Schema                                      |
| [cicd-platform](cicd-platform.md)                                                              | GitLab CI canonical, GitHub mirror                             |
| [auth-strategy](auth-strategy.md)                                                              | Composite (Bearer + OIDC + mTLS)                               |
| [chat-vs-responses](chat-vs-responses.md)                                                      | Both                                                           |
| [observability-depth](observability-depth.md)                                                  | OTEL hooks, no-op default                                      |
| [contract-testing](contract-testing.md)                                                        | In-house contract harness                                      |
