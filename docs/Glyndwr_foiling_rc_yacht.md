# Non‑CFD VPP Methods for Foiling Yachts and a Practical Python Implementation

## Scope and constraints for this project

A velocity prediction programme (VPP) is a mathematical performance model that predicts a yacht’s steady sailing speed by finding an equilibrium where (at minimum) aerodynamic driving force balances total drag, and aerodynamic heeling moment balances righting moment. citeturn16view0 In many “heritage” VPP implementations this equilibrium is solved iteratively for a small set of state variables (often boat speed and heel), while sail “trim” parameters (e.g., reefing and flattening) are adjusted to maximise speed subject to stability/heel constraints. citeturn17view2turn16view0turn1view3

Foiling yachts add several physics complications that push you beyond the simplest 2‑equation force balance:

* The vertical force balance becomes central because hydrofoils may support a large fraction (or essentially all) of weight. In full foiling, the hull may be out of the water and the foil system must provide the vertical force needed to balance weight. citeturn4view3  
* Classical hydrostatic righting moment largely disappears when the hull is clear of the water; righting moment must instead come from foil geometry (vertical force applied with a transverse lever arm) and/or crew position. citeturn4view3  
* The operating “mode” changes (displacement → semi‑foiling/transition → full foiling), so drag terms switch on/off or change form. citeturn1view2turn4view3turn11view3  
* Foils operate near the free surface, where lift/drag can be altered by free‑surface proximity and where ventilation risk becomes an operational constraint. citeturn11view2turn2view1

Your constraints (“no CFD”, must run on a household computer, and coded in Python) rule out the highest‑fidelity industry workflows (RANS CFD in the loop, large surrogate datasets built from CFD, etc.), but they are compatible with **potential‑flow lifting‑surface methods** (vortex lattice / lifting‑line) plus **semi‑empirical viscous and free‑surface corrections**, which is a common approach for design‑space exploration when computation time matters. citeturn11view0turn11view2turn4view3

## Review of VPP methods used for foiling yachts

### Steady (quasi‑static) equilibrium VPPs

**Conventional displacement‑yacht VPPs** typically solve a limited equilibrium problem (often boat speed and heel; sometimes leeway) and treat other equilibria approximately or implicitly. citeturn17view1turn16view0 This is consistent with common rating‑rule VPP descriptions: the model iterates until thrust–drag and heeling–righting equilibria are satisfied, then adjusts sail trim to find the highest speed for each wind speed/angle cell. citeturn16view0turn1view3

**Foiling‑yacht steady VPPs** generally expand the equilibrium set because vertical force and pitch/trim become decisive:

* A University of Southampton hydrofoiling Moth VPP explicitly includes displacement and hydrofoiling modes and balances (i) resistive forces with aerodynamic drive, (ii) heeling with righting moment, and (iii) vertical lift forces with weight. citeturn11view3  
* A “speed sailing” hydrofoil VPP implemented in a force‑module equilibrium solver uses a **six‑degree‑of‑freedom (6‑DOF) force/moment balance** in which the sums of forces and moments on all three axes are driven to zero for equilibrium. citeturn2view1  
* More recent high‑performance foiling yacht studies (e.g., AC75 hydrofoil parametric studies) use a stationary equilibrium formulation coupled to a higher‑fidelity foil force model (advanced lifting‑line plus viscous polars), precisely because it allows systematic design‑space sweeps across many foil geometries. citeturn1view1turn11view2  
* Rating‑rule documentation has also begun to describe explicit “full foiling” equilibrium logic (take‑off speed estimation, vertical equilibrium driven by foil lift, and modified drag bookkeeping when the hull is clear). citeturn4view3

A key pattern across these steady VPPs is: **the “physics” is encoded as a sum of modular force contributions**, and equilibrium is found with a nonlinear solver (often Newton–Raphson). citeturn4view2turn2view1turn4view3

### Dynamic (time‑domain) VPPs and simulators

