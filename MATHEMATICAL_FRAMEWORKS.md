# MATHEMATICAL FRAMEWORKS

Part 1 defines the mathematics actually used in our experiments, each with its meaning in words first. Part 2 records the small formal constructions this project introduced. Part 3 surveys the larger mathematical structures we may need. References are in `SOURCES.md`.

---

## Part 1. Tools in use

### 1.1 Entropy and mutual information

*In words.* Entropy measures how uncertain you are about a system. If part A of a quantum system is entangled with the rest, then A on its own looks random, and its entropy is high. Mutual information between two parts asks: how much does knowing one reduce my uncertainty about the other?

*Formula.* For parts A and B with entropies S(A), S(B) and joint entropy S(AB):

    I(A:B) = S(A) + S(B) - S(AB)

It is zero if A and B are unrelated and grows with any kind of correlation. It is measured in "nats" here (natural-logarithm units; 1 nat is about 1.44 bits).

### 1.2 The correlation-matrix method for free fermions

*In words.* A general quantum state of N sites needs 2^N numbers. For particles that do not interact with each other, everything is contained in an N x N table C, where C[i, j] says how strongly the presence of a particle at site i is tied to one at site j. This is why we can handle thousands of sites exactly (Peschel 2003).

*Formulae.* Fill the lowest-energy single-particle states phi_k of the energy matrix H:

    C[i, j] = sum over filled k of  phi_k(i) * phi_k(j)

The entropy of any set of sites A comes from the eigenvalues nu of the block of C restricted to A:

    S(A) = - sum over nu of [ nu ln(nu) + (1 - nu) ln(1 - nu) ]

For two single sites with occupations a, b and correlation c, the eigenvalues are (a+b)/2 +/- sqrt( ((a-b)/2)^2 + c^2 ). When c is tiny the direct formula loses numerical precision, so the code switches to the leading-order expression I ~ c^2 [g(b) - g(a)] / (a - b), with g(x) = ln((1-x)/x).

*Limit of the method.* It only applies to non-interacting ("Gaussian") states.

### 1.3 Entanglement distance

*In words.* Strongly entangled means close; weakly entangled means far.

*Formula.* d(i, j) = -ln( I(i:j) / I_max ). In a system with an energy gap, mutual information falls roughly exponentially with true distance, so d grows roughly in proportion to true distance.

*Caveat.* This is a definition, not a theorem. Other choices exist, and it gives odd answers for some states (Franzmann et al. 2023). Our conclusions in EXP-001 use only the *ranking* of mutual information (who is most entangled with whom), which is less sensitive to this choice.

### 1.4 Dimension from counting (ball growth)

*In words.* Stand on a site and count the sites within r steps. On a line the count grows like r, on a sheet like r squared, in a solid like r cubed. The growth exponent is the dimension.

*Formula.* N(r) ~ r^d, so d = slope of ln N against ln r. In a small system this underestimates d because the count hits the edges; we check this by varying the size.

### 1.5 Spectral dimension

*In words.* Let a walker wander randomly through the network. In a low-dimensional space it keeps stumbling back to its start; in a high-dimensional one it gets lost. The rate at which the return probability falls defines a dimension. Quantum-gravity simulations use the same quantity (Ambjørn, Jurkiewicz & Loll 2005).

*Formula.* P_return(t) ~ t^(-d_s / 2).

### 1.6 Turning distances into a map (multidimensional scaling)

*In words.* Given only a table of distances between cities, you can redraw the map. The mathematics finds coordinates whose distances best match the table, and reports how many coordinates are really needed.

### 1.7 Hitting sets

*In words.* Each no-go theorem says "at least one of these assumptions is false". A *hitting set* is a choice of assumptions to give up that satisfies every theorem at once. A *minimal* hitting set gives up as few as possible.

*Formally.* Given sets S_1 ... S_n, a hitting set H has a non-empty overlap with every S_i. We find the smallest by exhaustive search, which is easy for 17 assumption families.

---

## Part 2. Constructions introduced by this project

None of these is deep; they are recorded so that results can be checked. Each has a definition, a reason to exist, and a test.

### 2.1 The gap rule (a parameter-free neighbour finder)

