# 02. Syllabus and constraints

The syllabus is the most important constraint on this project. It is a term project for **22MAT230 Mathematics for Computing 4**, so the examiners will judge how well the course math is used. Every feature must earn its place by using syllabus math, supporting it, or making it usable.

## The course: 22MAT230 Mathematics for Computing 4

- **Programme:** B.Tech CSE-AI (BTC-AIE), Amrita Vishwa Vidyapeetham, curriculum June 2022, Semester IV
- **L-T-P-C:** 2-1-3-4 (4 credits)
- **Main textbook:** Gilbert Strang, *Linear Algebra and Learning from Data*, Wellesley-Cambridge Press, 2019
- **Other references:** Efron and Hastie, *Computer Age Statistical Inference*; Boyd and Vandenberghe, *Convex Optimization*; Boyd and Vandenberghe, *Introduction to Applied Linear Algebra: Vectors, Matrices, and Least Squares*

### Course objectives

- Lay down the basic concepts and techniques of linear algebra, calculus and basic probability theory needed for later study.
- Explore concepts first through computational experiments, then understand the theory behind them.
- Appreciate the wide application of these subjects in science.
- Connect linear algebra, differential equations and probability theory.

### Course outcomes

| CO | Statement | How VayuGraph shows it |
|---|---|---|
| CO1 | Demonstrate the techniques of linear algebra needed for AI | Station graph, Laplacian, graph Fourier analysis, spectral clustering |
| CO2 | Apply the tools and techniques of optimization to analyze physical systems | Matrix completion with ADMM on a real physical sensing network |
| CO3 | Apply the principles of statistics to perform data analysis | Estimating normal behaviour, hypothesis tests for faults and for model comparison |
| CO4 | Apply modern computational tools and techniques for solving advanced problems in linear algebra, optimization and statistics needed for AI | NumPy implementations checked against libraries, PyTorch model, deployed app |

### Evaluation pattern

| Assessment | Type | Weight |
|---|---|---|
| Assignments (minimum 3) | Internal | 30% |
| Quizzes (minimum 2) | Internal | 20% |
| Mid-term examination | Internal | 20% |
| Term project / end-semester examination | External | 30% |

### Syllabus topics

**Unit 1: Linear Algebra 4 (special matrices).** Fourier transform (discrete and continuous); shift matrices and circulant matrices; the Kronecker product; Toeplitz matrices and shift-invariant filters; graphs, Laplacians and Kirchhoff's laws; clustering by spectral methods and K-means; completing rank-one matrices; the orthogonal Procrustes problem; distance matrices.

**Unit 2: Calculus 4 (optimization).** Optimization methods for sparsity: split algorithm for L2 + L1; split algorithm for L1 optimization; augmented Lagrangian; ADMM; ADMM for LP and QP; matrix splitting and proximal algorithms; compressed sensing; matrix completion. Optimization methods for neural networks: gradient descent, stochastic gradient descent, Adam (adaptive methods); loss function and learning function.

**Unit 3: Probability and statistics 4.** Basics of statistical estimation theory and testing of hypothesis.

## How each topic is used

### Unit 1

| Topic | Used? | Where and why |
|---|---|---|
| Distance matrices | Yes, core | Table of km distances between every pair of stations; decides who is a neighbour |
| Graphs and Laplacians | Yes, core | Stations become a network; the Laplacian measures how much neighbouring readings disagree; it is the backbone of gap filling, zones and the forecaster |
| Kirchhoff's laws | Yes, as the origin of the Laplacian | Same matrix as an electrical circuit: stations are junctions, links are wires. Used to explain the Laplacian, not as a separate computation |
| Fourier transform (discrete) | Yes, extended to graphs | Laplacian eigenvectors act as a "graph Fourier" basis: city-wide smooth patterns vs local spikes. The ordinary DFT is the special case of stations on a ring. Optional: plain DFT of a station's time series to show the daily and weekly cycles |
| Shift and circulant matrices | Light | Links the ring-graph Laplacian to the DFT (a circulant matrix is diagonalised by the DFT); explanation in the report |
| Toeplitz matrices, shift-invariant filters | Yes | Moving-average smoothing in time; explains what a 1-D convolution layer does |
| Spectral clustering and K-means | Yes, core | Groups stations into pollution zones; K-means written by hand |
| Kronecker product | Not used yet | See scaling directions (station × time product graph) |
| Completing rank-one matrices | Not used yet | Could be a warm-up: one daily pattern times one station level |
| Orthogonal Procrustes | Not used yet | See scaling directions (aligning sensor positions) |
| Continuous Fourier transform | Not used | No natural role |

### Unit 2

| Topic | Used? | Where and why |
|---|---|---|
| Matrix completion | Yes, core | Filling the stations × hours table |
| Proximal algorithms | Yes, core | The "shrink weak patterns" step (singular value thresholding) |
| Augmented Lagrangian | Yes, core | The penalty-plus-referee mechanism inside ADMM |
| ADMM | Yes, core | Main gap-filling solver that balances known data, few patterns and neighbour smoothness |
| Matrix splitting | Optional | Iterative solving of the small linear system inside ADMM (Jacobi or Gauss-Seidel) instead of a direct solve |
| Split algorithm for L2 + L1, L1 | Optional | Robust version of gap filling that ignores outliers (a sparse "error" part); also links to fault flagging |
| Compressed sensing | Not used as a separate step | Close relative of matrix completion (recover a whole signal from partial measurements); see scaling directions |
| ADMM for LP and QP | Not used yet | See scaling directions (sensor placement) |
| Gradient descent, SGD, Adam | Yes, core | Training the forecaster; SGD vs Adam comparison plot |
| Loss function and learning function | Yes, core | MAE vs MSE loss for the forecaster; the GCN-GRU is the learning function |