Foiling performance is often limited by stability and controllability (ride height, pitch stability, ventilation margin), so there is a strong motivation for **time‑domain simulation** rather than only steady equilibrium. An early sail‑force modelling review explicitly notes that, with increasing compute power, a full 6‑DOF force/moment balance (and even quasi time‑domain approaches integrating accelerations) becomes feasible and can help assess stability/controllability. citeturn17view3

Modern dynamic VPP research similarly argues that “usual” steady VPPs are inadequate for dynamic stability, especially in variable offshore environments; a 6‑DOF time‑domain algorithm superposes load components (hull/appendages/sails), with a compromise between runtime efficiency and modelling flexibility achieved by computing some loads online and others from datasets. citeturn1view4

Dynamic sailing simulators in the literature typically integrate rigid‑body equations of motion with explicit controllers (e.g., rudder PID to hold apparent wind angle) using standard ODE methods (e.g., Runge–Kutta), and compare different sail force models (Myers vs IMS‑style) and wave resistance add‑ons. citeturn13view3

**Practical implication for your project:** dynamic VPPs are the “most physically complete” route without CFD, but they are (i) significantly more complex to build, validate, and robustify, and (ii) heavier to run in large parametric sweeps unless you keep the force models very lightweight. citeturn1view4turn17view3

### Hydrodynamic modelling choices for foils without CFD

Across open literature aimed at design‑space exploration (rather than final verification), the dominant non‑CFD foil modelling strategy is:

* Use a **lifting‑surface method** (vortex lattice method, VLM) or a **lifting‑line method** (LLM) to capture 3D lift distribution and induced drag efficiently. citeturn11view0turn11view2  
* Combine this with **viscous “profile drag” polars** and section zero‑lift angles from a fast viscous panel code (commonly XFoil) across Reynolds number, flap angle, and lift coefficient, and then fit response surfaces / lookup tables for use inside the VPP. citeturn11view2turn1view1turn18view0  
* Add **free‑surface corrections** (e.g., biplane/mirror‑foil analogy) and cut off the geometry above the waterline when modelling surface‑piercing or partially ventilated configurations. citeturn11view2turn1view1

This family of approaches is particularly attractive because VLM is potential‑flow based (surface meshing only) and therefore typically orders of magnitude faster than RANS CFD, and it is intended for regimes with small angles of attack and attached flow—conditions that are often true for efficient hydrofoils in normal operation (though not during extreme manoeuvres or near stall). citeturn11view0turn11view2

### Aerodynamic modelling choices for sails (still “no CFD”)

Most VPPs (including design frameworks and rating contexts) rely on **predefined lift/drag coefficient curves versus apparent wind angle** for standard sail “sets”, plus simple depowering controls (reef/flat) to reduce heeling moment when required. citeturn16view0turn1view3turn13view2 A historical sail‑force review notes that many VPPs are built on earlier IMS/Kerwin‑style formulations and use iterative solution procedures where sail controls like reef/flat are included as optimisation variables. citeturn17view1turn17view2

A commonly cited “baseline” approach in VPP practice is Hazen‑style sail modelling (lift/drag coefficients defined versus apparent wind angle), used in many implementations (e.g., in IMS contexts with modifications). citeturn13view1turn17view1

More physically detailed “still non‑CFD” alternatives include VLM/panel representations of sails to generate coefficient databases, but this adds complexity (sail shape and trim parameterisation, aero‑elasticity, etc.) and is usually a second‑stage refinement rather than the first implementation for a design‑space sweep. citeturn17view0turn17view1turn12search5

image_group{"layout":"carousel","aspect_ratio":"16:9","query":["hydrofoiling moth dinghy sailing","AC75 foiling monohull sailing","foiling yacht hydrofoil close-up","sailing yacht force balance diagram lift drag side force"],"num_per_query":1}

## Recommended VPP approach for a Python, non‑CFD, home‑computer design‑space sweep

### The recommended method

For your stated goal—**sweeping foil and yacht design parameters across many conditions on a household computer**—the best balance of physical correctness, accuracy potential, robustness, and runtime is:

