# Verbatim quotes

Each quote is copied from the arXiv PDF (converted with pdftotext), from the arXiv API abstract, or from the INSPIRE abstract field, as stated. Text extraction flattens superscripts: "10−6" in a quote means 10^−6, "104 CPU-hours" means 10^4, "106 core hours" means 10^6. "[...]" marks my omissions. Section pointers are approximate (the text files have no page numbers in all cases).

## Abrahams and Evans

**Q1.** Abrahams, Evans 1993, abstract (INSPIRE record 362163, abstract source APS; https://inspirehep.net/literature/362163):
> "We report a second example of critical behavior in gravitational collapse. Collapse of axisymmetric gravitational wave packets is computed numerically for a one-parameter family of initial data. A black hole first appears along the sequence at a critical parameter value p*. As with spherical scalar-field collapse, a power law is found to relate black-hole mass (the order parameter) and critical separation: MBH∝‖p-p*‖β. The critical exponent is β≃0.37, remarkably close to that observed by Choptuik. Near-critical evolutions produce echoes from the strong-field region which appear to exhibit scaling."

**Q2.** Abrahams, Evans 1994, abstract (INSPIRE record 378583, abstract source APS; https://inspirehep.net/literature/378583):
> "Evidence of universality is observed in the critical behavior of axisymmetric vacuum gravitational collapse. The threshold of black hole formation in the future development of time-antisymmetric initial data is found numerically and compared to previous results based on ingoing pulses of gravitational waves. The power-law behavior of the black hole mass is again found near the critical point and the critical exponent value β≃0.36 is consistent with our previous determination despite stark differences in the two sets of initial data. Similar evidence of universality is exhibited by the scaling factor Δ of the echoes in the gravitational field produced in the central region of collapse."

**Q3.** Baumgarte et al. 2023 (PRL), introduction (https://arxiv.org/abs/2305.17171):
> "Fine-tuning two families of initial data to the onset of collapse, they reported a scaling exponent γ ≃ 0.36 and echos in the gravitational field, “lending support to the contention” that there exists a unique, DSS critical solution [7]."

**Q4.** Gundlach, Hilditch, Martín-García 2025, Sec. V.D (https://arxiv.org/abs/2507.07636):
> "They considered one family of Teukolsky wave initial data consisting of a mostly incoming pulse with pure l = 2 angular dependence. Limited numerical resolution allowed for tuning to find black holes with masses only down to 0.2 of the ADM mass. Even this far from the threshold, they found power-law scaling of the black hole mass, with exponent γ ≃ 0.36. The black hole mass was determined from the apparent horizon surface area, and the frequencies of the lowest quasi-normal modes of the black hole. They found tentative evidence for scale echoing in the time evolution, with ∆ ≃ 0.6, with about three echos seen. In a subsequent paper [279], some evidence for universality of the critical solution, echoing period and critical exponent was given in the evolution of a second family of Teukolsky wave initial data. In this family, black hole masses down to 0.06 of the ADM mass were achieved. The bounds on p∗ of these two papers correspond to fine-tuning to |p − p∗ | ∼ 10−4 and 10−5 , respectively."

## Sorkin 2011

**Q5.** Abstract (arXiv API; https://arxiv.org/abs/1008.3319):
> "In this regime the maximal value of the invariant exhibits a power-law scaling with the approximate exponent 0.38, as a function of a parametric distance from the threshold. In addition, the variation of the curvature in the critical limit is accompanied by increasing amount of echos, with nearly equal temporal and spatial periods. The scaling and the echoing patterns, and the corresponding constants, are independent of the initial data and coordinate choices."

**Q6.** Full text, introduction and results (https://arxiv.org/abs/1008.3319):
> "a curvature invariant with dimensions of length follows a powerlaw with the exponent, β = 0.385 ± 0.015, similar to that found by Abrahams and Evans in supercritical case. [...] Our current resolution allows observation of up to three echos around the time instant where curvature is maximal."

> "Besides, we found that in supercritical evolutions of the same data an apparent horizon forms, engulfing the ring-shaped locus of the maximal curvature."

> "In this case we use two or four refinement levels, and the base mesh with the resolution of h = 1/128."

Review's verdict (https://arxiv.org/abs/2507.07636, Sec. V.D): "Sorkin [287] presented an axisymmetric generalised harmonic code and used it to tune Brill wave initial data to the threshold of collapse in [288], but obtained results incompatible with earlier and subsequent work."

## Hilditch et al. 2013

**Q7.** Abstract (arXiv API; https://arxiv.org/abs/1309.5008):
> "We find that Brill data fail to produce long-term evolutions for common choices of coordinates and parameters, unless the initial amplitude is small, while Teukolsky wave initial data lead to stable evolutions, at least for amplitudes sufficiently far from criticality."

Full text:
> "At late times of the evolution, a gauge pulse is traveling in and gets blue-shifted. At the interface between the collapsed lapse and the gauge pulse, a coordinate singularity appears. This leads to a failure of the simulation."

## Hilditch, Weyhausen, Brügmann 2017

**Q8.** Abstract (arXiv API; https://arxiv.org/abs/1706.01829):
> "We are able to tune the strength parameter to an interval of range $1-A_\star/A\simeq10^{-6}$ around the onset of apparent horizon formation. In this regime we find that large spikes appear in the Kretschmann scalar on the symmetry axis but away from the origin. From the supercritical side disjoint apparent horizons form around these spikes. On the subcritical side, down to this range, evidence of power-law scaling of the Kretschmann scalar is not conclusive, but the data can be fitted as a power-law with periodic wiggle."

**Q9.** Full text, Sec. on the bisection set-up:
> "The parameters of our base grid (G0 in Tab. I) result in a total of 1105 subpatches in cartoon mode. Spreading this over the maximum number of cores possible on SuperMUC (i.e. one subpatch per core), the code computes at around 3 time units per hour at the lowest resolution."

> "Grids G1, G2 and G3 consist of 2560, 4608 and 16200 subpatches, respectively."

**Q10.** Full text, "Disjoint apparent horizons":
> "Starting with the third sweep, ∆A = (0.1)3 , we find in supercritical data two disjoint apparent horizons, centered roughly around the position of the second large feature growing on the axis at ±zpeak . [...] In other words, close to the critical point these initial data produce what seem to be axisymmetric binary black hole spacetimes! Obviously in the case of gravitational waves spherical decay is impossible, so this bifurcation is perhaps the generic near-critical behavior."

**Q11.** Full text:
> "Within the lifetime of our simulations we do not find a common horizon surrounding the disjoint MOTS. But the lifetime of the simulations after horizon formation is short, so this to be anticipated."

> "The power-law exponent, at least, appears consistent with the value of Abrahams and Evans [6], but our tentative value of ∆ ∼ 3 is very different from theirs ∆ ≃ 0.6. [...] Since we only see one period of the wiggle however, we must warn against premature jubilation."

## Ledvinka and Khirnov 2021

**Q12.** Abstract (arXiv API; https://arxiv.org/abs/2102.09579):
> "We find that near-critical spacetimes exhibit behavior similar to the collapse of scalar field: For different families of initial data, we observe universal "echoes" in the form of irregularly repeating approximate scaled copies of the same piece of spacetime."

**Q13.** Full text, Results, "Critical amplitudes":
> "The limiting factor in near-critical simulations is the sufficient resolution of the QMS solver, without which the coordinate singularities known from Ref. [10] appear. Importantly, it turned out that some ID families are less prone to those pathologies than others and so require less computational effort. Among several attempts, the initial data (3) appeared to be least demanding. We concentrated the available resources (∼ 104 CPU-hours per run) here and obtained five echoes and ATA+∗ = 1.3008079±4 . For negative values of the parameter, we get ATA−∗ = −1.22434±5 . The Brill initial data (1) defied our bisection attempts most, and we got an interval ABrill+∗ = 4.697±1 compatible with the much better result A∗Brill+ = 4.6966953±78 in Ref. [12]. With negative A and less effort, we found ABrill−∗ = −3.509106±5 ."
(Sub- and superscripts re-attached by me from the flattened text; "±4" etc. are uncertainties in the last digit.)

**Q14.** Full text, "Scaling":
> "Each ID family can be approximated by a power law, with the critical exponent estimates γTA+ = 0.35±3 , γTA− = 0.37±8 , and γBrill− = 0.19±3 . According to Ref. [12], γBrill+ = 0.37. In our fits, we excluded data points corresponding to the first echo so that a direct influence of the initial data form is suppressed. A similar approach applied to the results of Ref. [12] seems to yield γBrill+ > 0.5. These differences in the exponent γ appear to be significant, but we cannot decide if the slopes in Fig. 1 really settle towards a specific value for a given family or whether they continue fluctuating significantly with further echoes appearing without apparent order."

**Q15.** Full text, horizons:
> "We categorize the ID as supercritical if we find an apparent horizon (AH). Because some AHs grow rapidly at first, and it is impractical to store all the data for postprocessing, we determine the initial AH mass MAH with a considerable “sampling” error. We estimate it to be 20% for −9.5 < A < −2, where A ≡ log |A − A∗ |. In this interval µ ≡ log(MAH /σ) satisfies µTA+ = −0.44 + 0.17A ± 0.15, µTA− = 0.07 + 0.21A ± 0.13, and µBrill− = −0.49 + 0.17A ± 0.10. For ID (1) with A > 0 we get γ ≈ 0.16 for −6 < A < −1. Below these intervals, we observe bifurcated horizons: For ID (1) with ABrill+ = 4.698, in agreement with Ref. [12], we find a pair of AHs, each with MAH = 0.10σ. In addition, for ID (3) with ATA+ = 1.3008012 we get a pair with MAH = 0.037σ."

**Q16.** Full text, self-similarity:
> "we obtain ∆(ζ)TA+ = {0.68, 0.98, 1.02±2 , 1.2±3 }, ∆(ζ)Brill− = {0.38, 0.68±1 , 0.5±1 }, and ∆(ζ)TA− = {0.55, 0.96±4 } for five, four, and three echoes seen for respective ID in Fig. 1. For the time-scales, we get ∆(τ)TA+ = {−0.1, 0.4, 2.1±1 }, ∆(τ)Brill− = {0.3, 1.1±1 } and ∆(τ)TA− = {0.1}. Although these numbers seem incompatible with DSS behavior, it is remarkable that while ζ spans the ratio > 400, using the quantity (τ∗ − τ )2 ζ devised on selfsimilarity arguments, this ratio reduces to a factor ∼ 3."

> "despite following Ref. [5] to the best of our ability, we were not able to reproduce their data exactly (as is clear, e.g., from very different critical amplitudes), and so we use it merely as inspiration"

## Suárez Fernández et al. 2022

**Q17.** Full text (https://arxiv.org/abs/2205.04379), introduction and discussion:
> "For example in [30] approximately 106 core hours were used for a single family. Besides that, it was found that near the threshold, spacetimes simply could not be classified as the evolution would fail before an AH could be found."

> "Earlier work [30] on gravitational wave collapse with bamps was severely hampered by the rapidly increasing computational cost near the threshold. With an allocation of around 10 million core hours, in that study we were able to tune just a single family to the threshold of collapse."

**Q18.** Abstract (arXiv API) and full text:
> "Our key results are first, that close to the threshold of collapse the global peak in the curvature appears on the symmetry axis but away from the origin, indicating that in the limit they will collapse around disjoint centers. This is confirmed in three of the six families by explicitly finding apparent horizons around these large curvature peaks. Second, we find evidence neither for strict discrete-self-similarity nor for universal power-law scaling of curvature quantities."

> "The results of our bisection search are summarized in Table I, where we state the highest subcritical and lowest supercritical amplitudes that we were able to classify before ahloc3d failed to find apparent horizons in near threshold simulations."

Table I of that paper (Asub, Asup): prolate A>0, ρ0 = 0: 4.69667, 4.69680; ρ0 = 4: 0.09795, 0.09870; ρ0 = 5: 0.0641, 0.0645; oblate A<0, ρ0 = 0: −3.50909, −3.50930; ρ0 = 4: −0.07546, −0.07570; ρ0 = 5: −0.04878, −0.04900.

## Baumgarte, Gundlach, Hilditch 2023 (PRD 107, 084012)

**Q19.** Full text (https://arxiv.org/abs/2303.05530), Sec. III A:
> "All simulations shown in this section were performed with Nr = 384 (non-uniform) radial gridpoints that, initially, extend to the outer boundary at rout init = 64. We allow regridding during these evolutions with a maximum ten-fold increase of resolution, in which case rout final = 6.4. We also use Nθ = 96 uniform, azimuthal angular grid points, covering one hemisphere."

> "Fine-tuning the amplitude A to the onset of blackhole formation we bracket the critical amplitude A∗ to approximately 0.00495634 < A∗ < 0.00495637. While our computational methods and resources limit us to a more modest fine-tuning than some other recent studies of critical collapse of gravitational waves (see [22, 23]), it did allow us to observe several properties of critical Teukolsky waves"

> (l = 4) "we use Nθ = 128 angular grid points for these simulations, but reduce the number of radial grid points to Nr = 256 in order to shorten the runtime of the simulations."

> (l = 4) "bracket the threshold amplitude to approximately 4.251 × 10−4 < A∗ < 4.252 × 10−4 ."

**Q20.** Full text:
> "we see that the data are reasonably well fitted by γ = 0.25. This value is slightly smaller than those found by [22], who estimate γ = 0.33 for their (positive-amplitude) Teukolsky data, and A&E, who report γ ≃ 0.36, but the initial data of both [22] and A&E are also different from ours in that they are not time-symmetric."

**Q21.** Full text, summary:
> "For both quadrupolar and hexadecapolar waves we find that the threshold solutions are consistent with featuring an approximate DSS with an accumulation event at the center. For the quadrupolar data the period of this DSS is approximately ∆ ≃ 0.5, which is consistent with the value reported by [10], while for hexadecapolar data the period is significantly shorter, ∆ ≃ 0.1."

> "Here, we cannot distinguish ∆ ≃ 0.1 from a periodicity in τ with certainty. We are confident, however, that ∆ ≃ 0.5 is not a good fit to the l = 4 threshold solution."

## Baumgarte et al. 2023 (PRL 131, 181401)

**Q22.** Abstract (arXiv API; https://arxiv.org/abs/2305.17171):
> "For vacuum gravitational waves, however, these critical phenomena have been elusive. We present, for the first time, excellent agreement among three independent numerical simulations of this collapse. Surprisingly, we find no universality, and observe approximate self-similarity for some families of initial data but not for others."

**Q23.** Full text:
> "For A < 0 data, which result in oblate geometries [12], we adopt A∗ = −3.509144 for the prague code, A∗ = −3.509091 for bamps, and A∗ = −3.5088 for sphGR in Fig. 1 and find very good agreement, demonstrating that all three codes predict very similar values for the critical amplitude A∗ ≃ −3.509. The resulting curves do display a wiggle about an approximate powerlaw, but without clear periodicity, suggesting that the threshold solution does not tend to exact DSS at least at our level of fine-tuning."

> "In Fig. 1, the choice A∗ = 4.696695 for all three codes (consistent with [17]) again results in very good agreement. It is difficult to identify a power-law or a periodic wiggle, however"

**Q24.** Full text:
> "From Fig. 2 we crudely estimate the period to be ∆ ≃ 0.6, which is similar to the values reported by AE (∆ ≃ 0.5 − 0.6, see their Table I) and [19] (∆ ≃ 0.53 for quadrupolar waves)."

> "The two centers, one above and one below the center on the symmetry axis, are identified both by extrema of the Kretschmann curvature scalar [...] and by the formation of two separate apparent horizons."

**Q25.** Full text, conclusions:
> "Most importantly, there is no single, universal critical solution for the collapse of gravitational waves. Rather, different families appear to lead to different threshold solutions with different scaling exponents and different locations of the accumulation point. For some families, the threshold solution appears to approach an approximately DSS spacetime with a single accumulation point. The fact that our three codes agree quantitatively on the deviations from exact DSS, in particular the lack of clear periodicity, suggests that these are real, rather than numerical artifacts. We cannot rule out, of course, that these threshold solutions approach exact DSS with better fine-tuning. Conversely, in other families of initial data there is no evidence for DSS at the level of fine-tuning available to us. It remains to be explored whether the complicated behavior we have begun to resolve numerically can be explained by multiple DSS solutions with one or more unstable modes, or whether vacuum collapse requires a more fundamental departure from our understanding of critical collapse in spherical symmetry."

## Rostworowski 2025

**Q26.** Abstract (arXiv API; https://arxiv.org/abs/2503.17549):
> "Validating the results of [A.M. Abrahams and C.R. Evans, Phys. Rev. Lett. 70, 2980] poses a numerical challenge and has been inspiring a lot of research. We join these efforts and present our first steps to achieve this goal: we discuss a formulation of Einstein equations for a vacuum axisymmetric spacetime with vanishing twist in spherical-polar coordinates, its linearised approximation, and identify some problems in achieving numerically stable evolution at the threshold of a black hole formation."

Review on it (https://arxiv.org/abs/2507.07636): "He also suggests a resolution of the difficulty in recreating the initial data of [278] reported in [293, 294], through a different interpretation of the notation of [278]."

## Review 2025

**Q27.** Gundlach, Hilditch, Martín-García, Sec. V.D (https://arxiv.org/abs/2507.07636):
> "In summary, although there is room for improvement in the degree of tuning, all the evidence presently suggests that power-law scaling (with a wiggle) is manifest for individual families, but the critical exponent and echoing period are not universal across families. This suggests that there is no universal threshold axisymmetric vacuum solution. Threshold solutions may or may not exhibit approximate DSS. Even if they do not, however, local curvature features do repeat, albeit irregularly."

> "The best degree of tuning for Brill wave initial data was around 10−1 in the studies discussed to this point."

> (on Hilditch et al. 2017) "In their best-tuned supercritical data they found black holes with 0.05 of the ADM mass at the instant of formation. Their bisection search was ultimately hampered by an inability to classify spacetimes very close to the threshold."

> (scalar field, Sec. V.A.1) "This may be because of the level of finetuning achieved: p − p∗ ∼ 10−15 in Choptuik et al. [261] and Gundlach et al. [20], 10−12 in Baumgarte [47], 10−10 in Marouda et al. [262] and 10−6 in Deppe et al. [263]."

## Baumgarte, Gundlach, Hilditch 2026 (Nakamura waves)

**Q28.** Abstract (arXiv API; https://arxiv.org/abs/2606.27431) and introduction:
> "We are able to fine-tune these data to the onset of black hole formation slightly better than in our previous simulations, allowing us to observe and examine one more echo in the approximately self-similar threshold solution. Our findings are consistent with earlier studies: while we find threshold solutions that are approximately discretely self-similar, the self-similarity is not exact, and we find no evidence for a unique critical solution."

> "One problem has been that many modern numerical relativity simulations adopt 1+log slicing (see [23]). As pointed out in [24–26], this slicing condition can develop coordinate shocks. While this does not appear to happen in simulations of black holes and neutron stars, for which 1+log slicing has been extremely successful, such shocks do form in simulations of vacuum gravitational waves (see, e.g., [22, 27]). Rather than using 1+log slicing, recent successful simulations of vacuum critical collapse have employed a quasi-maximal slicing condition ([28], see [29]), a choice of gauge-source functions in the context of the generalized harmonic formulation (see [30]), or the shock-avoiding slicing condition suggested by Alcubierre ([31], see [27])."

> "at least at the current level of fine-tuning, there is no evidence for a unique critical solution (with a corresponding unique critical exponent), nor do the threshold solutions for any of the families studied so far display an exact self-similarity."

**Q29.** Full text, numerics and results:
> "eighth-order spatial finite differencing together with a fourth-order Runge-Kutta time integration. The current version also employs openMP, which allowed us to adopt a higher radial grid resolution (see below) and to finetune the Nakamura waves of Sect. II B to slightly better precision than for our simulations of Teukolsky waves in [27]."

> "our results for the Teukolsky waves were obtained with the parameters listed in [27], i.e. s = 4.0, Nr = 384, rmax init = 64 and rmax final = 6.4, Nθ = 96. For the simulations of the Nakamura waves of Section II B we used the same values of s = 4.0 and Nθ = 96, but chose Nr = 640, rmax init = 60, and rmax final = 4." (sub/superscripts re-attached by me; the flattened text reads "= 6.4 and = 32, rmax i.e. s = 4.0, Nr = 384, rmax Nθ = 96 [...] = 4. = 60, and rmax Nθ = 96, but chose Nr = 640, rmax" — the assignment of 64 vs "32" for the Teukolsky initial outer radius is ambiguous in the extraction; the 2023 paper says 64.)

> "We focus on subcritical evolutions and therefore do not search for apparent horizons."

> "At late times, numerical error starts to dominate our diagnostics, which limits our ability to fine-tune to about six digits."

> "It is difficult to determine an accurate critical exponent from the data in Figs. 3 and 4, but the scaling appears to be roughly consistent with γ ≃ 0.25, as indicated by the dashed line, for both IMAX and (Iint )MAX."

Table I of that paper (family, A∗, τ∗, ∆): Teukolsky 0.00495634, 4.35, 0.67-0.73; Nakamura A 4.90186, 7.4, 0.5-0.85; Nakamura B 0.776404, 5.3, 0.52-0.88.

> "We also find that the departures from an exact DSS threshold solution appear to be larger for the two families of Nakamura waves than for the quadrupolar Teukolsk[y]"

## Pretorius and East 2018

**Q30.** Abstract (arXiv API; https://arxiv.org/abs/1807.11562):
> "The pure vacuum problem requires singular, Aichelburg-Sexl type sources to achieve finite energy solutions, which are problematic to treat both mathematically and numerically. Instead then, we use null (massless) particles to source non-trivial geometry within the initial wave fronts. [...] present a first result on the formation of black holes in the head-on collision of axisymmetric distributions of null particles. Regarding the last-named, initial conditions are chosen so that a black hole forms promptly, with essentially no matter escaping the collision. [...] a black hole is formed containing most of the energy of the spacetime, with the remaining $15\pm1\%$ of the initial energy radiated away as gravitational waves."

**Q31.** Full text, Sec. I.A:
> "A further set of questions relates to the threshold of black hole formation. In particular, if critical phenomena [61] is present, and if so, when tuning to threshold, which critical solution is revealed: that of the underlying matter source, or of vacuum gravity."

**Q32.** Full text, conclusions:
> "A second issue is that earlier studies (in particular [50]), and preliminary investigations with this code, show the gauge conditions (i.e. source function evolution equations) that work well for prompt black hole formation are not adequate for slightly weaker interactions where the spacetime is highly dynamical but does not immediately (or will not ever) form horizons. What typically happens with the current gauges is a coordinate singularity forms. This is also a problem that has plagued attempts to study vacuum critical collapse (see e.g. [81]), and if the critical solution is universal it would not be surprising if a single class of novel gauge condition could solve the coordinate issues for both these applications."

**Q33.** Full text, numerics:
> "the coarsest level of the AMR hierarchy covers the entire domain x ∈ [−250M, 250M ], y ∈ [0, 250M ] with cell widths of size 1.5625M , and has up to seven levels of 2:1 refinement, giving a minimum possible cell width of (1.5625/128)M . The hierarchy is dynamically generated via truncation error estimates. We evolve until t = 175M"

> "for collisions between material objects, black holes do form above a threshold roughly in line with hoop-conjecture arguments [52], and in all cases the gravitational wave energy emission in head-on collisions, extrapolated to infinite boosts, agrees with perturbative calculations of that produced in the collision of two AS waves [53] (the last-named finding ∼ 16% of the initial mass of the spacetime being radiated)."

## Adhikari et al. 2026

**Q34.** Abstract (arXiv API; https://arxiv.org/abs/2607.10843):
> "The threshold of black hole formation in axisymmetric vacuum gravity is proving to be more complicated than had been anticipated but, following recent advances, a consensus between independent codes and methods is emerging. [...] We evolve, for the first time, time-asymmetric wave initial data within the bamps code. To the extent possible with current methods we compare apparent horizons and attempt to determine what causes difficulties in the classification of these strong-field and highly dynamical spacetimes. In all cases the results from the three codes agree very well."

**Q35.** Full text, introduction and Sec. III:
> "To give a sense of this, consider the fact that many spherical studies regularly arrive at a tuning within a one parameter family to double-precision accuracy, whereas here, even with the present state-of-the-art, we achieve at best seven decimal places and only for certain families."

> "In our bamps runs, we allow for up to 15 levels of hrefinement, though in practice arrive at most to 12 in the case shown. prague instead employs a nested fixed mesh approach, typically with around 11 levels of 2 : 1 refined grids, while sphGR periodically regrids its asymptotically logarithmic radial grid onto a smaller domain to increase resolution around the origin."

> "The code is parallelized with MPI and displays convincing strong scaling on at least several thousand cores."

> "Confidently classifying the above as our most tuned supercritical spacetime, and A = 1.3008077675 as the most tuned subcritical, constrains the critical threshold amplitude to within a margin of ∼ 1.525 × 10−7 . We fail to classify the spacetimes within this range successfully, as the simulations blow up at a certain point, but we fail to locate horizons."

> "For reasons of computational cost we employed just the bamps and prague codes for the latter."

**Q36.** Full text, Sec. III B:
> "Observe that for timeasymmetric data, γ is comparable to that found in [4] in the scaling of apparent horizon masses for similar data (and, presumably by coincidence, to Choptuik’s spherical critical exponent [1] of ∼ 0.37 for a massless scalar field). However, very much like examples in [58, 61] for the time-asymmetric waves we find that the fit is better split into two regions. [...] In common with the examples of [58, 61] is an approximate factor two between the exponents in the coarser and finer tuned regions. It remains to be seen if a compelling model can be given to explain this behavior."

Table II of that paper (bamps fits; data, range in −log10(A⋆ − A), fit type, γ, ∆): Brill, all, linear, 0.22 ± 0.01, –; Brill, > 2 (near), peaks, –, 0.67 ± 0.03; Brill, > 2 (near), double, 0.23 ± 0.00, 0.71 ± 0.02; TA, all, linear, 0.37 ± 0.01, –; TA, < 4.5 (far), linear, 0.26 ± 0.01, –; TA, ≥ 4.5 (near), linear, 0.51 ± 0.02, –; TA, ≥ 4.5 (near), peaks, –, 1.1 ± 0.04; TA, ≥ 4.5 (near), double, 0.51 ± 0.01, 1.32 ± 0.06.

**Q37.** Full text:
> "The different values found for each family in both the period and the exponent are direct evidence of a lack of universality at the vacuum threshold of collapse in axisymmetry up to the current level of tuning. The possibility of these slopes becoming universal closer to the threshold remains open, but we have no evidence for this at present."

**Q38.** Full text (gauge window):
> "There is a window of amplitudes of the initial data, however, in which, despite the spacetime being subcritical, the bamps calculation fails in this gauge. In particular, after the expected largest peak in the Kretschmann scalar, the data should ultimately disperse. Instead, shortly after they start to do so, a large, very sharp, probably divergent spike forms in the lapse function close to the position of the peak in the Kretschmann scalar. [...] Frustratingly, however, the adjustment itself fails closer to the threshold, so we cannot simply work with it over the entire range of amplitudes."

**Q39.** Full text (horizons):
> "In both the generalized harmonic and the quasimaximal foliations the data strongly support a trend towards smaller MAH that will vanish at the threshold. That said, masses are not monotonic functions of A − A⋆ . [...] As in earlier works we find that sufficiently close to the threshold of collapse the first horizons we find form in pairs as a result of reflection symmetry. [...] For instance, we find bifurcated horizons one bisection step earlier in the bamps data than the prague data, and rather different values (up to a factor of a few) in the horizon masses themselves. This is no contradiction because of the well-known foliation dependence of the apparent horizon, but highlights the difficulty of trying to look for power-law scaling in the initial horizon masses beyond spherical symmetry as we tune. In our best-tuned data we find that the around 2% of the ADM mass lies inside the black hole around the instant of formation."

Table III of that paper, selected rows (A; M_ADM; bamps t, M_AH, M_AH/M_ADM; prague t, M_AH, M_AH/M_ADM): 1.25; 0.6752; 3.9286, 0.2809, 0.4160; 11, 0.367, 0.5435 (single). 1.3008; 0.5889; 16.4500, 0.05289, 0.08981; 20, 0.0818, 0.1389. 1.300805; 0.5889; 16.7582, 0.01018, 0.01729; 20.25, 0.0381, 0.06470 (bifurcated). 1.3008075; 0.5889; 20.75, 0.0285, 0.04840; 17.5460, 0.01375, 0.02335. 1.300807615; 0.5889; 17.7112, 0.01235, 0.02097; prague –.

**Q40.** Full text, conclusions:
> "Returning to the subject of AHs, we emphatically learned that, due to the foliation dependence of apparent horizons, scaling properties in the vicinity of the threshold can be assessed more reliably for subcritical data than for supercritical data. One option would be to evolve supercritical data longer, until the spacetime has settled down into an equilibrium solution and the AH coincides with the event horizon. However, in addition to significant computer time, this would require gauge conditions better suited for the evolution of black holes than the ones that we employed in this study."

**Q41.** Full text:
> "Because of the differences discussed above, we do not plot the horizon masses obtained with the two codes together as a function of distance from the threshold."

**Q42.** Full text:
> "Generally speaking AHs are found in a neighborhood of the large features in the Kretschmann scalar and, somewhat disappointingly from the point of view of accuracy, we see that this happens after these features begin to explode without bound."

> "In practice, this step is subtle, and consequently failure to find a horizon is often the termination condition for the bisection."

**Q43.** Full text, conclusions:
> "In brief; to the extent that we can presently tune, numerical evidence suggests the existence of distinct solutions at the threshold of black hole formation. These may be associated nearby in solution space, via tuning, with (nonuniversal) oscillatory power-laws in curvature scalars. At the threshold itself, solutions may or may not exhibit approximate self-similarity."

> "While we have made good progress in this, it is still the case that non-vacuum studies, with or without spherical symmetry, tend to achieve better fine-tuning."

## Electrovacuum, scalar field, null coordinates

**Q44.** Reid, Choptuik 2023, abstract (INSPIRE abstract field, arXiv source; https://arxiv.org/abs/2308.03943):
> "It has been previously observed that families which bifurcate into two on-axis critical solutions exhibit distinct growth characteristics from those which collapse at the centre of symmetry. In contrast, our results indicate similar growth characteristics and periodicity across all families of initial data, including those examined in earlier works. More precisely, for all families investigated, we observe power-law scaling for the maximum of the electromagnetic field invariant ($\mathrm{max}|F_{\mu\nu}F^{\mu\nu}| \sim |p-p^{\star}|^{-2\gamma}$) with $\gamma \approx 0.149(9)$. We find evidence of approximate discrete self-similarity in near-critical time evolutions with a log-scale echoing period of $\Delta \approx 0.62(8)$ across all families of initial data."

**Q45.** Choptuik, Hirschmann, Liebling, Pretorius 2003, abstract (arXiv API; https://arxiv.org/abs/gr-qc/0305003):
> "We find threshold behavior that can be described by the spherically symmetric critical solution with axisymmetric perturbations. However, we see indications of a growing, non-spherical mode about the spherically symmetric critical solution. [...] This growth continues until a bifurcation occurs and two distinct regions form on the axis, each resembling the spherically symmetric self-similar solution."

Baumgarte 2018, abstract (arXiv API; https://arxiv.org/abs/1807.10342):
> "we also find that the critical exponent and echoing period appear to decrease with increasing departure from sphericity, and that, for sufficiently large departures from spherical symmetry, the deviations become unstable and grow, confirming earlier results by Choptuik et.al.. We find some evidence that these growing modes lead to a bifurcation [...] with two centers of collapse forming on the symmetry axis above and below the origin."

**Q46.** Gundlach, Baumgarte, Hilditch 2024 (null coordinates II), abstract (INSPIRE abstract field, arXiv source; https://arxiv.org/abs/2404.15839):
> "We find that the Choptuik solution governing scalar field critical collapse in spherical symmetry persists when fine-tuning moderately non-spherical initial data to the threshold of black hole formation. [...] Future work with larger deviations from spherical symmetry, and in particular vacuum collapse, will require a different choice of radial coordinate that allows the null generators to reconverge locally."

## Patiño, Cardoso, Rüter 2026

**Q47.** Full text, introduction (https://arxiv.org/abs/2607.15761):
> "The collapse of EM fields has been studied numerically in the context of critical collapse [20–22] for initial conditions that do not correspond to incoming radiation from infinity (since the initial data are set up at the focusing point directly)."

**Q48.** Full text:
> "Extrapolating from the linear regime, the hoop conjecture predicts that the critical amplitude would be A∗ ≃ 1.34."

> "Single Pulse. We find that for amplitudes above a critical threshold A∗ ≃ 0.5271, the evolution of the initial data leads to BH formation. This threshold is within a factor of three smaller than the expected value from linear extrapolation using the hoop con[jecture]."

**Q49.** Full text:
> "[...] until horizon formation, and its spatial location, increase, whereas the horizon mass decreases. This strongly suggests that a zero mass BH forms at the threshold. Thus, unlike generic arguments based on the hoop conjecture and plane waves would suggest, there is no indication of a mass gap, in line with the traditional picture of critical collapse [36]."

**Q50.** Abstract (arXiv API) and full text:
> "Depending on the amount of tuning, head-on collisions can form two horizonless states, two small black holes or one big black hole."

> "[Collis]ions with amplitudes substantially higher than the threshold result in a single BH at the center that covers both pulses. [...] As we approach the threshold, two distinct BHs form after the collision and initially move away from each other."

> "As we tune closer to the threshold of collapse, we find that the distance between apparent horizons increases, although with the current results we cannot conclude if it reaches a finite value or it increases without bound."

## Trapped surfaces and the S-matrix side

**Q51.** J. Li 2026, abstract (arXiv API; https://arxiv.org/abs/2610.26320):
> "We give a new rigorous construction of outer trapped surface formation in smooth vacuum spacetimes without symmetry assumptions. The outer trapped surface is produced by the collision of two transversely localized, nearly plane-fronted gravitational waves described by short pulse data."

**Q52.** Amati, Ciafaloni, Veneziano 2007, Sec. 3.2 (https://arxiv.org/abs/0712.1209):
> "An interesting case that can also be solved analytically but, unlike the previous one, contains a tunable parameter is that of the central collision of two homogeneous, finitesize beams of massless particles. [...] A particularly simple case is that of two circular homogeneous beams of radius Σ (area πΣ2 ), each one carrying a total amount E of energy, and undergoing a head-on collision. The problem is again axisymmetric and is characterized by the dimensionless parameter: [R/Σ = 4GE/Σ]"

> "At classical GR level, the problem of determining when a closed trapped surface (CTS) is produced by the collision led to the conclusion [6] that a CTS forms when the above ratio exceeds a critical value, for which an upper limit was established: [(R/Σ)_CTS < 1] (3.18)"

> "The result of such an analysis gives: (R/Σ)c ∼ 0.47 , (3.25) in line with the classical CTS-bound (3.18)."

**Q53.** Giddings, Rychkov 2004, abstract (arXiv API; https://arxiv.org/abs/hep-th/0409131):
> "We show that this problem is an artifact of the unphysical classical point-particle limit: for a particle described by a quantum wavepacket, or for a continuous matter distribution, trapped surfaces indeed form in a controlled regime."

**Q54.** Amati, Ciafaloni, Veneziano 2007, abstract (arXiv API) and Sec. 4–5:
> "By solving the semiclassical equations of a previously introduced effective-action approximation, we find that the perturbative expansion around the leading eikonal result diverges at a critical value $b = b_c = O(G\sqrt{s})$, signalling the onset of a new (black-hole related?) regime."

> "One finds [24] (b/R)c ≃ 1.6 ± 0.1 a number that matches well (even too well!) our analytic estimate: (b/R)c ≃ 2−1/2 33/4 ≃ 1.61. A more accurate numerical calculation that does not use azimuthal averaging appears to give [25] a slightly higher value, (b/R)c ≃ 2.38. All these results are compatible with the CTS lower bound given in [5], i.e. (b/R)c CTS > 0.80."

> "while tb has a square-root singularity at tb = tc , the action branch-cut is of type ∼ (b − bc )3/2"

**Q55.** Marchesini, Onofri 2008, abstract (arXiv API; https://arxiv.org/abs/0803.0250):
> "We then discuss the main features of our explicitly unitary S-matrix down to the Schwarzschild's radius R=2G s^(1/2), where it diverges at a critical value b ~ 2.22 R of the impact parameter. The nature of the singularity is studied with particular attention to the scaling behaviour of various observables at the transition."

PDF abstract of the same paper reads "it diverges at a critical value b ≃ 2.25 R". Full text: "all observables that we examined have a scaling behaviour near the transition which can be reproduced very accurately by a square root singularity."

**Q56.** Veneziano, Wosiek 2008 (I), abstract (arXiv API; https://arxiv.org/abs/0804.3321):
> "More specifically, the S-matrix develops singularities whose location in the sources' parameter space are consistent with (and numerically close to) the bounds coming from closed-trapped-surface collapse criteria. In the vicinity of the critical "lines" the phase of the elastic S-matrix exhibits a universal fractional-power behaviour reminiscent of Choptuik's scaling near critical collapse."

**Q57.** Veneziano, Wosiek 2008 (I), Sec. 5:
> "The fit, shown by a solid line, is consistent with a square root branch point, ⟨N⟩ = c0 + c1 (Rc − R)^1/2 , (33) in the vicinity of Rc . This confirms the validity of the expansion A(R) = A0 + A1 (Rc − R)^b + A2 (Rc − R)^c , (34) with b = 1 and c = 3/2. Such a behaviour, first found in [1] and later confirmed in [7], could be possibly related [1] to a Choptuik-like [10] dependence of the mass of the barely formed black hole from (R − Rc ). In that case our result would be interpreted as meaning that MBH ∼ (R − Rc )^γ , with γ = 3/4, an exponent which is about twice the one found by Choptuik [10] for the spherical collapse of some fluids. It will be very interesting to see what values of γ will come out of future numerical studies of the collapse of extended sources of the type discussed here."
(Exponent carets inserted by me; the extraction flattens them.)

> "In the limit of the homogeneous sources (d = 1) we recover Rc = 0.47 – the value already quoted in [1]. For d −→ ∞ one expects to reach the kinematics of the particle-ring scattering, with Rc = 0.62"

**Q58.** Álvarez-Gaumé et al. 2008, introduction (https://arxiv.org/abs/0811.3969):
> "In [4] Choptuik-like critical behavior was found in the context of transplanckian scattering [5]."

> "In the four-dimensional case the behavior found is what we could denote as type I, i.e. the trapped surface presents a finite size at criticality and its scaling is characterized by a critical exponent γ = 1/2 . In the five-dimensional case, on the other hand, we showed that the trapped surface has zero size at criticality."

**Q59.** Álvarez-Gaumé et al. 2008, concluding remarks:
> "In the lower dimensional case (3 < D < 6) we found that the type of trapped surfaces studied here is not formed when the incoming waves become too “diluted” in energy. This, however, cannot be interpreted as implying that there is no apparent horizon, or eventually a black hole, formed as the result of the head-on collision. To decide on this issue it would be necessary to solve the wave collision problem into the interaction region U > 0, V > 0."

> "As a final remark, we would like to point out that the type of critical behavior described in this work takes place in a setup in which gravity is weak. This is an important difference with respect to critical behavior in black hole formation [1, 2] where the curvature becomes large at the location of the forming black hole."

## Computational statements

**Q60.** Renkhoff et al. 2023 (https://arxiv.org/abs/2302.00575):
> "We find that bamps shows near-perfect scaling up to 1000 CPU cores, and satisfactory scaling up to 6000 cores. Current production runs using bamps in 1d and 2d do not exceed 1000 CPU cores."

> "In numerical experiments we empirically find that the runtime necessary to evolve a grid scales as t = n^w , (17) where n is the total number of grid points, with powers w between 1.14 and 1.27" (Table II there: GHG (2D) 1.22; GHG (3D) 1.14).

**Q61.** Marouda et al. 2024 (https://arxiv.org/abs/2402.06724):
> "Our spherically symmetric evolutions were performed on a desktop machine. The aspherical runs were done using 768 CPU cores on SuperMUC-NG."

## High-boost collisions

**Q62.** Choptuik, Pretorius 2010 (https://arxiv.org/abs/0908.1780), results:
> "We find black hole formation at γc = 2.9 ± 10%, less than a third that predicted by the hoop conjecture."

> "However, in the sub-threshold case the characteristic wavelength is quite a bit shorter, and there seems to be a trend of smaller length-scale features developing the closer to threshold we tune, which will continue if the threshold exhibits type II critical behavior [21]. As it relates to particle collisions, this suggests black hole formation may not be the “end of short-distance physics”, but that the low energy relationship equating small distances to large momenta ceases to be valid, and probing physics at smaller distances requires fine-tuning the interaction energy."

**Q63.** East, Pretorius 2013 (https://arxiv.org/abs/1210.0443):
> "We find that BH formation does occur in the ultrarelativistic collision of fluid particles with the aforementioned compaction for boost factors γ ≥ 8.5 ± 0.5 (the uncertainty is from the sampling resolution of our survey in γ). This is ∼ 2.4 times smaller than the hoop conjecture threshold of γh ≈ 20."

> "A new phenomenon we present here is, for boosts slightly above γc , we observe two separate apparent horizons (AHs) form shortly after the collision, which some time later are encompassed by a single horizon that rings down to a Schwarzschild BH."

> "We take advantage of the axisymmetry of a head-on collision to reduce the numerical grid to two dimensions and use seven levels of mesh refinement where the finest level covers the equatorial and polar radii of the star by approximately 830 and (due to Lorentz contraction) 830/γ points, respectively."

**Q64.** Rezzolla, Takami 2013, abstract (arXiv API; https://arxiv.org/abs/1209.6138):
> "Expanding on previous work, we show that the collision is characterized by a type-I critical behaviour, with a black hole being produced for masses above a critical value, M_c, and a partially bound object for masses below the critical one. More importantly, we show for the first time that the critical mass varies with the initial effective Lorentz factor <γ> following a simple scaling of the type M_c ~ K <γ>^{-1.0}, thus indicating that a black hole of infinitesimal mass is produced in the limit of a diverging Lorentz factor."

**Q65.** Review 2025, Sec. V.G "Two-body collisions" (https://arxiv.org/abs/2507.07636):
> "Interesting numerical evidence for critical phenomena in the grazing collision of two black holes has been found by Pretorius and Khurana [314]. The threshold in initial data space is between data which merge immediately and those which do not [...] On both sides of the threshold, the number of orbits scales as n ≃ −γ ln |p − p∗ | (51) for γ ≃ 0.31 – 0.38."

> "Álvarez-Gaumé et al. [326] have calculated critical exponents for the formation of an apparent horizon in the collision of two gravitational shock waves."
