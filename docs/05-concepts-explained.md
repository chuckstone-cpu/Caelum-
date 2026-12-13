# 05. Concepts explained

Every idea in this project can be explained with an everyday picture. This file gives the picture first, then what the idea does in VayuGraph. It ends with ready-made explanations and likely questions.

## The whole project as a story

Imagine a city with 39 smoke detectors for dust, spread across rooftops. Some go quiet for days. Some get stuck and keep shouting the same number. There are big empty areas between them. VayuGraph is a smart assistant that:

1. **Guesses the missing readings** by asking nearby detectors and remembering each detector's usual habits.
2. **Groups the city** into neighbourhoods that always get polluted together.
3. **Predicts tomorrow** by watching how pollution moves between neighbours over time.
4. **Spots liars:** if one detector disagrees with all its neighbours, it is probably broken; if a whole neighbourhood jumps together, something real is happening.
5. **Shows it all on a map** anyone can open in a browser.

## Everyday pictures for every concept

### Data ideas

| Concept | Everyday picture | In VayuGraph |
|---|---|---|
| PM2.5 | Invisible dust so fine it slips deep into your lungs | The number we fill, forecast and check |
| Monitoring station (CAAQMS) | An automatic weather box that also smells the air | Our data source; Delhi has 39 |
| Data matrix | A giant attendance register: rows are stations, columns are hours | Everything we work on |
| Missing data | Blank cells in the register on days a station was absent | The holes we fill |
| Mask | A sticker on each cell saying "real reading" or "blank" | Tells every method which cells to trust |

### Unit 1: the station network

| Concept | Everyday picture | In VayuGraph |
|---|---|---|
| Distance matrix | A mileage chart on a road map, showing the distance between every pair of towns | Distance in km between every pair of stations |
| Graph | A friendship map: dots are people, lines join friends, thicker lines mean closer friends | Stations are dots, nearby stations are joined |
| Laplacian | A "disagreement meter" for the friendship map: it is small when friends agree and big when they argue | Measures how unevenly pollution is spread across neighbours; used in gap filling, zones and forecasting |
| Kirchhoff's laws | Water pipes: what flows into a junction must flow out | The Laplacian is the same matrix engineers use for circuits; stations are junctions, links are wires |
| Fourier transform | Splitting a song into bass, middle and treble | On the graph: splitting pollution into a smooth city-wide haze (bass) and sharp local spikes (treble) |
| Toeplitz filter | A sliding window that averages the last few values, the same way everywhere | Smoothing readings over time; also what a 1-D convolution in a neural network does |
| Spectral clustering | Finding friend circles by watching who always hangs out together | Finding pollution zones |
| K-means | Placing a few meeting points and sending everyone to the nearest one, then moving the points to the middle of each group, and repeating | The final step of spectral clustering |
| Eigenvectors | The natural "shapes" a network prefers, like the notes a guitar string can play | The graph Fourier patterns and the coordinates used for clustering |
| Eigengap | A sudden big jump in a sorted list of numbers | Tells us how many zones naturally exist |

### Unit 2: filling gaps and learning

| Concept | Everyday picture | In VayuGraph |
|---|---|---|
| Low-rank | A huge recipe book that really uses only five base sauces | The register is mostly made of a few patterns: daily rush hours, weather, season |
| SVD | Separating a smoothie back into its fruits, biggest share first | Breaks the register into its patterns |
| Matrix completion | Solving a Sudoku: the rules (few patterns) let you fill blanks from the filled cells | Filling missing readings |
| Proximal step / SVT | Trimming a hedge: cut every branch by the same amount, and small branches disappear | Keep strong patterns, drop weak ones |
| ADMM | Two people solving a big puzzle in turns, with a referee who keeps track of where they disagree and nudges them to agree | Splits gap filling into "match the data and agree with neighbours" and "use few patterns" |
| Augmented Lagrangian | The referee's notebook plus a penalty for disagreeing | The mechanism that makes ADMM converge |
| Loss function | A score of how wrong you were | Average forecast error in µg/m³ |
| Gradient descent | Walking downhill in fog by always stepping where the ground slopes down | How the forecaster learns |
| SGD | Doing that using a few random examples at a time instead of all of them | Faster, noisier learning |
| Adam | A hiker who adjusts step size for each direction based on recent steps | The optimiser we use; steadier and faster |

### The AI model