**A 6‑DOF quasi‑static (“stationary”) equilibrium VPP with modular force build‑up, where hydrofoil forces are computed using an inviscid lifting‑surface method (lifting‑line/VLM) plus viscous and free‑surface corrections.**

This is essentially the methodology used successfully in published foiling‑yacht VPP work for design studies: 6‑DOF equilibrium, Newton–Raphson‑type nonlinear solution, and an “advanced lifting‑line” foil model with viscous polars from XFoil and a free‑surface correction model. citeturn4view2turn11view2turn1view1turn4view3turn18view0

### Why this is the “physically correct” choice under your constraints

“Physically correct” can mean two different things:

* **Correct governing physics for steady sailing states** (force/moment equilibrium, correct decomposition of lift/drag, correct induced‑drag mechanism, consistent hydrostatics/weight balance).  
* **Correct time‑history physics** (dynamic stability, control response, gusts/waves, ventilation events).

A stationary 6‑DOF equilibrium VPP is the most physically correct method for the **first** meaning, and it is the method that best matches “design space sweep” workflows in the literature. citeturn11view2turn4view2turn11view3 A dynamic VPP is required for the second meaning, but it substantially increases modelling and validation scope and is rarely the first tool used for broad parametric sweeps unless the dynamics are the entire point of the study. citeturn1view4turn17view3

### Key modelling assumptions (explicit) and why they are chosen

The following assumptions are consistent with how fast foiling VPPs are commonly built for design exploration:

**Steady, flat‑water conditions (primary).**  
You solve equilibrium states for each true wind speed/angle cell; no explicit waves, gusts, or manoeuvres. This matches classic VPP use and keeps runtime small. citeturn16view0turn11view3turn4view2

**Quasi‑steady aerodynamics and hydrodynamics.**  
Sail and foil forces depend on instantaneous apparent wind / inflow (not on unsteady wake development). This is standard in steady VPPs and is the enabling approximation for fast optimisation loops. citeturn16view0turn1view3turn4view3

**Foils operate mostly in attached‑flow, small‑angle regimes for “performance” points.**  
This makes lifting‑surface methods appropriate for the main operating envelope. The caveat is that take‑off, touchdowns, and extreme manoeuvres may violate this, which is handled by constraints and/or a separate dynamic tool. citeturn11view0turn11view2

**Viscous effects are added via section polars (not resolved in 3D).**  
VLM/LLM gives you induced effects and 3D lift distribution; viscous drag is injected from 2D polars (e.g., XFoil) over Reynolds number and lift coefficient. This is explicitly done in high‑performance foil VPP studies to keep the model fast and reasonably accurate. citeturn11view2turn1view1turn18view0

**Free‑surface proximity is handled by an engineering correction (not by CFD).**  
A published example uses a biplane/mirror‑foil analogy with an applicability condition based on a “submerged Froude number” and models partial immersion by cutting off geometry above the free surface. citeturn11view2turn1view1

**Control is represented as trim variables (static), not as a full controller (initially).**  
Foil rake/flap/elevator settings, crew position, and sail depowering are treated as variables the solver adjusts to satisfy equilibrium and maximise speed. This aligns with how VPPs incorporate reef/flat and other trim controls. citeturn17view2turn1view3turn11view3

### What this method will and will not capture

It will capture, in a physically consistent way:

* Steady polars (speed versus TWA/TWS). citeturn16view0turn11view3  
* The trade between foil area/span (induced vs viscous drag) and boat speed, which is exactly what design‑space sweeping is for. citeturn1view1turn11view2  
* Take‑off feasibility and take‑off speed estimates as a constraint (via maximum achievable foil lift coefficient and foil area). citeturn4view3  
* The shift in righting mechanism from hull hydrostatics to foil geometry in full foiling. citeturn4view3  

It will *not*, by itself, robustly predict:

* Dynamic stability margins (porpoising, roll divergence, control saturation). citeturn1view4turn17view3  
* Crash/ventilation events in waves (unless you add a time‑domain extension and explicit ventilation criteria). citeturn1view4turn2view1  

