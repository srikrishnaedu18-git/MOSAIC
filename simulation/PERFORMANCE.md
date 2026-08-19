# Measured Performance

Windows, Python 3.10, SUMO/TraCI 1.27.1, seed 42:

- Railway EXPECTED: approximately 28 seconds.
- Accident EXPECTED: 27.58 seconds.
- Three finalists × three futures: 224.93 seconds.
- One-plan × three-future benchmark: 34.366 seconds and 2.578 MB process RSS growth.
- Expanded 35-test suite: 39.77 seconds before the final accident/transit regressions.
- Final 38-test P0 suite with real compliance and batch-isolation runs: 164.23 seconds.

The nine-run sequential benchmark returned nine canonical results without state leakage.
