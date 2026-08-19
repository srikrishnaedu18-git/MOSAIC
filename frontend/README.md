# Frontend Module Handoff

Person 4 should build against:

```text
contracts/types.ts
contracts/examples/*.json
```

The examples provide coherent railway-scenario mocks for all six shared objects. Use the
TypeScript types directly. Later replace fixture loading with backend HTTP/WebSocket data
without changing UI domain types. Do not independently edit the mirror; coordinate any
contract change through the integration lead.