A sensible “upgrade path” (still compatible with your constraints) is to add a **linearised stability analysis** around each equilibrium state (Jacobian/eigenvalues of the coupled force–motion system) or a lightweight dynamic simulation for select points after the design sweep. This is conceptually aligned with literature emphasising stability/controllability as a key limitation for high‑performance craft. citeturn17view3turn1view4

## Feasibility and software architecture in Python

### Can the recommended method run on a household computer?

Yes—provided you keep the modelling disciplined.

Evidence from the literature supports that a full‑yacht physics model coupled to a reasonably sophisticated foil lifting‑line model can be computationally efficient on a standard desktop PC. A recent optimisation framework built around a stationary 6‑DOF yacht physics model reports optimisation runs solving in roughly ~1.5 hours on a standard desktop PC (for a detailed foil optimisation workflow), which strongly suggests the underlying equilibrium solves are lightweight enough for extensive parametric work. citeturn15view0turn4view2

The core reasons this is feasible are:

* Lifting‑surface methods like VLM avoid volume meshing and are generally far faster than RANS CFD for the same geometry family. citeturn11view0turn11view2  
* In at least one AC75 study, each foil part is discretised into a moderate number of spanwise stations (e.g., 40 per foil part), which is compatible with fast linear algebra in Python/NumPy. citeturn11view2  
* Many VPP terms are algebraic (force coefficients, drag build‑ups) and can be vectorised and cached.

### Core Python libraries and why they fit

You can implement everything with the “standard” scientific stack, but three optional tool families are worth calling out for design‑space sweeps:

* **Just‑in‑time acceleration:** Numba can JIT‑compile numerically focused Python/NumPy code into machine code, which is often valuable for vortex‑induced velocity loops and repeated equilibrium evaluations. citeturn14search7turn14search3  
* **Constrained optimisation:**  
  * For multi‑objective or population‑based sweeps, pymoo provides a wide range of single‑ and multi‑objective algorithms suitable for exploring design trade‑offs. citeturn14search0  
  * For gradient‑based constrained optimisation, Ipopt (via cyipopt) offers an efficient interior‑point solver and a SciPy‑style interface. citeturn14search9turn14search1turn14search13  
* **Automatic differentiation (optional):** JAX provides automatic differentiation tools that can help if you later want gradients for optimisation or stability analysis. citeturn14search2turn14search6  

You do **not** need these on day one to get a working VPP; they become valuable when you scale up: many designs × many wind cells × many trim variables.

### Suggested software layout (practical, modular)

A robust “engineering VPP” structure mirrors the force‑module idea used in equilibrium workbenches (each module returns forces/moments about a reference point). citeturn4view2turn2view1 A workable Python package layout:

* `environment/`  
  Defines air/water density, viscosity, gravity, wind profile assumptions, and unit handling.
* `geometry/`  
  Parametric definitions of foils (planform, twist, dihedral/anhedral, flap geometry), hull reference geometry (even if simplified for resistance), and mass properties (CG, inertia).
* `aero/`  
  Sail force model: coefficient tables versus apparent wind angle for each sail set, depowering model (reef/flat), windage.
* `hydro/`  
  Hull resistance model (displacement/semi‑foiling), foil lifting‑surface solver (LLM/VLM), viscous drag lookup model, free‑surface correction model, optional spray/wave‑making drag adjuncts.
* `equilibrium/`  
  Residual builder for 6 force/moment equations and a nonlinear solver wrapper (Newton / trust‑region / root‑finding). Supports continuation (warm‑starts).
* `trim_optimisation/`  
  Outer loop that maximises boat speed by adjusting trim variables subject to equilibrium and constraints.
* `postprocess/`  
  Polar generation, VMG metrics, design‑space plots, and regression/surrogate fitting if needed later.

This architecture makes the model legible and testable: each force component can be unit‑tested independently and then integrated.

## Physics primer and governing equations for the model

This section lays out a complete “from first principles” equation set for a stationary 6‑DOF foiling‑yacht VPP of the recommended type.