| Concept | Everyday picture | In VayuGraph |
|---|---|---|
| Neural network | A big adjustable formula that tunes itself from examples | The forecaster |
| GCN (graph convolution) | Each person updating their opinion by listening to their friends | Each station mixes in its neighbours' readings |
| GRU | A diary that decides what to remember and what to forget each hour | Keeps track of the pollution trend |
| Training, validation, test split by time | Studying from old exam papers and being tested on next year's paper | Train on the past, test on the future, so the model cannot cheat |
| Baseline | The lazy guess you must beat, like "tomorrow will be like today" | Persistence, historical average, model without the graph |
| Ablation | Removing one ingredient to see if the dish still tastes good | Turning off the graph to prove it helps |

### Unit 3: proof

| Concept | Everyday picture | In VayuGraph |
|---|---|---|
| Estimation | Working out what is normal for someone, such as how late a friend usually is | Each station's normal error level |
| Hypothesis test | A courtroom: assume innocent ("sensor is fine") unless the evidence is too strong | Flagging faulty readings |
| z-score | How many "usual wobbles" away from normal a value is | Above 3 means suspicious |
| CUSUM | Adding up small suspicious signs until they cross a line | Catches slowly drifting sensors |
| p-value | How likely a result this good would be from pure luck | Small means our improvement is real |
| Paired test | Comparing two students on the same exam questions, not different ones | Comparing our forecast and a baseline on the same days |
| Bootstrap | Re-running the experiment on shuffled copies of the test data to see how much the score wobbles | Confidence intervals on our errors |

## Ready-made explanations

### 30 seconds

"Pollution stations in Indian cities often go silent or report wrong numbers, and they're far apart. We connect nearby stations into a network. Using that network, we fill in the missing readings, predict tomorrow's pollution, and catch readings that look wrong. It all shows on a live map. The math comes from our course: graphs, optimisation and statistics."

### 2 minutes

"India's air-quality stations report every 15 minutes, but there are gaps from power cuts and broken sensors, and the stations are far apart. Delhi, for example, has 39 of them.

We treat the stations like friends in a social network: close stations are strong friends, because pollution spreads across nearby areas.

First, we fill the gaps. The data table has a hidden structure: a few patterns like rush hour and winter smog explain most of it, and neighbours read similar values. Our hand-written ADMM solver uses both facts to fill the blanks.

Second, we forecast. A graph neural network lets each station listen to its neighbours, and a GRU remembers the trend over hours. It predicts the next 24 hours.

Third, we check. For each station we learn its normal error range. If a reading is far outside it, we flag it. If one station is odd alone, it's likely a broken sensor; if a group rises together, it's likely real pollution.

We prove every claim against simple baselines with statistical tests, and the results go on a live map."

### Step-by-step walkthrough

Use [03-workflow.md](03-workflow.md) and explain one stage at a time, using the pictures above for each concept.

## Likely questions and answers

**Why do you need a graph? Why not treat each station separately?**
Pollution spreads across nearby areas, so neighbours carry information. When a station is offline, its neighbours are the best clue. We prove this with an ablation: the forecaster without the graph should do worse.

**Why matrix completion and not just averages?**
Averages ignore both time patterns and neighbours. The data table is mostly built from a few patterns, so completion can recover missing values far better, especially during whole-day outages. We test this by hiding real readings and comparing.

**Why ADMM?**
Our goal mixes three demands: match known readings, use few patterns, and keep neighbours similar. That is hard to solve in one step. ADMM splits it into easier steps that take turns until they agree.

**What makes this novel?**
Graph-based gap filling and forecasting each exist. Our contribution is combining gap filling, forecasting and fault flagging in one system on Indian data, with the core math written by hand and every claim tested.

**How is this different from SAFAR?**
SAFAR is a government forecasting service that uses a weather-chemistry simulation for a few cities. Ours is data-driven and lightweight, and it also fills gaps and flags suspicious sensors.

**Where is the AI?**
The forecaster is a graph neural network with a recurrent unit that we design and train. The gap filler and clustering are unsupervised learning methods.

**Where do you use an LLM?**
Only, optionally, to turn the forecast into a plain-language health note. The forecast, gap filling and fault flags all come from our own methods.

**How do you know a flagged reading is a fault and not real pollution?**
One station disagreeing with all its neighbours points to a fault. Several neighbours rising together points to a real event. We test the detector by injecting fake faults.

**How do you know your model is better and not lucky?**
We compare against baselines on the same test days with paired statistical tests and report p-values and confidence intervals.

**What are the limitations?**
Station data has gaps and errors we cannot fully verify; coverage between stations is still thin; we start with one city and one pollutant; and the forecaster has no access to future weather unless we add it.
