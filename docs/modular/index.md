# Modular documentation

This site contains a Red Hat-style **Modular Documentation** corpus that runs
side-by-side with the existing markdown content.

- **Modules** are small, self-contained units: concept, procedure, or reference.
- **Assemblies** group modules around a single user story (Plan, Install,
  Configure, Develop, Manage, Monitor, Upgrade, Troubleshoot).
- **Snippets** are reusable text fragments — never modules themselves.

See [Modular doc authoring](../guides/modular-docs-authoring.md) for the full
workflow and [`packetforge docs`](../guides/modular-docs-authoring.md#linter)
for the linter (`MOD001`–`MOD020`).

## Assemblies

| User story | Assembly |
|------------|----------|
| Get started | `assemblies/assembly-getting-started.adoc` |
| Configure authentication | `assemblies/assembly-configuring-authentication.adoc` |
| Use the gateway | `assemblies/assembly-using-the-gateway.adoc` |
| Author task packets | `assemblies/assembly-authoring-task-packets.adoc` |
| Run tests | `assemblies/assembly-running-tests.adoc` |
| Deploy and publish | `assemblies/assembly-deploying-and-publishing.adoc` |
| Author modular docs | `assemblies/assembly-modular-doc-authoring.adoc` |
| Use packetforge with OpenCode | `assemblies/assembly-using-packetforge-with-opencode.adoc` |
| Tune and observe OpenCode agents | `assemblies/assembly-tuning-and-observing-opencode-agents.adoc` |

The full source tree is in [`docs/modular/`](https://github.com/crishernando/packetforge/tree/main/docs/modular).
