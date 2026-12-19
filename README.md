# Geo-Digital Twin

[![Python checks](https://github.com/sadeghnejad1/Geo-Digital-Twin/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/sadeghnejad1/Geo-Digital-Twin/actions/workflows/ci.yml) [![Releases](https://img.shields.io/github/v/release/sadeghnejad1/Geo-Digital-Twin)](https://github.com/sadeghnejad1/Geo-Digital-Twin/releases)

A minimal local sensor playback API and interactive vegetation-scenario dashboard. All data is synthetic.

## Example output

![Actual demonstration output from the bundled synthetic sample](docs/demo.svg)


## Start the dashboard

Run `python -m src.demo --serve` and visit http://127.0.0.1:8000 in your browser. Use the NDVI slider to explore the illustrative index. Stop the server with Ctrl+C. The default command without --serve prints base and scenario outputs and exits.

| Endpoint | Purpose |
|---|---|
| `GET /` | Responsive local dashboard |
| `GET /api/readings` | Synthetic hourly observations |
| `GET /api/scenario?ndvi_delta=-0.1` | Compare an absolute NDVI change |

The CSV includes UTC timestamps, rain in millimeters, soil moisture fraction (0–1) and NDVI (-1–1). The index combines bounded normalized rain (40%), moisture (40%) and vegetation (20%). The illustrative weights are not calibrated. Only GET routes are supported; the local server binds loopback and uses no authentication or external service. Do not expose it to the internet as-is. A production service would need TLS, authentication, monitoring and independently validated models. HTTP access logging comes from the standard library server.

## Quick start

Python 3.12 is the tested runtime. From this repository directory:

```bash
python -m venv .venv
```

Activate with `.venv\Scripts\activate` (Windows CMD) or `source .venv/bin/activate` (macOS/Linux), then:

```bash
python -m pip install -r requirements.txt
python -m src.demo
python -m unittest discover -s tests -v
```

The demonstration works without accounts, credentials or external data services. The workflow under `.github/workflows/ci.yml` repeats the compile, unit-test and CLI checks on GitHub.

## Data and responsible use

See [DATA.md](DATA.md). Bundled data is synthetic and generated for illustration, not field measurements, and contains no private research files. Do not commit credentials or restricted data. There is no claim of operational hazard prediction, validated scientific performance, or reproduction of the author's published findings.

## About

Mostafa Sadeghnejad, Ph.D. | GeoAI and geospatial data science

[MikeGeoAI](https://mikegeoai.com/) · [Research Lab](https://mikegeoai.com/lab.html) · [GitHub profile](https://github.com/sadeghnejad1)
