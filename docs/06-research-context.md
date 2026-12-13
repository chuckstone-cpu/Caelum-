# 06. Research context

This is the record of how VayuGraph was chosen and what the research found. The original research notes and the top-10 report were deleted once the project was locked; this file keeps everything that still matters.

## How the idea was chosen

### The brief

- Term project for 22MAT230 Mathematics for Computing 4; the teacher set no restrictions except that **AI must be a major part** (CSE-AI programme).
- Team of 4, full semester, software only, RTX 3050 plus free Colab/Kaggle, basic ML knowledge and willing to learn deep learning.
- Core syllabus math must be hand-written; LLM APIs only as helpers.
- Must be deployable and good enough to show on LinkedIn.
- Explore beyond common ideas, keep it manageable, and make sure it teaches something.

### What was searched (November 2026)

Five parallel research tracks, each looking at GitHub, papers, Kaggle, course project lists and project sites:

1. Audio, music and signals
2. Images, vision, maps and satellites
3. Finance, social networks, text and recommenders
4. Unusual domains: power grids, wireless, air quality, traffic, genomics, seismic, cybersecurity, robotics, sports
5. Existing course projects (MIT 18.065, Stanford EE364/CS229/CS230), deployment options and ranking criteria

About 40 ideas came out of it. Key findings that shaped the choice:

- No public repo was found that combines a hand-written NumPy optimisation solver, a deep model and a web demo. That gap is the opening for a strong portfolio project.
- MIT 18.065 (Strang's course) asks students to extend one course problem with computation and algorithm comparisons. This maps well to "our code vs library" benchmarks.
- Overused student projects to avoid: plain MovieLens recommenders, MNIST/CIFAR classifiers, eigenfaces, K-means on toy data, "Adam vs SGD on MNIST", stock-price prediction.
- No public list of past 22MAT230 projects was found; check novelty with faculty or seniors.

### Ranking rubric

Each idea was scored 1-5 on seven weighted criteria; the weighted total was scaled to 100.

| Criterion | Weight | A 5 means |
|---|---|---|
| Syllabus coverage | 20% | At least 2 Unit 1 topics, 3 Unit 2 topics and a Unit 3 test, all essential |
| AI centrality | 20% | A trained model is the core of the product |
| Feasibility | 15% | Fits a 4 GB RTX 3050 + Colab, data under about 10 GB, clean 4-way split |
| Deployability | 15% | CPU inference in seconds, small model, fits free hosting |
| Learning value | 10% | New skills beyond the course |
| Novelty / LinkedIn appeal | 10% | Visual, interactive, real domain, not overused |
| Data availability | 10% | Public and downloadable, or simulated |

### The top 10

| Rank | Project | Domain | Score |
|---|---|---|---|
| 1 | PilotLite: compressed-sensing + unrolled-network channel estimation | Wireless / 5G | 95 |
| 2 | **VayuGraph: air-quality gap filling and forecasting** | Air quality | **92** |
| 3 | SharpSat: plug-and-play / unrolled ADMM image deblurring | Vision / satellite | 91 |
| 4 | GridSense: power-grid state estimation + attack detection | Power grid | 90 |
| 5 | MuleNet: mule-ring / money-laundering detection with graph networks | Payment fraud | 88 |
| 6 | Acoustic Radar: sound localisation + microphone self-calibration | Spatial audio | 88 |
| 7 | NiftySparse: sparse NSE portfolio on a market graph | Finance | 87 |
| 8 | BhashaBridge: cross-lingual Indian fact-check search | Indian-language NLP | 86 |
| 9 | ClearSky: satellite cloud and gap removal | Satellite / climate | 82 |
| 10 | Karaoke-maker: robust-PCA voice separation | Music | 79 |

Honourable mentions: undersampled MRI reconstruction, earthquake detection, single-cell clustering, network-intrusion detection, traffic forecasting (same pipeline as VayuGraph, but more common and no free Indian data), MovieLens recommender (overused).

The top three scores were within the scoring error, so team interest decided.

### Why VayuGraph

- **Real problem with real data:** Indian CPCB data really has gaps, so gap filling is a genuine need, not a toy.
- **Covers all three units** with core, not decorative, use of the math.
- **AI carries the product:** the graph neural network forecaster.
- **Very feasible:** a few dozen stations; the model trains in minutes on the RTX 3050.
- **Strong Indian and social angle:** clean air is a major civic issue, and the map is instantly understandable.
- MuleNet was shortlisted alongside; VayuGraph was locked before the zeroth review in early December 2026.

## Existing works (checked from abstracts and repo pages)

| Work | Data | Method | Covers | Does not cover |
|---|---|---|---|---|
| [Kadambari and Chepuri, 2019](https://arxiv.org/abs/1911.07411), IISc Bangalore, ICASSP 2020 submission | PM2.5 from 40 Indian stations, one value per day for 2018, from the CPCB portal; data has "many missing entries" | Learns a station graph and a time graph (a product graph) while filling missing values with Laplacian-regularised nuclear-norm minimisation | Gap filling | Forecasting, fault detection, app |
| [Ferrer-Cid et al., 2022](https://arxiv.org/abs/2201.00378), IEEE IoT Journal | Spanish reference stations; O3, NO2, PM10 | Compares Laplacian interpolation, low-pass graph reconstruction and kernel reconstruction; kernel-based was best | Gap filling (reconstruction from neighbours) | Forecasting, fault detection evaluation, app |
| [Do et al., 2018](https://arxiv.org/abs/1811.01662) | Mobile street-level air-quality data | Matrix completion with a variational graph autoencoder on the street network | Spatial gap filling | Forecasting, fault detection, app |
| [Bhardwaj et al., 2024](https://arxiv.org/abs/2410.04309) | New Delhi; 28 low-cost sensors added to the public network; PM2.5 over 30 months (May 2018 to Nov 2020) | Space-time kriging under simulated sensor failures; found 660 hotspots on the public network and 189 hidden hotspots | Spatial estimation, hotspots | Forecasting ahead, fault detection, app |
| [PM2.5-GNN, Wang et al., 2020](https://arxiv.org/abs/2002.12898), ACM SIGSPATIAL 2020 poster | "A real-world dataset" (details not in the abstract) | Graph neural network with domain knowledge for PM2.5 | Forecasting; reported as deployed online | Gap filling, fault detection |
| [DCRNN, Li et al., ICLR 2018](https://github.com/liyaguang/DCRNN) | Traffic: METR-LA (Los Angeles), PEMS-BAY | Diffusion convolution + recurrent network | Forecasting (traffic) | Air quality, gap filling, fault detection |
| [Sharma and Mauzerall, 2022](https://collaborate.princeton.edu/en/publications/analysis-of-air-pollution-data-in-india-between-2015-and-2019/), Aerosol and Air Quality Research 22(2) | CPCB continuous and manual networks 2015-2019; US AirNow PM2.5 for Delhi, Kolkata, Mumbai, Hyderabad, Chennai | Reanalysis and quality control of government data | Data curation | Gap filling as a method, forecasting, fault detection |
| [aqi-india (GitHub)](https://github.com/adityarc19/aqi-india) | Kaggle city-level daily data | Exploratory analysis + decision tree classifying AQI buckets | AQI category classification | Gap filling, forecasting, fault detection |

Conclusion used for the novelty claim: each work covers at most one of our three tasks; none combines gap filling, forecasting and fault flagging.

## The data and the monitoring network

### Monitoring network facts

| Fact | Value | Source |
|---|---|---|
| Continuous stations, 2015 vs 2019 | Under 50 → over 220 | [Sharma and Mauzerall, 2022](https://mauzerall.scholar.princeton.edu/sites/g/files/toruqf2836/files/aaqr-21-08-oa-0204.pdf) |
| Reporting | Real-time data every 15 minutes, archived publicly by CPCB | Same paper; [UrbanEmissions](https://urbanemissionsinfo.github.io/AQI_bulletins/scrollytale) |
| Continuous stations, Feb 2024 | 512 | [UrbanEmissions](https://urbanemissionsinfo.github.io/AQI_bulletins/scrollytale) |
| Manual stations, Feb 2023 | 883 (daily averages, at least 103 days a year) | Same |
| Cities reporting AQI, 2015 → 2023 | Grew 10-fold | Same |
| Operators | CPCB, state pollution control boards and committees, IMD, IITM | [CAAQMS station list](https://app.cpcbccr.com/ccr_docs/caaqms_list_All_India.pdf) |
| Station list snapshot | 358 stations across 31 states and UTs, with coordinates; file dated July 2026; it says the live count differs | Same |

**Stations per city:**

| City | 2023 compilation ([UrbanEmissions](https://urbanemissionsinfo.github.io/AQI_bulletins/scrollytale)) | 2026 list snapshot |
|---|---|---|
| Delhi | 39 | 39 (DPCC 24, IMD 7, CPCB 6, IITM 2) |
| Mumbai | 28 | 21 |
| Hyderabad | 14 | 14 |
| Bengaluru | 13 | 10 |
| Ahmedabad | 9 | 9 |
| Chennai | 8 | 8 |
| Pune | 8 | 8 |
| Kolkata | 7 | 7 |
| Coimbatore | not listed | 1 |
| Kochi | not listed | 1 |

Cities with only one or two stations cannot use neighbour-based gap filling. Delhi is the best start.

**Caution:** the site hosting the station list (app.cpcbccr.com) also hosts an air-quality page that says it is an independent service, not affiliated with CPCB. The list itself says its data comes from CPCB's Central Control Room via data.gov.in. Treat it as a convenient copy, and confirm coordinates against the official portal ([airquality.cpcb.gov.in/ccr](https://airquality.cpcb.gov.in/ccr/)) if anything looks off.

### How CPCB data was cleaned by other researchers

Sharma and Mauzerall removed missing data and treated values above each instrument's reported range as errors, but kept 999.99 for PM10 and PM2.5 because it may mean the true value was above the measurable range.

### Dataset sources

| Source | What it is | Access | Licence and terms |
|---|---|---|---|
| [Kaggle: Air Quality Data in India (2015-2020)](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india) | CPCB readings, hourly and daily, station and city level; 26 cities | Kaggle login | Check on the page. Note: the Baselight mirror used earlier shut down in July 2026 |
| [Princeton CPCB continuous data 2015-2019](https://datacommons.princeton.edu/discovery/catalog/doi-10-34770-60j3-yp02) | Hourly PM2.5, PM10, SO2, NO2, O3 for stations across India | Sign-in, download via Globus | CC BY 4.0 (from earlier research) |
| [OpenAQ v3 API](https://docs.openaq.org/about/about) | Nonprofit collection of public air-quality data | Free API key in the `X-API-Key` header; v1/v2 retired 31 Jan 2025 | [Terms](https://docs.openaq.org/about/terms): one key per person, attribution required, no bulk downloading outside registered use, no competing product on the hosted API, higher rates need payment |
| [CAAQMS station list](https://app.cpcbccr.com/ccr_docs/caaqms_list_All_India.pdf) | Names, operators, coordinates | Open PDF | Point-in-time snapshot |
| [AQI for Indian Cities 2015-2023 (Zenodo)](https://zenodo.org/records/11146316) | Daily city-level AQI from CPCB bulletins (IIT Gandhinagar) | Open download | CC BY 4.0 |
| [Delhi multi-site air quality (Mendeley)](https://data.mendeley.com/datasets/bzhzr9b64v) | Delhi multi-station data | Open download | Check on the page |

### Who already uses this data

- **National Air Quality Index:** the stations feed it.
- **SAFAR:** reported for Delhi, Mumbai, Pune and Ahmedabad; forecasts 1-3 days ahead with the WRF-Chem weather-chemistry model; a 2021 paper reported PM2.5 normalised gross error of 35% for Delhi and 13-20% for the other cities.
- **Delhi Air Quality Early Warning System:** developed in 2018-19 by IITM, IMD, NCMRWF and NCAR to alert on large pollution events.
- **aqicn.org, IQAir and similar sites** collect CPCB data.

## Hosting facts (as of late 2026)

- **Hugging Face:** Gradio and Docker Spaces now need a paid plan to create. Free accounts keep Static Spaces and up to 2 ZeroGPU Gradio Spaces (about 5 minutes of GPU a day; account must be over 30 days old with a verified email). ([HF Spaces docs](https://huggingface.co/docs/hub/en/spaces-overview), [ZeroGPU docs](https://huggingface.co/docs/hub/spaces-zerogpu))
- **Streamlit Community Cloud:** about 690 MB to 2.7 GB of memory (from a February 2024 document), apps sleep after 12 hours without traffic. ([limits](https://docs.streamlit.io/knowledge-base/deploy/resource-limits))
- **Render free tier:** sleeps after 15 minutes, about a minute to wake, 750 instance-hours a month. ([Render docs](https://render.com/docs/free))
- **Choice:** Streamlit Community Cloud, precomputed results, a static landing page and a recorded demo video.

## Portfolio advice gathered

- Put a one-line "what and for whom" and a demo GIF at the top of the README.
- Keep a 2-minute demo video, because free apps sleep.
- Include a "hand-written vs library" benchmark table, convergence plots and a significance test.
- Explain why each metric was chosen.
- Most recruiter statistics found online come from blogs and vendors, not hiring studies.

## What is verified and what is not

**Opened and checked:** the existing works table (abstracts and repo pages), the Sharma and Mauzerall paper (station counts and cleaning rules), the CAAQMS station list (counts by city and operator), the UrbanEmissions page, the OpenAQ about, API key and terms pages, the Zenodo record, and the hosting documentation.

**From search summaries only (check before quoting):**

- SAFAR's cities, lead time and error figures.
- The Delhi early warning system details.
- That aqicn.org and IQAir collect CPCB data.
- Kaggle's 26-city list and file names.
- The Princeton dataset's licence and contents (verified in earlier research, but the page was not reachable later).

**Open questions to resolve early:**

1. Does the Kaggle download include station-level hourly data for all 39 Delhi stations?
2. Do station names in the dataset match the coordinate list?
3. How much of Delhi's data is missing per station?
4. Does your RTX 3050 have 4 GB or 6 GB of memory?
5. Has a similar project been done in this course before? Ask faculty or seniors.
