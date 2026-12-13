# 03. Complete workflow

The pipeline has nine stages. Each stage lists what goes in, what comes out, how it works, which syllabus topic it uses, how to check it, and the options. The options are deliberate: pick the simplest one first, get the whole pipeline working end to end, then improve.

```mermaid
flowchart LR
    A[1. Get data] --> B[2. Clean]
    B --> C[3. Build station graph]
    C --> D[4. Fill gaps]
    C --> E[5. Find zones]
    D --> F[6. Forecast]
    D --> G[7. Flag faults]
    F --> H[8. Evaluate]
    G --> H
    E --> I[9. App and live updates]
    H --> I
```

## Stage 1: Get the data

- **In:** nothing.
- **Out:** raw hourly PM2.5 per station, plus each station's name, latitude and longitude.
- **How:**
  1. Download the Kaggle dataset "Air Quality Data in India (2015-2020)". Confirm it includes the station-level hourly file and a station list (search results mention `station_hour.csv` and `stations.csv`; check this yourself).
  2. Get station coordinates. The CAAQMS station list PDF has latitude and longitude for 358 stations, including all 39 in Delhi. Match station names between the two sources by hand where needed.
  3. Optional: register for an OpenAQ API key for recent data.
- **Check:** count stations and hours per city; plot each Delhi station on a map to catch coordinate mistakes.
- **Options:** Princeton's CPCB 2015-2019 compilation as a cross-check (needs sign-in); a second city later.

## Stage 2: Clean

- **In:** raw readings.
- **Out:** a table with one row per station and one column per hour (the **data matrix**), plus a **mask** saying which cells are really observed.
- **How:**
  1. Remove impossible values: negative numbers, values above the instrument's range.
  2. Mark stuck sensors (the same value for many hours) as missing.
  3. Keep one city (Delhi) and a fixed period (for example, two full years).
  4. Record the missing-data rate per station; drop stations that are almost never online.
- **Check:** a heatmap of the mask (stations × time) showing where gaps are.
- **Note:** researchers cleaning CPCB data kept 999.99 for PM values because it may mean "above the measurable range", not an error. Decide and document how you treat it.

## Stage 3: Build the station graph

- **In:** station coordinates.
- **Out:** the distance matrix, the weight matrix (link strengths) and the graph Laplacian.
- **How:**
  1. **Distance matrix:** great-circle distance in km between every pair of stations.
  2. **Weights:** close stations get strong links, far stations weak or none. Typical choice: a Gaussian kernel of distance, set to zero beyond a cut-off (try 10-20 km).
  3. **Laplacian:** degree matrix minus weight matrix. Also compute the normalised Laplacian for clustering and the GCN.
  4. **Graph Fourier view:** eigenvectors of the Laplacian; low ones are smooth city-wide patterns, high ones are local spikes.
- **Syllabus:** distance matrices, graphs and Laplacians, Kirchhoff's laws, Fourier transform on graphs.
- **Check:** draw the graph on the map; confirm the smallest Laplacian eigenvalue is zero and the graph is connected.
- **Options:** weights from correlation of past readings instead of distance; a combination of both.

## Stage 4: Fill the gaps (imputation)

- **In:** data matrix with holes, mask, Laplacian.
- **Out:** a complete data matrix.
- **Methods, simplest first:**

| Method | Idea | Role |
|---|---|---|
| Station average | Fill with the station's mean | Baseline |
| Interpolation in time | Draw a line between the readings before and after the hole | Baseline |
| Singular value thresholding (SVT) | The table is built from a few patterns (daily cycle, weather, season), so keep the strong patterns, shrink the weak ones, put real readings back, repeat | Hand-written, first real method |
| Graph-regularised matrix completion with ADMM | Ask for three things at once: match the known readings, use few patterns, keep neighbours similar. ADMM splits this into two helpers that take turns plus a referee that pushes them to agree | Hand-written, main method |

- **Syllabus:** matrix completion, proximal algorithms, augmented Lagrangian, ADMM.
- **Check:** on a small sample, compare SVT with a library SoftImpute implementation and the ADMM result with the same goal solved by cvxpy; plot the ADMM disagreement falling each round (the convergence plot).
- **For the curious (the goal ADMM solves):** minimise (error on known cells) + λ × (number-of-patterns penalty, the nuclear norm) + α × (neighbour disagreement measured by the Laplacian).
- **Options:** robust version with a sparse outlier part (L1); matrix-splitting inner solver; learn the settings λ and α by unrolling (see scaling directions).

## Stage 5: Find pollution zones

- **In:** complete data matrix (or the distance graph).
- **Out:** a zone label for each station.
- **How:**
  1. Build a similarity graph from how alike stations' readings are over time.
  2. Take its Laplacian and the eigenvectors with the smallest eigenvalues.
  3. Run hand-written K-means on those eigenvector coordinates.
  4. Choose the number of zones from the **eigengap** (a big jump in the eigenvalues).
