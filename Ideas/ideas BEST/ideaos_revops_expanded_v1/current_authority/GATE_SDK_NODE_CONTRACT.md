# Gate SDK Contract for `l9-revops`

`l9-revops` must be born as a canonical Constellation orchestrator node using `constellation-node-sdk`.

## Required properties

- inbound `/v1/execute` provided by the SDK runtime
- `/v1/health` provided by the SDK runtime
- handlers registered through the SDK
- outbound calls only through Gate
- no peer node URL configuration
- no local `TransportPacket` model
- semantic child work derived through SDK/Gate semantics
- workflow idempotency key distinct from transport idempotency, both preserved in decision trace

## Canonical conceptual handler

```python
@register_handler("run_play")
async def run_play(tenant: str, payload: dict, packet):
    # RevOps selects the domain workflow.
    # EIE/CEG steps are delegated through Gate.
    # Side effects occur only after local suppression/autonomy/approval policy.
    ...
```

## Explicitly superseded donor assumptions

- custom A2A bus for internal node coordination
- peer HTTP calls between EIE/CEG/RevOps
- handwritten PacketEnvelope transport
- RevOps-owned GraphQL/Neo4j bridge
- generic LangGraph supervisor as Constellation routing authority
