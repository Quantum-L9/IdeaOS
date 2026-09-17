# When to use which Quantum-L9 template

Three templates live **side by side**. Pick by product role:

| Need | Template |
|------|----------|
| Constellation **node** (Gate-routed worker, handlers, transport) | [L9-Node-Template](https://github.com/Quantum-L9/L9-Node-Template) |
| `constellation_*` **dependency package** birth | [Constellation.PackageTemplate](https://github.com/Quantum-L9/Constellation.PackageTemplate) |
| Quantum-L9 Python **outside** Constellation (runtimes, side projects, experiments, misc services) | **This template** (`l9-repo-template`) |

## Use this museum when

- You want org CI sync, Core Make facade, hygiene, and a thin Python (+ optional FastAPI) start
- The repo is **not** a Constellation node and **not** a `constellation_*` birth dep
- You may still pin `constellation-node-sdk` **once**, exactly, as
  `usage: outbound-client-only` (Gate_SDK client). That is not node birth.

## Do not use this museum when

- You need `create_node_app`, Gate handlers, or TransportPacket product law → Node-Template
- You are minting a `constellation_*` library via plays → PackageTemplate
- You need a Gate worker ingress or handler registration — outbound-client
  consumption is the only admitted SDK exception here