- **Syllabus:** spectral clustering, K-means, Laplacians.
- **Check:** compare with plain K-means on raw readings and with scikit-learn's spectral clustering; look at the zones on a map and see whether they make sense (traffic corridors, industrial belts, green areas).

## Stage 6: Forecast the next 24 hours

- **In:** complete data matrix, graph, time features (hour, day of week), optional weather.
- **Out:** 24 hourly PM2.5 predictions per station.
- **Model:** a GCN-GRU (graph convolution inside a recurrent unit, in the style of DCRNN).
  - The **GCN** part lets each station listen to its neighbours, weighted by link strength.
  - The **GRU** part reads the hours in order and keeps a memory of the trend.
- **Training:**
  - Loss: MAE (mean absolute error); report MSE too and discuss the difference.
  - Optimiser: Adam; also run SGD once and plot both training curves.
  - Split by time, never at random: for example, train on the first 70% of the period, validate on the next 15%, test on the last 15%.
  - Early stopping on validation error.
- **Hand-written proof:** a 2-layer GCN forward pass in NumPy on a small example, matching the PyTorch layer's output.
- **Baselines:** same hour yesterday (persistence); historical average by station, month and hour; an LSTM per station without the graph.
- **Syllabus:** gradient descent, SGD, Adam, loss and learning functions; graph Fourier view of the GCN; Toeplitz view of temporal convolution.
- **Options:** PyTorch Geometric Temporal for ready layers; a simpler graph + 1-D convolution model if the GRU is slow.

## Stage 7: Flag suspicious readings

- **In:** real readings, expected readings (from the gap filler or the forecaster), history.
- **Out:** a flag per station-hour, labelled "likely sensor fault" or "likely real event".
- **How:**
  1. **Residual** = actual minus expected.
  2. **Estimate** each station's normal residual mean and spread from history.
  3. **Test:** z = residual ÷ spread. If |z| > 3, flag (about 0.3% false alarms for a healthy, bell-shaped residual). The threshold is adjustable.
  4. **Slow drift:** a CUSUM test adds up small surprises over time and fires when the total gets too large.
  5. **Fault or event:** one flagged station alone = likely sensor fault; several neighbours flagged together = likely real event.
- **Syllabus:** statistical estimation, hypothesis testing.
- **Check:** inject fake faults (stuck value, sudden jump, slow drift) into clean data and count how many are caught and how many false alarms appear.

## Stage 8: Evaluate

| What | How | Test |
|---|---|---|
| Gap filling | Hide 10%, 20% and 40% of known readings (random cells and whole-day outages), fill them, compare with the truth | RMSE and MAE per method |
| Forecasting | MAE at 1 h, 6 h and 24 h ahead on the test period | Paired t-test, Wilcoxon or Diebold-Mariano vs each baseline; bootstrap confidence intervals |
| Graph value | Same forecaster with and without the graph (ablation) | Paired test |
| Fault flagging | Injected faults | Detection rate vs false-alarm rate |
| Hand-written code | Ours vs library on the same input | Error difference and runtime |

## Stage 9: App and live updates

- **App (Streamlit):**
  1. **Live map:** coloured station circles (Indian AQI colours) and a filled-in pollution layer between them (Folium or pydeck).
  2. **Forecast:** click a station, see the next 24 hours with an uncertainty band.
  3. **Zones:** the spectral-clustering map.
  4. **Alerts:** red pins for likely faults, orange for likely real events, each with its z-score.
  5. **Math mode:** ADMM convergence, Laplacian eigenvalues and eigengap, smooth vs rough patterns.
- **Live updates (optional):** a scheduled GitHub Action fetches recent readings from OpenAQ each night, runs gap filling, forecasting and tests on CPU, and saves a small results file. The app only reads that file, so it loads fast and stays within free limits.
- **Hosting:** Streamlit Community Cloud (free; apps sleep after 12 hours without visitors). Add a static landing page (GitHub Pages) with GIFs and the results table, and a 2-minute demo video in case the app is asleep.
- **Optional LLM helper:** turn the forecast into a plain-language health note. The numbers always come from our model.

## Suggested repository layout

```
vayugraph/
├── docs/                 # these documents
├── data/                 # raw and cleaned data (keep large files out of git)
├── notebooks/            # exploration and plots
├── src/
│   ├── data/             # loading and cleaning (Stages 1-2)
│   ├── graph/            # distance matrix, Laplacian, graph Fourier (Stage 3)
│   ├── impute/           # baselines, SVT, graph ADMM (Stage 4)
│   ├── cluster/          # K-means, spectral clustering (Stage 5)
│   ├── forecast/         # GCN-GRU, baselines, training (Stage 6)
│   ├── detect/           # residual tests, CUSUM (Stage 7)
│   └── evaluate/         # masking tests, statistical tests (Stage 8)
├── tests/                # ours-vs-library checks
├── app/                  # Streamlit app (Stage 9)
└── report/               # IEEE-style report and figures
```

This layout is a suggestion. Keep the hand-written math separate from library-based code so reviewers can see it clearly.
