# 01. The full idea

## Title

**A Graph-Based Framework for Imputing, Forecasting and Validating PM2.5 Readings from Indian Air Quality Monitoring Stations**

- **Imputing** = filling in missing readings.
- **Forecasting** = predicting the next 24 hours.
- **Validating** = checking whether a reading can be trusted.

## Abstract

Air quality monitoring stations in Indian cities often report incomplete or faulty data, and most stations are too far apart to capture pollution between them. This project proposes a graph-based framework that uses the network of nearby stations to address three tasks together: filling missing PM2.5 readings, forecasting the next 24 hours at each station, and flagging suspicious readings. Stations are linked by distance to form a network. Missing values are recovered by matrix completion solved with ADMM, stations are grouped into pollution zones by spectral clustering, and a graph neural network with a recurrent unit forecasts future levels. Statistical tests flag unusual readings and separate a likely sensor fault from a likely real pollution event. We plan to evaluate the framework on public CPCB data, beginning with Delhi, against simple baselines. The results will be shown on a live city map.

**Keywords:** air quality, PM2.5, graph neural network, matrix completion, ADMM, anomaly detection

Once results exist, change "proposes" and "plan to evaluate" to what was actually shown, and add one headline number (for example, the forecast improvement over the simplest baseline).

## The problem, explained

### What PM2.5 is

PM2.5 is dust smaller than 2.5 micrometres, about 30 times thinner than a human hair. It goes deep into the lungs and blood. It is the pollutant most closely tied to health harm, and it is what most Indian AQI warnings are about.

### Who measures it

The Central Pollution Control Board (CPCB) and state pollution boards run **Continuous Ambient Air Quality Monitoring Stations (CAAQMS)**: fixed automatic boxes on rooftops and poles. Each one measures pollutants and weather and reports every 15 minutes. The data feeds India's public Air Quality Index. There were under 50 such stations in 2015, over 220 in 2019, and 512 by February 2024. Delhi has the most, 39 in the 2023 compilation. (Sources in [06-research-context.md](06-research-context.md).)

### What goes wrong

1. **Readings go missing.** Power cuts, maintenance, network failures and broken sensors leave holes. Researchers who analysed 2015-2019 CPCB data had to deal with inconsistencies and data gaps before they could use it. A hole can hide a bad-air day and breaks any model that expects complete data.
2. **Stations are far apart.** In New Delhi, researchers who added 28 low-cost sensors found 189 pollution hotspots that the public stations alone had missed.
3. **Today's number is not enough.** A reading says the air is bad now. Schools, hospitals, commuters and city officials need to know about tomorrow.
4. **Some readings lie.** A stuck or faulty sensor can report a wrong value. A real event, such as a fire, a festival or a dust storm, can look just as unusual. Telling the two apart matters: one needs a repair crew, the other needs a public warning.

### Why it is not easy

Pollution depends on **place** and **time** together. Nearby stations rise and fall together (wind carries pollution across the city), and each station has daily and seasonal rhythms (rush hour, winter smog). Filling a hole with a plain average ignores both. A good method must use neighbours and history at the same time.

### Problem statement

Given incomplete and sometimes faulty PM2.5 readings from a limited set of monitoring stations in an Indian city, estimate the missing values, forecast the next 24 hours at each station, and flag readings that do not fit.

## Objectives

1. Fill missing station readings using neighbouring stations and past patterns.
2. Forecast PM2.5 for the next 24 hours at every station.
3. Flag suspicious readings, separating a likely sensor fault (one station disagrees with its neighbours) from a likely real event (a group of neighbours rises together).
4. Group stations into pollution zones that behave alike.
5. Show everything on a live city map.

## Scope

- **In:** one city first (Delhi), PM2.5 first, public data, software only, estimates at existing stations.
- **Out (for now):** installing sensors, predicting values at arbitrary street addresses, medical advice, real-time alerts to the public.
- **Possible later:** more cities, more pollutants, weather inputs, low-cost sensors (see [02-syllabus-and-constraints.md](02-syllabus-and-constraints.md#scaling-directions)).

## The one idea that ties it together

**Stations are treated like friends in a social network.** Close stations are strong friends. Every part of the project asks the friends:

| Task | How the network helps |
|---|---|
| Fill a missing reading | Ask the station's friends what they read, and remember the station's own usual pattern |
| Group the city | Find circles of friends who always move together |
| Forecast tomorrow | Let each station listen to its friends, hour after hour, to see what is coming |
| Catch a liar | If one station disagrees with all its friends, suspect the sensor; if a whole circle rises together, suspect a real event |

## Novelty

The contribution is the **combination**: one station network drives gap filling, forecasting and fault flagging in a single working system for an Indian city. None of the existing works we checked covers all three. Graph-based gap filling and graph-based forecasting each already exist, so we do not claim to have invented either.

1. **One pipeline.** Gap-filled data feeds the forecaster, and the same neighbour estimates expose suspicious readings.
2. **Fault or real event.** Neighbours are used to separate a likely broken sensor from a likely real pollution episode.
3. **Explainable core.** The graph building, gap-filling solver and clustering are written by hand, so every estimate can be traced.
4. **Measured claims.** Known readings are hidden on purpose to test gap filling, forecasts are compared with simple baselines, and statistical tests check that gains are not luck.
5. **Usable output.** A live map shows filled values, forecasts, zones and alerts.

Say "combination" and "single system" in reviews. Do not say "first ever".

## Existing works

| Work | What it does | What it leaves open for us |
|---|---|---|
| [Kadambari and Chepuri, 2019](https://arxiv.org/abs/1911.07411) (IISc Bangalore) | Learns station and time graphs and fills missing PM2.5 values, using 40 Indian stations, daily values for 2018 | No forecasting or fault flagging |
| [Ferrer-Cid et al., 2022](https://arxiv.org/abs/2201.00378) | Compares graph methods that reconstruct sensor readings from neighbours, on Spanish stations | No forecasting; fault detection not evaluated; not Indian data |
| [Do et al., 2018](https://arxiv.org/abs/1811.01662) | Estimates street-level air quality from mobile sensors with a graph neural network | No forecasting or fault flagging |
| [Bhardwaj et al., 2024](https://arxiv.org/abs/2410.04309) | Finds hidden pollution hotspots in Delhi from sparse sensors, including simulated sensor failures | Estimates across space; does not forecast ahead or detect faults |
| [PM2.5-GNN, Wang et al., 2020](https://arxiv.org/abs/2002.12898) | Forecasts PM2.5 with a graph neural network; reported as deployed online | Gap filling and fault flagging are not its focus |
| [DCRNN, Li et al., 2018](https://github.com/liyaguang/DCRNN) | Graph + recurrent network for forecasting; our forecaster's design draws on it | Built for traffic, not air quality |

Government services also exist: SAFAR forecasts air quality 1-3 days ahead for Delhi, Mumbai, Pune and Ahmedabad using a weather-chemistry simulation model, and Delhi has an Air Quality Early Warning System. VayuGraph is different: it is data-driven and lightweight, and it also fills gaps and flags suspicious sensors. (These two facts come from search summaries; see [06-research-context.md](06-research-context.md#what-is-verified-and-what-is-not).)

## What success looks like

- Gap filling beats the station average and simple interpolation, especially for whole-day outages.
- The forecaster beats "same as yesterday" and the historical average, and the graph version beats the same model without the graph, with a statistical test showing the gain is real.
- The fault detector catches most deliberately injected faults while keeping false alarms low.
- A working public map with a recorded demo, a README and an IEEE-style report.
