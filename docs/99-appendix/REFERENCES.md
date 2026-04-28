# References: neo-triage

Citations used across the documentation. Formal bibliography for the paper is maintained separately in BibTeX.

---

## Peer-reviewed & preprint literature

### Primary references

- **Vereš, P., et al. (2025).** "Machine learning classification of Near-Earth Object Confirmation Page candidates." *arXiv:2505.11910* — ML baseline our work compares against; primary source of training data.

- **Wagg, T., et al. (2024).** "Rubin Observatory LSST and the NEO follow-up challenge." *arXiv:2408.12517* — Defines the LSST-era follow-up problem we address.

- **Nesvorný, D., et al. (2024).** "NEOMOD3: An updated model of the Near-Earth Object population." — Population model used as prior in our Bayesian classifier.

- **Chow, C. H. et al. (2026).** "LSST imminent impactor predictions." *arXiv:2602.06314* — Context for hazardous-object detection scenarios.

### Methodological

- **Mitchell, M., et al. (2019).** "Model Cards for Model Reporting." *Proceedings of the Conference on Fairness, Accountability, and Transparency* (FAT\*). — Model Card template used in [MODEL_CARD.md](../05-ml/MODEL_CARD.md).

- **Bailey, D. H., López de Prado, M., et al. (2014).** "The Probability of Backtest Overfitting." *Journal of Computational Finance.* — Referenced for methodology discipline (author's prior work in quant finance).

- **López de Prado, M. (2018).** *Advances in Financial Machine Learning.* Wiley. — Reference for CPCV, DSR, PBO concepts.

- **Harvey, C. R., Liu, Y. (2015).** "Backtesting." *Journal of Portfolio Management.*

- **Thorp, E. O. (2006).** "The Kelly Criterion in Blackjack Sports Betting, and the Stock Market." *Handbook of Asset and Liability Management.*

### Background — NEO surveys and follow-up

- **Vereš, P., Chesley, S. R. (2018).** "Statistical analysis of observational patterns of near-Earth objects."

- **Denneau, L., et al. (2013).** "The Pan-STARRS Moving Object Processing System."

- **Tonry, J. L., et al. (2018).** "ATLAS: A High-Cadence All-Sky Survey System."

- **Ivezić, Ž., et al. (2019).** "LSST: From Science Drivers to Reference Design and Anticipated Data Products." *ApJ* 873, 111.

### Background — Bayesian methods

- **Gelman, A., et al. (2013).** *Bayesian Data Analysis, 3rd ed.* CRC Press.

- **Hoffman, M. D., Gelman, A. (2014).** "The No-U-Turn Sampler." *JMLR* 15(47).

- **Phan, D., Pradhan, N., Jankowiak, M. (2019).** "Composable Effects for Flexible and Accelerated Probabilistic Programming in NumPyro." *arXiv:1912.11554*.

### Background — calibration & uncertainty

- **Guo, C., et al. (2017).** "On Calibration of Modern Neural Networks." *ICML.*

- **Dawid, A. P. (1982).** "The Well-Calibrated Bayesian." *JASA* 77(379).

### Background — planetary defense policy

- **NASA OIG (2025).** "NASA's Efforts to Identify Near-Earth Objects and Mitigate Hazards." (Referenced in context; actual OIG report to be cited when available.)

- **National Research Council (2010).** *Defending Planet Earth: Near-Earth Object Surveys and Hazard Mitigation Strategies.*

---

## Data sources (URL-based references)

| Source | Canonical URL |
|--------|---------------|
| MPC NEOCP | https://minorplanetcenter.net/iau/NEO/toconfirm_tabular.html |
| MPC MPCORB | https://minorplanetcenter.net/iau/MPCORB.html |
| MPC Pointings | https://minorplanetcenter.net/iau/ECS/MPCAT-OBS/ |
| JPL SBDB | https://ssd.jpl.nasa.gov/tools/sbdb_query.html |
| JPL CAD | https://ssd-api.jpl.nasa.gov/doc/cad.html |
| JPL Scout | https://ssd-api.jpl.nasa.gov/doc/scout.html |
| JPL Sentry | https://ssd-api.jpl.nasa.gov/doc/sentry.html |
| JPL Fireball | https://ssd-api.jpl.nasa.gov/doc/fireball.html |
| NEOWISE PDS | https://sbn.psi.edu/pds/resource/neowisediam.html |
| NASA DONKI | https://api.nasa.gov/DONKI |
| NOAA SWPC | https://services.swpc.noaa.gov/ |

---

## Software tools

- **Astropy Collaboration (2022).** "The Astropy Project: Sustaining and Growing a Community-oriented Open-Source Project and the Latest Major Release (v5.0) of the Core Package." *ApJ.*

- **McKinney, W. (2010).** "Data Structures for Statistical Computing in Python." *Proceedings of the 9th Python in Science Conference.*

- **Vink, R., et al. (2024).** Polars (Python library) — https://pola.rs

- **Bradbury, J., Frostig, R., Hawkins, P., et al. (2018).** JAX: Composable transformations of Python+NumPy programs.

- **Górski, K. M., et al. (2005).** "HEALPix: A Framework for High-Resolution Discretization and Fast Analysis of Data Distributed on the Sphere." *ApJ* 622, 759.

---

## Standards and specifications

- **RFC 2119.** "Key words for use in RFCs to Indicate Requirement Levels." https://www.rfc-editor.org/rfc/rfc2119

- **RFC 8174.** "Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words." https://www.rfc-editor.org/rfc/rfc8174

- **C4 Model.** Simon Brown. https://c4model.com/

- **ISO 8601.** Date and time format.

- **PDS4.** NASA Planetary Data System archive standard.

---

## Updating this document

Add a reference when:
- First cited in any project doc
- Used as basis for a design decision
- Benchmarked against

Remove only if no remaining reference in docs/code.

---

## Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial references compiled |