*Definition.* Sort all pairs of sites by mutual information, largest first. Among all cut-points that would give between 2 and 20 neighbours per site on average, cut where the ratio between consecutive values is largest. Pairs above the cut are neighbours.

*Reason.* Avoids telling the blind analyst how many neighbours to expect.

*Test.* Recovers the exact grid in most cases of EXP-001; reports a drop factor of 1.00 (no signal) for random states. *Known failure:* groups two shells together when correlations are longer-ranged (3D, small gap).

### 2.2 The gravitational-response test

*Definition.* Disturb a state at one point. For each neighbour link compute the change in entanglement distance. Average the size of the change over links at distance r. Fit the fall-off. The response is called *gravity-like* if (i) it falls as r^(2-D) in D space dimensions (1/r in three), (ii) it has one sign, and (iii) it satisfies the same equation as the Newtonian potential (zero Laplacian away from the source).

*Reason.* Gives "does this space gravitate?" a number and a pass/fail.

*Bridge to established mathematics.* In the weak-field limit of general relativity, in a standard coordinate choice, spatial distances near a mass are stretched by a factor (1 + 2GM/(r c^2))^(1/2): a 1/r profile obeying Laplace's equation. Our test asks for that profile. A coordinate-independent version based on curvature is future work.

### 2.3 The assumption hypergraph

*Definition.* Vertices are assumption families; each no-go result is a "hyperedge" joining the assumptions it shows to be jointly untenable. Derived quantities: how many hyperedges touch each vertex; minimal hitting sets; the "price of keeping" a vertex (the smallest hitting set that avoids it).

*Reason.* Makes cross-field comparison of no-go results computable and every encoding judgement inspectable (`experiments/exp003_assumption_atlas/atlas.json`).

---

## Part 3. Larger structures we may need (survey; none yet used)

| Structure | What it is, in a sentence | Why it might matter | Status in physics |
|---|---|---|---|
| **Tensor networks** | A way of building a big quantum state by wiring together many small pieces; the wiring diagram has its own geometry. | Some have a built-in extra dimension that behaves like the interior of a holographic space (Swingle 2012; Pastawski et al. 2015). | Standard numerical tool; holographic link is ACTIVE. |
| **Quantum error-correcting codes** | Ways of storing information so that it survives the loss of some carriers. | Holography stores the interior of space in the boundary this way (Almheiri, Dong & Harlow 2015). | FRAMEWORK within holography. |
| **Gauge theories and constraints** | Theories in which part of the description is redundant and the physical states obey constraints, such as "the electric field leaving a region equals the charge inside". | Our leading candidate (H-002b) for what makes space gravitate. | ESTABLISHED physics; role in emergent gravity ACTIVE. |
| **Operator algebras** | The study of the full set of measurements possible in a region. | Recent work shows gravity changes the *type* of algebra, making entropy well defined (Witten 2022; Chandrasekaran et al. 2023), including for a universe like ours. | ACTIVE. |
| **Causal sets** | Spacetime as a set of events with only before/after relations. | Geometry from order alone; discreteness compatible with relativity (Bombelli, Henson & Sorkin 2009). | CONJECTURE. |
| **Category theory / process theories** | Mathematics of how processes compose, without saying what they are made of. | A language for quantum theory that does not presuppose space (Abramsky & Coecke 2004). | Mature mathematics; physical payoff so far mainly in quantum computing. |
| **Non-commutative geometry** | Geometry where "coordinates" do not commute, so points lose meaning. | Unifies the Standard Model's structure with gravity classically (Chamseddine, Connes & Marcolli 2007). | CONJECTURE. |
| **Positive geometry** | Shapes whose volumes give particle-collision probabilities. | Locality and time emerge instead of being assumed (Arkani-Hamed & Trnka 2014). | Mathematical results for special theories. |
| **Cellular automata and quantum circuits** | Discrete update rules on a grid. | Candidate "computational" substrates; must pass the relativity test (Direction 5). | CONJECTURE. |
| **Algorithmic information / minimum description length** | Measuring the simplicity of a pattern by the length of its shortest description. | An honest yardstick for whether a formula found in data is surprising (Direction 4). | Established statistics. |
