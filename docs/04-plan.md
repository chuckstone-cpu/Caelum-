# 04. Plan

## Roles

Each member owns one area, writes that part of the report, and can explain it in the viva. Everyone reviews everyone else's work.

| Member | Owns | Syllabus they become the expert on | Stages |
|---|---|---|---|
| A: Data and graph | Download, cleaning, station coordinates, distance matrix, Laplacian, graph Fourier view, spectral clustering, K-means | Distance matrices, graphs, Laplacians, Kirchhoff's laws, graph Fourier, spectral clustering, K-means | 1, 2, 3, 5 |
| B: Solver | Gap-filling baselines, SVT, graph-regularised ADMM, convergence plots, checks against libraries | Matrix completion, proximal algorithms, augmented Lagrangian, ADMM | 4 |
| C: AI model | NumPy GCN check, GCN-GRU in PyTorch, forecasting baselines, training curves, ablation | Loss functions, gradient descent, SGD, Adam, Toeplitz view of convolution | 6 |
| D: Statistics and app | Masking tests, paired tests, bootstrap intervals, fault detector, Streamlit app, nightly job, demo video | Estimation, hypothesis testing | 7, 8, 9 |

Fill in names here: A = ___, B = ___, C = ___, D = ___.

## Timeline (about 14 weeks)

Dates depend on the review schedule. Fill them in once announced.

| Weeks | Goal | Deliverable |
|---|---|---|
| 0 (done) | Idea locked, zeroth review | Problem statement, novelty, existing works, syllabus mapping |
| 1-2 | Everyone reads Strang on graphs, Laplacians and the SVD; set up the repo; download and clean Delhi data | Clean data matrix, mask heatmap, station map |
| 3-5 | A: graph and clustering. B: SVT working. C: forecasting baselines. D: masking test harness | First gap-filling results table (baselines vs SVT) |
| 6-8 | B: graph ADMM. C: GCN-GRU trained. D: paired tests and bootstrap | Mid-term demo: gap-filling and forecasting results with tests |
| 9-11 | Fault detector, ablation, zones on the map, first version of the app | Working app on Streamlit with all five pages |
| 12-13 | Live nightly updates (optional), second city or one extension, README with GIF, demo video | Public app link, demo video |
| 14 | Final report (IEEE style, 8-15 pages), slides, viva practice, LinkedIn post | Final submission |

## Milestone checklist

- [ ] Repo set up with the suggested layout
- [ ] Delhi data downloaded, cleaned, mask heatmap made
- [ ] Station coordinates matched and plotted
- [ ] Distance matrix, weight matrix, Laplacian built and checked
- [ ] Gap-filling baselines (average, interpolation) scored
- [ ] SVT written and checked against a library
- [ ] Graph ADMM written, convergence plot made, checked against cvxpy on a small case
- [ ] Spectral clustering and K-means written, zones mapped, eigengap plotted
- [ ] NumPy GCN layer matches PyTorch
- [ ] Forecasting baselines scored
- [ ] GCN-GRU trained, SGD vs Adam plotted
- [ ] Ablation (with vs without graph) done
- [ ] Paired tests and bootstrap intervals for every claimed improvement
- [ ] Fault detector tested on injected faults
- [ ] Streamlit app deployed
- [ ] README with demo GIF and results table
- [ ] 2-minute demo video recorded
- [ ] Report and slides finished

## Definition of done

The project is done when:

1. All four hand-written components (graph, gap filling, clustering, statistical tests) run and match library results within a small error.
2. The forecaster beats every baseline, or the report honestly explains where it does not.
3. Every claimed improvement has a statistical test and a confidence interval.
4. The app is live, and the demo video exists as a fallback.
5. Each member can explain their part and the whole pipeline.

## Risks and fallbacks

| Risk | Sign | Fallback |
|---|---|---|
| Station-level hourly data is not in the Kaggle download | Only city-level files | Use Princeton's CPCB compilation, OpenAQ history, or CPCB's own portal; shrink to daily data if needed |
| Station names do not match the coordinate list | Many unmatched stations | Match by hand for Delhi only; that is enough for the core |
| Too many gaps in some stations | More than about 60% missing | Drop those stations from training, but still show them filled on the map with a warning |
| ADMM does not converge | Disagreement stops falling | Tune the penalty ρ, check the linear solve, start from the SVT answer |
| GCN-GRU is no better than the baseline | Paired test not significant | Report it honestly; try weather inputs, a longer history window, or a simpler model; the gap filler and fault detector still stand |
| GPU memory runs out | Out-of-memory errors | Smaller batch, shorter history window, or train on Colab/Kaggle |
| Free hosting sleeps or runs out of memory | App slow to wake or crashes | Precompute results; keep the app read-only; rely on the demo video |
| Running out of time | Behind schedule by week 9 | Cut extensions, the second city and live updates; keep the core four components and the app |

## Report outline (IEEE style)

1. Introduction and problem statement
2. Existing works
3. Data and monitoring network
4. Method: station graph; gap filling; zones; forecasting; fault flagging
5. Experiments: setup, baselines, metrics
6. Results with statistical tests
7. Syllabus mapping (one table)
8. Limitations and future work
9. Conclusion
10. References
