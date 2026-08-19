<div align="center">

# 🌍 eo-synth
### Autonomous GeoAI Research Agent for Earth Observation

*Translating natural language queries into scientifically rigorous, hallucination-free remote sensing methodologies.*

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Next.js-15+-000000?logo=next.js&logoColor=white)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-1C3C3C)](https://www.langchain.com/langgraph)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)](LICENSE)

[Features](#-key-features) • [Architecture](#%EF%B8%8F-architecture) • [Quick Start](#-quick-start) • [Example Queries](#-example-queries-to-try) • [Tech Stack](#%EF%B8%8F-tech-stack)

</div>

---

## Overview

**eo-synth** is an autonomous Earth Observation (EO) research engine that turns a plain-language query — *"Analyze the UHI of Kathmandu in 2025"* — into a publication-grade scoping dossier. Under the hood, a multi-agent **LangGraph** pipeline dynamically queries STAC (SpatioTemporal Asset Catalog) APIs, cross-references peer-reviewed literature, and validates satellite telemetry before ever letting the model write a word of methodology.

The result is a fully-cited, physically-grounded research brief — complete with an executable **Google Earth Engine** script — wrapped in a modern, glassmorphic **Next.js** interface.

---

## ✨ Key Features

| | |
|---|---|
| 🤖 **Multi-Agent Orchestration** | A sequential LangGraph pipeline with dedicated agents for Planning, Literature retrieval, Optical/Thermal STAC verification, Evidence Validation, and Synthesis. |
| 🛰️ **Dynamic STAC Discovery** | Real-time satellite metadata verification via **Microsoft Planetary Computer** (Landsat 8/9 L2) and **Element84** (Sentinel-2 L2A). |
| 🛡️ **Scientific Guardrails** | A strict validation layer that prevents LLM hallucinations — explicitly blocking synthetic temperature regressions when physical thermal-infrared data is unavailable. |
| 📚 **Verified Literature** | Integrates the **OpenAlex API** to ground every methodology in real, geographically relevant, peer-reviewed citations. |
| 💻 **Executable GEE Scripts** | Automatically generates ready-to-run Google Earth Engine JavaScript, tailored to the exact spatial and temporal bounds of the query. |
| 🎨 **Command-Center UI** | A responsive Next.js frontend with pure-CSS keyframe animations, interactive Leaflet footprint telemetry, and Markdown dossier rendering. |

---

## 🏗️ Architecture

eo-synth's core is a **LangGraph** state machine — each node inspects, verifies, or enriches the research state before passing it forward. Nothing reaches the final dossier without clearing the Evidence Validator.

```mermaid
flowchart LR
    A[🧭 Planner Node] --> B[📚 Literature Node]
    B --> C[🛰️ STAC Nodes]
    C --> D[🛡️ Evidence Validator]
    D --> E[📝 Synthesizer]

    A -.->|geocode + domain detection| A1[Optical vs Thermal]
    C -.->|Planetary Computer / Element84| C1[Cloud cover + availability]
    D -.->|blocks hallucinated physics| D1[e.g. NDVI ≠ LST]
```

1. **Planner Node** — Parses intent, extracts spatial bounds via geocoding, and identifies the required observational domain (optical vs. thermal).
2. **Literature Node** — Fetches foundational, region-relevant papers via the OpenAlex API.
3. **STAC Nodes** — Queries external SpatioTemporal Asset Catalogs to verify data availability and cloud-cover statistics before proceeding.
4. **Evidence Validator** — Enforces physical remote-sensing laws (e.g., ensuring optical indices are never used as direct temperature proxies).
5. **Synthesizer** — Compiles verified telemetry, literature, and STAC metadata into a publication-style Markdown dossier.

---

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Next.js 15+, React, Tailwind CSS v4, React-Leaflet, React-Markdown |
| **Backend** | Python 3.12, FastAPI, Uvicorn |
| **AI & Orchestration** | LangGraph, LangChain, Groq API (GPT-OSS-120B) |
| **Geospatial / APIs** | PySTAC Client, Nominatim (GeoPy), OpenAlex |
| **Infrastructure** | Docker & Docker Compose |

---

## 🚀 Quick Start

### 1. Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- A free API key from [Groq](https://console.groq.com/)

### 2. Clone the repository

```bash
git clone https://github.com/Jamessshhh/eo-synth.git
cd eo-synth
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_actual_api_key_here
```

### 4. Launch the stack

```bash
docker compose up --build
```

### 5. Open the console

Navigate to **[http://localhost:3000](http://localhost:3000)**.

---

## 🧪 Example Queries to Try

eo-synth adapts its methodology to the remote sensing domain implied by the query:

| Query | Behavior |
|---|---|
| `"Analyze the UHI of Kathmandu in 2025"` | 🌡️ **Thermal / LST focus** — routes to Landsat STAC and applies physical thermal scaling |
| `"NDVI and vegetation dynamics of Pokhara in 2024"` | 🌿 **Optical / Vegetation focus** — routes to Sentinel-2 STAC, avoids synthetic temperature logic |
| `"UHI of Chennai in 2026"` | 📅 **Temporal capping** — recognizes future dates and automatically caps the observational scope to Year-to-Date |

---

## 🗺️ Roadmap

- [ ] Expand sensor coverage beyond Landsat 8/9 and Sentinel-2
- [ ] Add support for additional literature sources alongside OpenAlex
- [ ] Persist dossier history and enable comparison across queries
- [ ] CI pipeline for automated testing of agent nodes

*(Adjust this section to reflect your actual plans — remove if not applicable.)*

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome. Feel free to check the [issues page](https://github.com/Jamessshhh/eo-synth/issues) or open a pull request.

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details. *(Add a `LICENSE` file to the repo if one doesn't exist yet.)*

---

<div align="center">

## 👨‍💻 Author

**Built by [Ritesh Mahara](https://riteshmahara.com.np)**

[![GitHub](https://img.shields.io/badge/GitHub-Jamessshhh-181717?logo=github&logoColor=white)](https://github.com/Jamessshhh)

</div>
