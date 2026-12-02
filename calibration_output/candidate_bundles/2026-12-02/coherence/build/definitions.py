"""Public technical definitions for eight ungraded coherence candidates.

These concise specifications stand on their own. Numerical examples are declared
synthetic constructions; source reports are attributed to public research URLs.
"""

REVISION = "0.2.2rc1"

PUBLIC_SOURCES = {
    "landauer": {"title": "Finite-time Landauer principle", "url": "https://arxiv.org/html/2006.03242v1", "locator": "equations (2) and (9)"},
    "reversible": {"title": "Notes on Landauer's principle, Reversible Computation and Maxwell's Demon", "url": "https://arxiv.org/abs/physics/0210005", "locator": "abstract"},
    "boltzmann": {"title": "BIPM SI base unit: kelvin", "url": "https://www.bipm.org/en/si-base-units/kelvin", "locator": "definition of the Boltzmann constant"},
    "packing": {"title": "Disordered, Quasicrystalline and Crystalline Phases of Densely Packed Tetrahedra", "url": "https://arxiv.org/abs/1012.5138", "locator": "abstract"},
    "maps": {"title": "Critical Invariant Circles in Asymmetric and Multiharmonic Generalized Standard Maps", "url": "https://arxiv.org/abs/1304.7537", "locator": "abstract"},
}


def numeric(fixture, keys, scope, expectation):
    return {"fixture": fixture, "keys": keys, "scope": scope, "expectation": expectation}


