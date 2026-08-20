# MOSAIC Control Room

React + TypeScript + Vite + MapLibre operator interface for `MOSAIC-CONTRACT-v1.0`.

```bash
npm install
cp .env.example .env
npm run dev
npm run doctor
```

The app defaults to transparent mock replay mode. Set `VITE_MOSAIC_MODE=live` to use Role
3 REST/WebSocket integration. Shared domain types are imported directly from
`../contracts/types.ts`; do not redefine or independently modify them.

See `ROLE4_HANDOFF.md` and `DEMO_RUNBOOK.md` for component and judge-demo details.