### Reference frames and state variables

Define two frames:

* **Inertial / earth frame** \( \mathcal{N} \): fixed to the Earth (or the mean water surface).  
* **Body frame** \( \mathcal{B} \): fixed to the yacht, with axes:
  * \(x\): forward along the centreline,  
  * \(y\): to starboard,  
  * \(z\): downward.

(Using \(z\) downward is common in marine body‑axes formulations; the key is consistency.)

A general 6‑DOF rigid‑body state consists of:

* Translational position: \((X, Y, Z)\) in \( \mathcal{N} \)  
* Orientation: roll \( \phi \) (heel), pitch \( \theta \) (trim), yaw \( \psi \)  
* Translational velocity in body axes: \((u, v, w)\)  
* Angular velocity in body axes: \((p, q, r)\)

In a **stationary VPP**, we do *not* integrate these in time. Instead, we search for a steady sailing condition where accelerations are zero, so the net external forces and moments must balance.

The equilibrium statement in a 6‑DOF force‑module approach is:

\[
\sum \mathbf{F} = \mathbf{0}, \qquad \sum \mathbf{M} = \mathbf{0}
\]

or component‑wise in the body frame:

\[
\sum F_x = 0,\;
\sum F_y = 0,\;
\sum F_z = 0,\;
\sum M_x = 0,\;
\sum M_y = 0,\;
\sum M_z = 0
\]

This “sum of forces and moments to zero” equilibrium form is explicitly used in hydrofoil VPP implementations and equilibrium workbenches. citeturn2view1turn4view2turn2view1

### Wind, boat speed, and apparent wind

The **true wind** is defined by a speed \(V_T\) and a direction relative to the boat’s heading (true wind angle, TWA). In vector form, define a true wind velocity vector \( \mathbf{V}_T \) in the earth frame.

The yacht’s **velocity through the air** is the negative of the apparent wind:

\[
\mathbf{V}_A = \mathbf{V}_T - \mathbf{V}_B
\]

where \( \mathbf{V}_B \) is the yacht velocity vector (through the air/over ground approximation). In steady flat‑water VPPs you usually model \( \mathbf{V}_B \) as the boat speed through water plus leeway; if you include current, you separate water‑relative and ground‑relative velocities.

From \( \mathbf{V}_A \), compute:

* Apparent wind speed: \( V_A = \|\mathbf{V}_A\| \)  
* Apparent wind angle \( \beta \) in the body frame (angle between \(+\hat{x}\) and the apparent wind projection in the \(x\!-\!y\) plane):

\[
\beta = \operatorname{atan2}(V_{A,y},\, V_{A,x})
\]

The use of apparent wind computed from true wind and boat speed is a basic step in VPP logic. citeturn11view1turn11view3turn16view0

### Aerodynamic forces from sails and windage

#### Dynamic pressure and coefficient definitions

Aerodynamic forces are typically modelled with nondimensional coefficients:

\[
q_a = \tfrac{1}{2}\rho_{air} V_A^2
\]

\[
L_a = q_a\, A_{ref}\, C_L(\beta, \text{trim})
\]
\[
D_a = q_a\, A_{ref}\, C_D(\beta, \text{trim})
\]

where:

* \(A_{ref}\) is a reference sail area (often nominal sail set area).  
* \(C_L, C_D\) are lift and drag coefficients for the chosen sail set and trim state.

Many VPPs use coefficient curves (or tables) of \(C_L\) and \(C_D\) versus apparent wind angle for different sail sets, and then apply depowering controls such as reef/flat. citeturn1view3turn13view2turn13view1

#### Resolving lift/drag into drive and side force

Define lift as perpendicular to the apparent wind direction and drag as aligned with (opposing) the apparent wind. The boat cares primarily about:

* **Drive force** (approximately along \(+\hat{x}\))  
* **Side force** (approximately along \(+\hat{y}\), resisted by foils/hull)

A standard VPP resolution (sign conventions vary) is:

\[
F_{drive} = L_a \sin\beta - D_a \cos\beta
\]
\[
F_{side}  = L_a \cos\beta + D_a \sin\beta
\]

This style of decomposition is commonly shown in VPP‑type formulations. citeturn12search25turn12search6

#### Aerodynamic moments (heel, pitch, yaw)

To first order, moments are computed by applying forces at aerodynamic centres:

\[
\mathbf{M}_a = \sum_i (\mathbf{r}_{i} - \mathbf{r}_{ref}) \times \mathbf{F}_{a,i}
\]

where \( \mathbf{r}_{ref} \) is typically the yacht CG (or another reference point). In simplified VPPs, the heeling moment is often approximated as side force times a centre‑of‑effort height; the key role of heeling‑righting balance is explicit in standard VPP descriptions. citeturn16view0turn17view1

Windage (hull/rig above water) can be included as additional aerodynamic drag terms using projected areas and drag coefficients, then applied at their centres to generate both drag and heeling/yaw moments. citeturn16view0turn11view3

### Hydrodynamic forces

Hydrodynamic loads are typically separated into:

* Hull forces (buoyancy + hull resistance when wetted)  
* Foil forces (lift/drag, plus moments), which dominate in foiling mode  
* Additional terms: spray drag, wave‑making drag of struts/foils near the surface, etc.

A published hydrofoiling dinghy VPP explicitly includes hull skin‑friction and residuary resistance, profile and induced drag for each foil, wave‑making drag of lifting foils, and spray drag of surface‑piercing components. citeturn11view3

#### Weight and buoyancy

Weight:

\[
\mathbf{W} = (0,\;0,\; +mg) \quad \text{in the body frame with } z \text{ down}
\]

Buoyancy is upward (negative \(z\) in this convention):

\[
\mathbf{B} = (0,\;0,\; -\rho_{water} g \nabla)
\]

where \( \nabla \) is displaced volume (a function of sinkage and heel).

In **full foiling**, the hull is (idealised as) out of the water so \(\nabla \approx 0\), and the vertical equilibrium is effectively “foil vertical force equals weight”. citeturn4view3

#### Hull resistance in displacement / transition modes

A conventional decomposition for hull resistance is:

\[
R_{hull} = R_f + R_{res} + R_{heel} + R_{induced} + \cdots
\]

A key input family for resistance modelling in yacht VPPs is the Delft Systematic Yacht Hull Series, whose experimental results are presented specifically in a way that supports sailing yacht design and velocity prediction use. citeturn10view1 A later review notes that many VPPs rely on DSYHS‑derived regression formulas for bare‑hull resistance prediction. citeturn10view0

For viscous (frictional) resistance, a common baseline is the ITTC‑1957 correlation line:

\[
C_F = \frac{0.075}{(\log_{10} Re - 2)^2}
\]

with Reynolds number \(Re = \frac{V L}{\nu}\). citeturn7view5

Then (for a wetted surface \(S\)):

\[
R_f = \tfrac{1}{2}\rho_{water} V^2 S\, C_F
\]

Residuary resistance \(R_{res}\) is typically obtained from regression/series data (e.g., DSYHS) as a function of hull geometry and Froude number; your VPP will treat it as a callable function \(R_{res}(Fn, \text{hull params}, \phi)\) rather than re‑deriving the full DSYHS regressions. citeturn10view1turn10view0

#### Hydrofoil forces: coefficient view (first step)

For a foil (or foil element) with planform area \(S\), hydrodynamic dynamic pressure is:

\[
q_w = \tfrac{1}{2}\rho_{water} V_{rel}^2
\]

Then:

\[
L_f = q_w\, S\, C_{L,f}(\alpha, Re, \delta_f, \ldots)
\]
\[
D_f = q_w\, S\, C_{D,f}(\alpha, Re, \delta_f, \ldots)
\]

where \(\alpha\) is local angle of attack and \(\delta_f\) could represent flap deflection or rake control.

A useful decomposition of drag is:

\[
C_D = C_{D,profile} + C_{D,induced} + C_{D,extra}
\]

A classical induced‑drag approximation is:

\[
C_{D,induced} = \frac{C_L^2}{\pi\,AR\,e}
\]

where \(AR\) is aspect ratio and \(e\) is an efficiency factor. citeturn7view1

This formula is the *reason* foil span tends to matter strongly in VPP studies: increasing span (for fixed area) increases \(AR\) and reduces induced drag—until viscous/profile and structural penalties dominate.

#### Hydrofoil forces: lifting‑line / VLM view (recommended)

The coefficient view above does not capture:

* Spanwise lift distribution  
* Interaction between multiple lifting surfaces  
* Changes in induced drag with sweep, dihedral/anhedral, leeway inflow  
* Free‑surface cut‑offs in a geometry‑consistent way

For that, you use a lifting‑surface method. A representative “advanced lifting line” implementation for AC75 foils discretises the foil into spanwise segments, represents each segment with a horseshoe vortex system, and uses the vector form of the Kutta–Joukowski law to compute segment forces. citeturn11view2turn1view1

A compact discrete statement consistent with that approach is:

* Unknowns: circulation strengths \( \Gamma_i \) for each segment \(i\).  
* Local velocity at control point \(i\):

\[
\mathbf{V}_i = \mathbf{V}_\infty + \sum_{j=1}^{N} \Gamma_j \, \mathbf{v}_{ji}
\]

where \( \mathbf{v}_{ji} \) is the induced velocity at control point \(i\) per unit circulation of vortex \(j\). citeturn11view2

* Force on segment \(i\) via vector Kutta–Joukowski:

\[
d\mathbf{F}_i = \rho_{water}\,\Gamma_i\, (\mathbf{V}_i \times d\mathbf{l}_i)
\]

where \(d\mathbf{l}_i\) is the bound vortex vector segment. citeturn11view2

To close the system, you relate \(\Gamma_i\) to the *sectional* lift coefficient. For an inviscid thin‑foil linear model:

\[
C_{L,i} = a_0 \, (\alpha_{eff,i} - \alpha_{0,i})
\]

and then enforce consistency between:

\[
dL_i = q_w\, dA_i \, C_{L,i}
\]
and the lift component of \(d\mathbf{F}_i\).

One published approach notes that relating the vortex lifting law to the section lift definition yields a nonlinear system, but for robustness and computational efficiency it can be reduced to a linear system by using a linear lift‑curve slope (i.e., remain in the attached‑flow regime and treat stall via constraints rather than nonlinear solving). citeturn11view2turn11view0

**Viscous integration:** once you have local \(C_{L,i}\) you add profile drag from section polars (tables/response surfaces). In the AC75 study, zero‑lift angle and profile drag are obtained from response surfaces built from viscous XFoil simulations (as a function of flap angle, Reynolds number, lift coefficient, etc.). citeturn1view1turn11view2turn18view0

This “LLM/VLM + viscous polars” split is the core mechanism that gives you both speed and reasonable physics.

#### Free‑surface effects and partial immersion

Foils near the free surface lose lift and can change induced drag characteristics. A published VPP hydrofoil model applies a free‑surface correction using a transformed “mirror” foil (biplane analogy) and applies an applicability condition based on a submerged Froude number:

\[
FN_h = \frac{U}{\sqrt{g h}}
\]

with an additional criterion involving \(h/c\) (submergence to chord). citeturn11view2

For surface‑piercing configurations, the same work cuts off the foil geometry above the waterline so only the submerged portion contributes to forces. citeturn11view2

You would implement this in a VPP by:

1. Computing the instantaneous free‑surface plane relative to the body (from ride height/sink and heel/pitch).  
2. Clipping the foil mesh/segments to retain only submerged parts.  
3. Applying a free‑surface correction factor or mirror‑foil method depending on regime and applicability.

### Righting moment in foiling

In displacement sailing, righting moment is largely hydrostatic (plus crew ballast position). In full foiling, the hull’s hydrostatic stability is no longer available, and the heeling moment must be balanced by foil‑generated righting moment (vertical force acting with a transverse lever arm). citeturn4view3turn16view0

