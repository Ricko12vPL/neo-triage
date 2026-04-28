"""Data ingestion connectors for external sources.

Connectors are organized by source organization:
    - mpc: Minor Planet Center (MPCORB, NEOCP history, observations, pointings)
    - jpl: NASA JPL (SBDB, CAD, Scout, Fireball)
    - neowise: NEOWISE PDS archive (IR diameters)
    - nasa: NASA DONKI (space weather events)
    - noaa: NOAA SWPC (solar indices)

Each connector subclasses neo_triage.ingestion.base.Connector.
"""
