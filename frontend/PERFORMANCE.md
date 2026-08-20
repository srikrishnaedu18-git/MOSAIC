# Frontend Performance Record

Measured on Linux x86_64, Node 20.19.4, production build, 20 August 2026.

| Check | Result |
| --- | --- |
| Production transform | 1,607 modules in 9.29 seconds |
| Production output | HTML 0.46 kB; CSS 81.30 kB; JS 1,243.34 kB (343.23 kB gzip) |
| Local Vite HTML response | HTTP 200; 0.768 s first-byte/total; 607 bytes |
| Contract/state tests | 11 tests passed in 1.76 seconds; deterministic and network-free |
| Map update behavior | Existing GeoJSON source receives `setData`; map/style are not recreated per mobility update |
| WebSocket rendering | Latest objects replace matching stable IDs; reconnect retains state |

MapLibre accounts for most of the JavaScript payload. The single-screen control room does
not animate vehicles, recreate map sources, or accumulate duplicate simulation IDs. A
long-duration browser memory profile is still required on the final presentation laptop;
the in-app browser was unavailable during this pass, so no invented memory number is
reported.