In a 6‑DOF equilibrium VPP this is naturally captured by moment balance:

\[
\sum M_x = 0
\]

where \(M_x\) includes contributions from:

* Aerodynamic side force applied above the waterline  
* Foil lift forces applied off‑centreline (and their moment arms)  
* Weight and ballast/crew CG offsets  
* Any buoyancy moment if the hull is still partially immersed

### Take‑off speed as a constraint (transition modelling)

A practical VPP needs a criterion to decide whether a design can take off (or at least to compute the minimum speed at which foils can support weight). A foiling model in VPP documentation gives a take‑off relationship based on maximum lift coefficient and foil planform area:

\[
C_{L,max} = \frac{W}{\tfrac{1}{2}\rho_{water} v_{takeoff}^2 A_{foil}}
\]

which can be rearranged for take‑off speed:

\[
v_{takeoff} = \sqrt{\frac{W}{\tfrac{1}{2}\rho_{water} A_{foil} C_{L,max}}}
\]

citeturn4view3

In your design‑sweep VPP, this becomes:

* A feasibility constraint: a candidate foil must be capable of reaching \(C_{L}\le C_{L,max}\) at the predicted speed while meeting equilibrium.  
* A mode switch: if the equilibrium solution requires significant buoyancy (hull in water), you are in displacement/semi‑foiling; if buoyancy tends to zero, you are in full foiling.

A robust implementation usually adds continuation logic (solve at neighbouring wind cells/modes using the previous solution as an initial guess) because transition can produce multiple solutions or solver discontinuities. citeturn11view3turn4view3turn2view1

### Numerical solution strategy for the stationary 6‑DOF VPP

#### Unknowns and residuals

Define a vector of unknowns \( \mathbf{x} \) containing state variables and trim variables. A typical minimal foiling‑VPP set might include:

* State: boat speed \(V\), leeway angle \(\lambda\), heel \(\phi\), pitch \(\theta\), ride height/sink \(z\)  
* Trim/control: foil flap or rake setting(s), rudder/elevator setting, depowering (reef/flat), crew lateral position

You then define a residual vector:

\[
\mathbf{R}(\mathbf{x}) =
\begin{bmatrix}
\sum F_x(\mathbf{x})\\
\sum F_y(\mathbf{x})\\
\sum F_z(\mathbf{x})\\
\sum M_x(\mathbf{x})\\
\sum M_y(\mathbf{x})\\
\sum M_z(\mathbf{x})
\end{bmatrix}
\]

and solve:

\[
\mathbf{R}(\mathbf{x}) = \mathbf{0}
\]

This is the equilibrium condition described for 6‑DOF workbenches and hydrofoil VPP implementations. citeturn4view2turn2view1

#### Solver choice

A Newton–Raphson style solver is common for these equilibrium problems (especially when you have reasonably smooth residuals and can compute Jacobians numerically or analytically). citeturn4view2turn10view0

In practice (particularly for design sweeps) you improve robustness by:

* Warm‑starting from nearby conditions (continuation).  
* Bounding variables (e.g., maximum flap, maximum heel, ride height constraints).  
* Using a trust‑region or damped Newton step when residuals are stiff near transition.

#### Speed maximisation (outer optimisation)

Most VPPs want the *fastest* equilibrium state for each wind condition. There are two common formulations:

1. **Nested optimisation:** for each trim setting, solve equilibrium, then pick the trim that yields the maximum speed (grid search or optimiser).  
2. **Constrained optimisation:** directly maximise \(-V\) subject to equilibrium constraints.

Both concepts appear in the VPP literature: classic approaches iterate equilibrium and then adjust trim variables like reef/flat to maximise speed, and more formal treatments describe adding trim variables into the optimisation loop. citeturn17view2turn16view0turn1view3

A practical design‑sweep implementation usually starts with nested optimisation (because it is easier to debug), then migrates to constrained optimisation (Ipopt/cyipopt) once the model is stable and differentiable. citeturn14search1turn14search9turn4view2