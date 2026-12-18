# Aperiodic order at positive temperature in two and three dimensions

## Version 2.1.0 · 13 December 2026

The archive concept DOI remains [10.5281/zenodo.25135643](https://doi.org/10.5281/zenodo.25135643).

### Results

- Theorem A now states continuity and equivariance of the cubic tracking family and uniqueness of the Gibbs law invariant under all translations. Section 10 proves the assertion in both dimensions. The exclusion of a single period for arbitrary extremal laws remains specific to the plane.
- The abstract and Section 1 credit the known planar consequence of Gács’s simulation described by Miękisz and Taati. The planar result excludes even one period for every extremal law and identifies the unique invariant mixture.
- Equation (1) specifies the square lattice. Theorem A gives the corresponding cubic substitution. Lemma 7.4 and Section 10 pass from cylinder inequalities to conditional inequalities by nonnegative approximation in L¹.

### Construction and verification

- Section 3 specifies the 72 nonaddress bits of the raw symbol and gives a self-describing straight-line verifier in place of the abstract tape-machine implementation. The compressed letter and strip formats retain every visible basic symbol. The choice of implementation fixes a particular member of the construction.
- Lemmas 3.2 and 3.3 partition every potentially varying window, including cases with signals outside the central box, and give the address and height reduction. The full and reduced frames each have 582 cases covering 2,015 assignments. Both exact counting programs give identical reports.
- Appendix A adds the executable generator, two example binary instruction tables, their JSON specification, two window engines and three programs testing the compiler and raw predicates. The earlier eight computations remain available.

### Multiscale proof

- Section 5 fixes the geometric parameters, defines the records by position, and gives the inverse tests, chamber argument, decoration count and forward dependence bound.
- Section 6 supplies numerical choices for the induction, bounds the sum of activity suprema before the connected expansions, and tracks the support and weight changes under rescaling. An exact formula for the logarithm of the new component factor gives both signs of (21).
- Theorem and equation numbering, the scope of the perturbations and the AI disclosure are preserved.