### Unit 3

| Topic | Used? | Where and why |
|---|---|---|
| Statistical estimation | Yes, core | Each station's normal error level from history; bootstrap confidence intervals; comparing estimators by error |
| Hypothesis testing | Yes, core | Fault flags (z-test, CUSUM); paired tests showing the forecaster really beats baselines |

Be open in reviews about unused topics: say they have no natural role yet, rather than forcing them in.

## Non-negotiable constraints

1. **Hand-written core math.** Every syllabus method in the core (graph and Laplacian, eigen-decomposition use, K-means, spectral clustering, SVT, ADMM, statistical tests) is written in NumPy by the team. Libraries (scipy, scikit-learn, cvxpy) are used only to check our answers, and the comparison goes in the report. Basic building blocks such as `numpy.linalg.svd` and `numpy.linalg.eigh` are allowed; the algorithms built on them are ours.
2. **AI is a major part.** A model the team designs and trains (the GCN-GRU forecaster) is central to the product.
3. **LLM APIs only as helpers.** Allowed for side features such as plain-language health notes or summaries. Never for gap filling, forecasting or fault detection. If a core task ever needs a language model, it must be our own model.
4. **Software only.** No hardware or sensors.
5. **Hardware budget.** One RTX 3050 laptop GPU (check whether it has 4 GB or 6 GB of memory) plus free Colab and Kaggle. Training runs should take minutes to a few hours.
6. **Free deployment.** Must run on free hosting (Streamlit Community Cloud by default) with CPU-only inference that answers in seconds.
7. **Honest claims.** Every claimed improvement is measured against a baseline and checked with a statistical test. Data limitations are stated openly.
8. **Data licences.** Public data only, cited. OpenAQ requires attribution and forbids building a competing product on its hosted API. Show sample outputs publicly; do not re-publish raw datasets.
9. **Team of four, one semester.** Each member owns a clear part and can explain it in the viva.

## Rules for scaling the project

Any new feature should pass this checklist before work starts:

1. **Does it use or support a syllabus topic?** Name the topic and unit. If it uses none, it is optional polish and comes last.
2. **Is the syllabus math still hand-written?** Never replace our NumPy solver with a library call in the core.
3. **Does it have a baseline and a test?** A new model or method must be compared with something simpler, with a Unit 3 test.
4. **Does it fit the hardware and hosting?** Training on the 3050 or Colab; inference on CPU in seconds; total app memory well under the free-tier limit.
5. **Is the data public and licensed for this use?**
6. **Does someone own it?** Assign it to a team member before starting.
7. **Does it protect the deadline?** Core pipeline first; extensions only after the core works end to end.

## Scaling directions

Ordered roughly from easiest to hardest. Each one says which syllabus topic it adds.

| Extension | What it adds | Syllabus gain |
|---|---|---|
| Daily and weekly cycle analysis with the DFT | Shows rush-hour and weekend rhythms in each station | Fourier transform (discrete) used directly |
| Weather inputs (wind, temperature, humidity) | Better forecasts | Loss and learning functions (richer inputs) |
| Second city (Mumbai, Hyderabad or Bengaluru) | Shows the method generalises | Same topics, stronger evaluation |
| More pollutants (PM10, NO2) | Fuller picture | Matrix completion across a stations × time × pollutant structure |
| Robust gap filling (low-rank + sparse) | Ignores outliers while filling gaps; the sparse part doubles as a fault signal | Split algorithms for L2 + L1, L1 |
| Matrix-splitting solver inside ADMM | Faster inner solve, more syllabus | Matrix splitting |
| Station × time product graph | Treats space and time links in one graph | Kronecker product |
| Rank-one warm-up model | One daily pattern times one level per station, as a first baseline | Completing rank-one matrices |
| Sensor placement: where should the next station go? | Chooses new station locations that most reduce gap-filling error | Compressed sensing ideas, ADMM for LP/QP |
| Low-cost sensor alignment | Locate low-cost sensors from noisy pairwise distances, then align the recovered layout to the map | Distance matrices, orthogonal Procrustes |
| Unrolled gap-filling network | Turn each ADMM step into a trainable layer so the AI learns the solver's settings | Makes Unit 2 and the AI part one and the same |

## Related Semester IV courses

These are optional links that can strengthen the report or give the team more confidence:

- **22AIE213 Machine Learning:** preprocessing, missing data, cross-validation, K-means, spectral clustering, PCA, neural networks.
- **22AIE212 Design and Analysis of Algorithms:** complexity of the solvers, graph algorithms.
- **22AIE211 Introduction to Communication and IoT:** sensor networks and data transport (for example, MQTT) if the live pipeline grows.
