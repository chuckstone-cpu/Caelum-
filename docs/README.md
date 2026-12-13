# VayuGraph: project documentation

**Title:** A Graph-Based Framework for Imputing, Forecasting and Validating PM2.5 Readings from Indian Air Quality Monitoring Stations

**Short name:** VayuGraph ("vayu" means air)

**Course:** 22MAT230 Mathematics for Computing 4 (MFC-4), B.Tech CSE-AI, Semester 4, Amrita Vishwa Vidyapeetham

**Team:** 4 students, one full semester

**Status (December 2026):** idea locked, zeroth review done. No code written, no data downloaded, no results yet.

## The project in three sentences

India's government air-quality stations often go silent or report wrong numbers, and they sit far apart. VayuGraph links nearby stations into a network and uses it to fill the missing readings, forecast PM2.5 (fine lung-damaging dust) for the next 24 hours, and flag readings that look wrong. Everything appears on a live city map, and the core math is written by hand from the course syllabus.

## What to read, in order

| File | What it covers | Read it when |
|---|---|---|
| [01-overview.md](01-overview.md) | The full idea: problem, objectives, novelty, abstract, existing works | You want to understand what the project is and why it matters |
| [02-syllabus-and-constraints.md](02-syllabus-and-constraints.md) | The full 22MAT230 syllabus, how each topic is used, and the rules every change must follow | Before adding or changing anything |
| [03-workflow.md](03-workflow.md) | The complete pipeline, stage by stage, with options | When building or explaining how it works |
| [04-plan.md](04-plan.md) | Team roles, semester timeline, milestones, risks | When planning work or checking progress |
| [05-concepts-explained.md](05-concepts-explained.md) | Every concept with an everyday picture, ready-made explanations of different lengths, likely review questions | When explaining the project to anyone, including in a viva |
| [06-research-context.md](06-research-context.md) | How the idea was chosen, everything the research found, data sources, what is verified and what is not | When you need facts, sources or the reasoning behind a decision |

## Quick facts

| Item | Value |
|---|---|
| Pollutant | PM2.5 (other pollutants are optional extensions) |
| First city | Delhi (39 continuous stations in the 2023 compilation, the most of any city) |
| Main data | CPCB continuous monitoring data, via the Kaggle "Air Quality Data in India (2015-2020)" dataset |
| Live data (optional) | OpenAQ v3 API (free key, attribution required) |
| Hand-written math (NumPy) | Station graph, Laplacian, gap filling by matrix completion with ADMM, spectral clustering, K-means, statistical tests |
| AI model | Graph neural network (GCN) + recurrent unit (GRU), trained in PyTorch |
| Hardware | RTX 3050 laptop GPU + free Colab/Kaggle |
| Deployment | Streamlit Community Cloud (free), static landing page, recorded demo video |
| LLM APIs | Allowed only as helpers (for example, plain-language health notes), never for the core |

## Decisions so far

| Date | Decision | Why |
|---|---|---|
| 2026-11-27 | Researched about 40 AI project ideas mapped to the syllabus; ranked a top 10 | Teacher set no restrictions except AI must be central |
| 2026-11-27 | Shortlisted VayuGraph and MuleNet (payment-fraud graphs) | Best mix of syllabus coverage, real data and appeal |
| Early Dec 2026 | Locked VayuGraph | Real Indian data with real gaps, covers all three units, clear map demo |
| Early Dec 2026 | Chose the formal title above | Names all three tasks: imputing, forecasting, validating |
| Early Dec 2026 | Delhi first, PM2.5 first | Most stations, so the network has the most neighbours to learn from |
| 2026 research | Streamlit Community Cloud for hosting | Free Hugging Face accounts can no longer create Gradio/Docker apps |

Update this table whenever a decision changes.
