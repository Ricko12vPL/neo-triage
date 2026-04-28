# Glossary: neo-triage

Domain terminology for astronomy, planetary defense, and relevant methods. Terms sorted alphabetically.

---

## A

**Absolute magnitude (H)** — Intrinsic brightness measure for solar system bodies; the apparent magnitude an object would have at 1 AU from both Sun and observer at zero phase angle. Lower H = larger/brighter object.

**Airmass** — Relative path length of atmosphere through which a celestial object is observed. Airmass = 1 at zenith; increases toward horizon. Most telescopes require airmass < 2.5 for useful observations.

**AMOR** — NEO orbit class with perihelion 1.017 < q < 1.3 AU (crosses Mars, approaches but doesn't cross Earth).

**APOLLO** — NEO orbit class with a > 1 AU and perihelion q < 1.017 AU (Earth-crossing, larger orbit than Earth).

**Apparent magnitude (V, g, r, etc.)** — Brightness as seen from Earth. Letters indicate filter. Higher number = fainter.

**arcsec** — Arc second. 1/3600 of a degree. Astronomical angular measurement unit.

**Astrometry** — Precise measurement of positions and motions of celestial objects.

**ATEN** — NEO orbit class with a < 1 AU and aphelion Q > 0.983 AU.

**ATIRA** — NEO orbit class with orbits entirely inside Earth's (Q < 0.983 AU). Rare and hard to find.

**ATLAS** — Asteroid Terrestrial-impact Last Alert System. NASA-funded survey optimized for detecting near-Earth objects on impact trajectories.

**AU** — Astronomical unit. ~149.6 million km. Earth-Sun mean distance.

## B

**Bolide** — Exceptionally bright meteor. Often detected by CNEOS fireball database.

## C

**CAD** — Close Approach Data. JPL's database of close approaches of small bodies to planets/Moon.

**CME (Coronal Mass Ejection)** — Release of plasma and magnetic field from the Sun. Tracked in NASA DONKI.

**CMOS / CCD** — Electronic imaging detectors used in modern astronomical cameras.

**CNEOS** — Center for Near-Earth Object Studies. NASA JPL's office for characterizing NEOs.

**Condition code** — MPC's 0-9 integer measure of orbit uncertainty. 0 = well determined; 9 = poorly determined.

**CPCV (Combinatorially Purged Cross-Validation)** — A rigorous cross-validation scheme for financial (and general) ML that avoids information leakage from overlapping periods. Referenced in this project's methodological framing.

**CSS** — Catalina Sky Survey. Arizona-based NEO survey, one of the most productive.

## D

**Declination (Dec)** — Celestial latitude (degrees, -90 to +90). Part of standard J2000 coordinates.

**digest2** — MPC's algorithmic scorer for tracklets, producing 30 probability scores across orbital classes. Primary filter for NEOCP posting decisions.

**Disposition** — Final classification of a NEOCP candidate: NEO, MBA, comet, artifact, unconfirmed.

**DONKI** — Database of Notifications, Knowledge, Information. NASA's space weather database.

## E

**ECE (Expected Calibration Error)** — Metric measuring how well predicted probabilities match actual frequencies. ECE = 0 means perfect calibration.

**Ecliptic** — Plane of Earth's orbit; reference plane for solar system measurements.

**Elongation (solar)** — Angular distance of an object from the Sun as seen from Earth. Low elongation = object near Sun, harder to observe.

**Ephemeris** — Tabulated predicted positions of a celestial body over time.

**ESA** — European Space Agency.

**ESA NEOCC** — ESA's Near-Earth Object Coordination Centre.

## F

**F10.7 flux** — Solar radio flux at 10.7 cm wavelength; proxy for solar activity.

**FOV (Field of View)** — Angular area a telescope images in a single exposure.

## G

**GBM / LightGBM / XGBoost** — Gradient Boosted Machines. ML baselines used in this project.

**GST (Geomagnetic Storm)** — Disturbance in Earth's magnetosphere.

## H

**HEALPix** — Hierarchical Equal Area isoLatitude Pixelation. IAU-standard scheme for tessellating the sphere. We use NSIDE=64 (~1 deg² per pixel).

## I

**IAU** — International Astronomical Union.

**IEO** — See ATIRA.

**ILP (Integer Linear Programming)** — Mathematical optimization where variables are integers. Used in our allocation optimizer.

**Impactor** — A NEO on a collision course with Earth.

## J

**J2000** — Standard astronomical coordinate epoch (noon UT on 2000-01-01).

**JPL** — NASA's Jet Propulsion Laboratory. Operates several of our data sources.

**Julian Date (JD)** — Continuous count of days since noon UT on January 1, 4713 BC. Used for time arithmetic without calendar complexity.

## K

**Kp index** — Scale 0-9 of geomagnetic activity.

**Keplerian elements** — Six parameters (a, e, i, Ω, ω, M) defining an orbit.

## L

**LCO** — Las Cumbres Observatory. Global network of robotic telescopes used for follow-up.

**Lightcurve** — Brightness of an object vs. time. Can reveal rotation, shape.

**Limiting magnitude** — Faintest detectable magnitude for a given exposure.

**LSST** — Legacy Survey of Space and Time. The 10-year flagship survey of Rubin Observatory.

**Lunation** — Moon's phase cycle. 0 = new moon, 0.5 = full moon.

## M

**MAP estimate** — Maximum A Posteriori. The mode of the posterior distribution.

**MBA** — Main Belt Asteroid. Objects between Mars and Jupiter (2 < a < 3.3 AU).

**MCMC** — Markov Chain Monte Carlo. Algorithmic family for sampling posterior distributions.

**MOID** — Minimum Orbit Intersection Distance. Closest approach between two orbits.

**MPC** — Minor Planet Center. Global clearinghouse for small-body observations; operates NEOCP.

**MPCORB** — MPC's orbital database covering all known minor planets.

**MPEC** — Minor Planet Electronic Circulars. Publication channel for MPC announcements.

## N

**NEO (Near-Earth Object)** — Small solar system body with perihelion q < 1.3 AU. Asteroid or comet.

**NEOCP** — NEO Confirmation Page. MPC's real-time list of candidate NEOs awaiting follow-up.

**NEOMOD3** — Current model of NEO population (Nesvorný et al. 2024). Used as prior.

**NEO Surveyor** — Upcoming NASA space-based IR NEO survey (~2028+ launch).

**NEOWISE** — Reactivation of the WISE (Wide-field Infrared Survey Explorer) mission for NEO detection (2013-2024). Provides diameter and albedo estimates.

**NEOfixer** — CSS-operated tool producing per-station follow-up priorities.

**NUTS** — No-U-Turn Sampler. Efficient MCMC method; used in numpyro.

## O

**obs80** — MPC's 80-column fixed-width format for astrometric observations.

**Occultation** — When an object passes in front of a star, revealing precise shape.

**Opposition** — When an object is on the opposite side of Earth from the Sun; generally the best time to observe.

## P

**Palermo Scale** — Logarithmic scale of potential impact hazard (hazard vs. expected background).

**Pan-STARRS** — Panoramic Survey Telescope and Rapid Response System. Hawaii-based survey.

**PBO** — Probability of Backtest Overfitting (López de Prado). Referenced in project methodology framing.

**PDS** — NASA's Planetary Data System.

**Perihelion** — Closest approach of an orbit to the Sun.

**PHA** — Potentially Hazardous Asteroid. NEO with MOID < 0.05 AU and H < 22 (roughly, diameter > 140 m).

**Plane-of-sky uncertainty** — Positional uncertainty on the celestial sphere, often reported in arcmin.

## R

**Rate of motion** — Speed at which an object appears to move across the sky (arcsec/min typical). NEOs are generally faster-moving than MBAs.

**Right Ascension (RA)** — Celestial longitude (hours/degrees, 0-24h or 0-360°). Part of J2000 coordinates.

**RMS** — Root Mean Square. Measure of residual scatter.

**Rubin Observatory (Vera C. Rubin)** — Chile-based 8.4m telescope with 3.2 gigapixel camera. Operates LSST.

## S

**SBDB** — Small-Body DataBase. JPL's catalog and API.

**Scout** — JPL's real-time orbital analysis system for NEOCP candidates.

**Sentry** — JPL's table of known NEOs with nonzero impact probability.

**SPK-ID** — JPL's integer identifier for solar system objects.

**Survey** — A telescope program optimized for wide-field discovery (rather than targeted follow-up).

## T

**Torino Scale** — 0-10 integer scale of impact hazard for public communication. 0 = no hazard; 10 = certain global catastrophe.

**Tracklet** — A series of observations of a moving object taken within one observing night.

**trksub** — MPC's tracklet submitter designation. First-observer provides; becomes temporary key for candidate.

## U

**UTC** — Coordinated Universal Time. Standard time reference for astronomy.

## V

**V magnitude** — Apparent magnitude in Johnson V band (visual ~550 nm). Standard brightness measure.

**Vereš et al. 2025** — Recent paper (arXiv:2505.11910) providing ML baselines for NEOCP filtering.

## W

**Wagg et al. 2024** — Paper (arXiv:2408.12517) quantifying LSST's impact on NEOCP follow-up demand.

## X

**X-class flare** — Strongest category of solar flare. Can cause radio blackouts and ionospheric disturbances.

## Z

**Zenith** — Point directly overhead.