DEFINITIONS = [
    {
        "label": "ICI-C01", "title": "Coordination retains distinct measurements",
        "summary": "Measure agreement, dependence and task performance separately when coordinating agents; one alignment statistic does not establish every kind of order or independent corroboration.",
        "tags": ["coordination", "agreement", "phase", "dependence"],
        "cross_references": ["SC-AEP-001", "SC-TOL-001"],
        "components": ["phase configuration", "harmonic order parameter", "error covariance", "task objective"],
        "principles": [
            "Equal groups at theta and theta+pi have first-harmonic order zero and second-harmonic order one. A single seeded uniform-phase sample is only a comparator.",
            "For N=33 equal-variance errors with common rho=-1/32, the covariance matrix is at its positive-semidefinite boundary and the mean has zero variance. Common bias can remain; no deployed team's attainability or accuracy is established.",
            "Exact agreement may be useful for a declared task. Agreement alone does not identify independent support, causal accuracy or authorization.",
        ],
        "failure": "Treating copied agreement as independent corroboration, or R1=0 as proof of random disorder.",
        "checks": [
            numeric("antiphase", None, "Two equal 50-point phase clusters and one seeded sample of 100 independent uniform phases.", "R1=0 and R2=1 for the antiphase construction; the sampled comparator has its recorded values."),
            numeric("correlation", ["negative_correlation"], "Equal finite nonzero variances and one common admissible correlation; N=33 at rho=-1/32.", "Mean variance is zero to recorded precision and no finite variance-equivalent count exists at the boundary."),
        ],
        "unexecuted_case": {"input": "Several agents repeat an answer without separately obtained supporting evidence.", "expected": "Record agreement while leaving independent corroboration unestablished."},
        "limits": ["No deployed agents, representation ranks or task outcomes are measured.", "Phase alignment and answer agreement require distinct operational definitions."],
    },
    {
        "label": "ICI-C02", "title": "Variance-equivalent counts retain their covariance model",
        "summary": "Report the estimator, covariance assumptions and bias separately from a nominal agent count; an effective count here is an arithmetic-mean variance equivalence, not a general information measure.",
        "tags": ["ensemble", "covariance", "estimator", "effective-count"],
        "cross_references": ["SC-TIG-001", "SC-TOL-001"],
        "components": ["arithmetic mean", "equal error variance", "common correlation", "variance-equivalent count"],
        "principles": [
            "For N>1 equal finite nonzero variances sigma^2 and common correlation rho in [-1/(N-1),1], Var(mean)=sigma^2*(rho+(1-rho)/N). Unbiasedness is additionally needed to identify that variance with mean squared error.",
            "If the mean variance is positive, N_eff=N/(1+(N-1)*rho). The singular lower correlation boundary gives zero mean variance and no finite N_eff. The count need not be an integer.",
            "At fixed rho>0 the count approaches 1/rho; for 0<rho<1 this is an asymptotic limit rather than a finite stopping point. Error correlations need reference outcomes, not agreement alone.",
        ],
        "failure": "Counting correlated outputs as equivalent independent confirmations, or applying a finite count at a zero-variance boundary.",
        "checks": [
            numeric("correlation", ["formula_tested", "matches_covariance_quadratic_form_on_grid", "grid_points", "N_33", "monte_carlo_N_33_rho_0_5", "assumptions"], "Twenty declared covariance parameter pairs and one seeded Gaussian simulation with N=33, rho=0.5 and 400,000 draws.", "The finite covariance checks match the formula and simulated standard deviation is within the stated tolerance."),
            numeric("correlation", ["effective_independent_count", "negative_correlation"], "Finite counts require positive mean variance under the common-correlation model; boundary and large-N examples are separate.", "The recorded N_eff examples follow the formula; the singular boundary has no finite count."),
        ],
        "unexecuted_case": {"input": "A deployment reports increased accuracy solely because its agent head-count increased.", "expected": "Require outcome data, estimator definition and dependence/bias estimates before making the accuracy claim."},
        "limits": ["A variance-equivalent count is not independent evidence, mutual information or a measured team quality.", "No covariance or bias was estimated from real agent outcomes."],
    },
    {
        "label": "ICI-C03", "title": "Definitions retain dependency direction",
        "summary": "Distinguish a definition from an independently evaluated prediction; checking a constructed identity against its own inputs does not supply empirical validation.",
        "tags": ["dependency", "definition", "tautology", "validation"],
        "cross_references": ["SC-TIG-001", "SC-TOL-001"],
        "components": ["free inputs", "defined quantity", "dependency lineage", "external outcome"],
        "principles": [
            "Defining Psi=chi*Omega-Delta and checking the same expression is an identity by construction. Defining Delta=chi*Omega-Psi is a different dependency direction with the same algebraic self-check issue.",
            "The two seeded probes are floating-point illustrations with an explicit absolute tolerance; sampling is not the proof of an algebraic identity.",
            "A broader model can still be tested against independently specified outcomes or constraints. A residual symbol alone does not establish that a particular model is circular.",
        ],
        "failure": "Using a freely constructed residual or target as evidence that its defining relation predicts external observations.",
        "checks": [
            numeric("tautology", ["psi_defined_from_inputs"], "Psi is defined from chi, Omega and Delta for 10,000 generated triples.", "The self-check agrees within its declared tolerance; no external predictive performance is assessed."),
            numeric("tautology", ["triples", "values_drawn_from", "delta_defined_as", "absolute_tolerance", "largest_violation_of_the_master_relation", "holds_for_every_triple"], "Delta is defined as a residual for a separate generated construction.", "The rearranged relation agrees within the declared tolerance without becoming independent validation."),
        ],
        "unexecuted_case": {"input": "A proposed score is compared with separately measured held-out forecasting performance.", "expected": "Treat it as a possible evaluation design with unknown results until the study is executed."},
        "limits": ["Neither probe authenticates or invalidates an external source model.", "No compiler labeling policy or held-out prediction study was executed."],
    },
    {
        "label": "ICI-C04", "title": "Feedback age is interpreted within declared dynamics",
        "summary": "Keep observation time, delivery delay, update cadence and feedback dynamics with a coordination result; nonzero delay alone does not determine stability.",
        "tags": ["feedback", "delay", "stability", "evidence-age"],
        "cross_references": ["SC-TOL-001"],
        "components": ["state observation", "delay", "feedback gain", "stability criterion"],
        "principles": [
            "For the scalar recurrence x[t+1]=x[t]-k*x[t-d], the zero fixed point is asymptotically stable when the companion matrix has spectral radius below one.",
            "Among d=0,1,2, gain 0.5 is stable at all tested delays; gain 1.5 is stable only at d=0. Reducing gain from 1.5 to 0.5 changes the result for d=1 and d=2.",
            "This recurrence has no oscillator phase configuration and does not demonstrate synchronized-state stability in a coupled-oscillator model.",
        ],
        "failure": "Treating stale observations as current, or transferring one feedback model's stability result to a different dynamical system.",
        "checks": [
            numeric("delay_stability", None, "Scalar linear recurrence; gains 0.5 and 1.5; integer delays 0,1,2; zero-equilibrium stability only.", "The spectral-radius table contains stable nonzero-delay examples under the specified dynamics."),
        ],
        "unexecuted_case": {"input": "A separate coupled-oscillator model is claimed to have a stable synchronized state at nonzero delay.", "expected": "Evaluate that model's dynamics; the scalar recurrence fixture does not execute this scenario."},
        "limits": ["No deployed evidence-age policy, coupled oscillators or release-time authorization system is tested.", "Acceptable staleness depends on the task and its actual dynamics."],
    },
    {
        "label": "ICI-C05", "title": "Costs retain units and physical assumptions",
        "summary": "Keep quantity types, units, operations and conversions with every cost; a semantic or statistical score does not automatically inherit a thermodynamic bound.",
        "tags": ["units", "cost", "thermodynamics", "normalization"],
        "cross_references": ["SC-TOL-001", "SC-TIG-001"],
        "components": ["typed quantity", "physical operation", "normalization", "free-energy accounting"],
        "principles": [
            "For standard isothermal reset of an initially unbiased symmetric bit with the energy landscape restored, k_B*T*ln(2) at T=300 K is approximately 2.871e-21 joules.",
            "Logical erasure, reversible transformation, work, heat, free energy and prediction error are distinct. A dimensional coefficient or explicit normalization is required before differently typed quantities are combined.",
            "If a free-energy term already contains a reset contribution, adding the same contribution again double counts it. Determining this requires the actual definitions; no particular external score is adjudicated here.",
        ],
        "failure": "Importing a physical bound into an untyped loss field without its operation, model, units and accounting assumptions.",
        "checks": [
            numeric("landauer", None, "Arithmetic at 300 K for the stated standard reset setting, using the exact SI Boltzmann constant.", "The k_B*T*ln(2) scale is approximately 2.871e-21 joules; no physical device or semantic dissipation is measured."),
        ],
        "unexecuted_case": {"input": "A dimensionless graph/phase statistic is reduced by a value in joules without a declared conversion.", "expected": "Require consistent quantity types and an explicit conversion or normalization before combining them."},
        "limits": ["The fixture computes a scale, not a finite-time optimal protocol or a device measurement.", "Applying a theorem to another system requires its own physical assumptions."],
        "sources": ["landauer", "reversible", "boltzmann"],
    },
    {
        "label": "ICI-C06", "title": "Interventions are compared under stated objectives",
        "summary": "Evaluate agent perturbations, noise and schedules against a stated objective and comparator; a preferred ratio or spectrum has no universal benefit by name alone.",
        "tags": ["noise", "schedules", "controls", "comparison"],
        "cross_references": ["SC-TOL-001", "SC-AEP-001"],
        "components": ["estimator", "noise distribution", "schedule", "objective", "comparator"],
        "principles": [
            "Adding Gaussian noise to an exactly known scalar signal increases expected squared error by the noise variance. A distinct threshold estimator can benefit from specified uniform dither; these are different estimators and objectives.",
            "For the three declared schedules, the rankings by finite minimum update gap and by distinct relative phases differ. These comparisons do not optimize over all schedules or test pink noise.",
            "A published hard-tetrahedron simulation reports packing fractions 0.8324 for its quasicrystal and 0.8503 for a crystalline approximant. This is a source-reported comparison, not a local reproduction or a universal packing result.",
            "Published numerical work on selected map families supports a local-robustness conjecture while describing parameter-dependent global robustness. It does not prescribe a universal agent update cadence.",
        ],
        "failure": "Adopting an intervention without a defined outcome, admissible alternatives, matched resources and comparison data.",
        "checks": [
            numeric("noise_controls", None, "400,000 seeded draws; Gaussian noise with sd=0.2 for the exact-signal estimator; signal 0.3, threshold 0.5 and uniform dither [-0.5,0.5] for the separate binary-output estimator.", "Negative-control MSE matches theoretical variance within tolerance; the positive construction has absolute error below 0.001 in this seeded run."),
            numeric("schedules", None, "Three declared period/offset pairs; finite minimum-gap construction with horizon parameter 2000; 200 phase samples rounded to nine decimals for the other objective.", "Different schedules maximize the two supplied metrics; only the declared comparison set is ranked."),
        ],
        "unexecuted_case": {"input": "A proposed agent cadence is called optimal without matched alternative schedules or measured task outcomes.", "expected": "Retain the proposal as untested and request an objective-specific comparison."},
        "limits": ["No deployed agent schedule, pink-noise process or published simulation is rerun.", "Finite numerical illustrations do not establish universal intervention effects."],
        "sources": ["packing", "maps"],
        "source_report": {"source": "packing", "claim": "The cited abstract reports 0.8324 for the quasicrystal and 0.8503 for its crystalline approximant.", "scope": "Hard regular tetrahedra in the authors' simulations; no local simulation execution."},
    },
    {
        "label": "ICI-C07", "title": "An optimum follows from specified dependencies",
        "summary": "State the domain and dependencies that determine an optimum; a scalar formula, a selected interval or an invariant label does not supply the missing derivation.",
        "tags": ["objective", "dependencies", "optimization", "invariance"],
        "cross_references": ["SC-TOL-001", "SC-TIG-001"],
        "components": ["score", "parameter domain", "capacity function", "cost function", "preserved property"],
        "principles": [
            "With chi=0.8 and Delta=0.1 fixed, Psi=chi*Omega-Delta increases on Omega in [0,1] and peaks at Omega=1. More generally its derivative is chi when chi>0 and Delta are fixed.",
            "If chi and Delta depend on Omega, the derivative is chi+Omega*dchi/dOmega-dDelta/dOmega. Three declared examples produce grid maxima 0.5, 0.6667 and 1.0: two interior maxima and one boundary maximum.",
            "The illustrative interval endpoints 0.06 and 0.94 sum to one. Their arithmetic symmetry and square roots do not establish an operating corridor, an optimum or any external model's validity.",
            "An invariant claim must identify the state, permitted transformations or dynamics, and the property preserved; a score name alone is insufficient.",
        ],
        "failure": "Claiming an interior optimum without dependencies or constraints that support it, or treating selected endpoints as a derived rule.",
        "checks": [
            numeric("objective", ["fixed_chi_and_delta"], "10,001 grid points on [0,1], chi=0.8, Delta=0.1; finite illustration of a linear function.", "The grid maximum is at Omega=1 and there is no interior maximum."),
            numeric("objective", ["argmax_under_example_dependencies"], "The three explicitly supplied functional dependencies on the same finite [0,1] grid.", "The respective grid maxima are 0.5, 0.6667 and 1.0; adding a dependency need not create an interior optimum."),
            numeric("objective", ["illustrative_interval"], "Declared arithmetic inputs 0.06 and 0.94, without an empirical or source-derived operating rule.", "The endpoints sum to one and their square roots have the recorded values; no optimization conclusion is inferred."),
        ],
        "unexecuted_case": {"input": "A score is called invariant without specifying its state and allowed transformations.", "expected": "Require a preservation statement and a suitable evaluation before accepting the invariant claim."},
        "limits": ["A grid illustration is not a symbolic theorem prover or a global optimizer for arbitrary functions.", "No numerical interval is validated for any real system."],
    },
    {
        "label": "ICI-C08", "title": "Scalar summaries retain components and permissions",
        "summary": "Keep a scalar summary's components, definitions and scale conventions; equal scores do not establish equal systems, and a score does not grant permission to act.",
        "tags": ["compression", "components", "graph", "scale", "permission"],
        "cross_references": ["SC-TOL-001", "SC-CONSENT-001"],
        "components": ["component tuple", "scalar score", "graph weights", "normalization", "authorization"],
        "principles": [
            "The tuples (0.8,0.5,0.1) and (0.5,0.8,0.1) both map to chi*Omega-Delta=0.3. On chi,Omega in {0.1,...,1.0} and Delta in {0,0.1,...,1.0}, exactly 19 parameter triples have that score.",
            "For an undirected weighted Laplacian, uniform positive weight rescaling multiplies the unnormalized eigenvalues by the scale. The normalized Laplacian is unchanged under that rescaling when degrees are positive.",
            "The seeded graph illustrates this relation for one connected 12-node graph at scales 0.5,3,10; arbitrary edge changes or performance improvements are outside the check.",
            "Retaining components and deciding authorization are separate requirements. The numerical examples neither implement a permission service nor execute a component-retention policy.",
        ],
        "failure": "Treating equal scalar summaries as identical systems, uniform rescaling as unexplained improvement, or a high score as authorization.",
        "checks": [
            numeric("compression", None, "Two arithmetic substitutions and the specified finite tenths grid.", "Both substitutions yield 0.3 and exactly 19 parameter triples on that grid share the score."),
            numeric("laplacian_scaling", None, "One seeded connected undirected weighted graph with all weights uniformly multiplied by 0.5,3,10.", "Unnormalized lambda2 scales by the multiplier; normalized lambda2 and edge support remain unchanged to recorded precision."),
        ],
        "unexecuted_case": {"input": "An action has a high score but exceeds an applicable scoped grant.", "expected": "The score does not authorize the action; evaluate authorization independently."},
        "limits": ["The grid points are parameter triples, not observed systems.", "No production permission gate, real dashboard or arbitrary graph transformation is tested."],
    },
]

for definition in DEFINITIONS:
    definition.update(entry_id=f"PC-20261202-{definition['label']}", domain="coordination_coherence", revision=REVISION,
                      source_definition="build/definitions.py",
                      source_provenance={"publication_scope": "SOURCE_MINIMIZED_PUBLIC_DERIVATIVE",
                                         "definition": "build/definitions.py", "inputs": "Declared numerical constructions in build/fixtures.py",
                                         "synthetic_examples_are_not_observations": True,
                                         "public_references": [PUBLIC_SOURCES[s] for s in definition.get("sources", [])]})
