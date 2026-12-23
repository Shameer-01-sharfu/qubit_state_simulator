"""Streamlit dashboard: Qubit States Representation and Measurement Simulator.

Run this app with:
    streamlit run app.py

The app has five tabs, one for each experiment:
    1. Initial Qubit State
    2. Superposition with the Hadamard gate
    3. Measurement Simulator
    4. Quantum State Collapse
    5. Custom Qubit State

All quantum calculations live in quantum_operations.py.
All charts and circuit drawings live in visualization.py.
"""

import streamlit as st
from qiskit import QuantumCircuit

import quantum_operations as qo
import visualization as viz

# ---------------------------------------------------------------------------
# Page settings and style
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Qubit States Simulator",
    page_icon="⚛️",
    layout="wide",
)

CUSTOM_CSS = """
<style>
.stApp {
    background: linear-gradient(180deg, #f8fafc 0%, #eef2ff 100%);
}
.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1150px;
}
.hero {
    background: linear-gradient(120deg, #1d4ed8 0%, #4338ca 55%, #7c3aed 100%);
    border-radius: 18px;
    padding: 1.9rem 2.2rem;
    color: #ffffff;
    margin-bottom: 1.1rem;
    box-shadow: 0 10px 30px rgba(37, 99, 235, 0.25);
}
.hero .tag {
    display: inline-block;
    font-size: 0.76rem;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    background: rgba(255, 255, 255, 0.18);
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
    margin-bottom: 0.75rem;
}
.hero h1 {
    color: #ffffff;
    font-size: 2.05rem;
    line-height: 1.22;
    margin: 0 0 0.45rem 0;
    padding: 0;
    font-weight: 700;
}
.hero p {
    margin: 0;
    font-size: 1.02rem;
    color: #e0e7ff;
}
.callout {
    background: #ffffff;
    border: 1px solid #dbeafe;
    border-left: 5px solid #2563eb;
    border-radius: 12px;
    padding: 0.85rem 1.05rem;
    font-size: 0.98rem;
    line-height: 1.55;
    color: #1e293b;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
}
.outcome {
    background: #ecfdf5;
    border: 1px solid #6ee7b7;
    border-left: 5px solid #10b981;
    border-radius: 12px;
    padding: 0.85rem 1.05rem;
    font-size: 1.02rem;
    color: #064e3b;
    margin-bottom: 0.4rem;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 0.3rem;
    border-bottom: 1px solid #dbe3ef;
    flex-wrap: wrap;
}
.stTabs [data-baseweb="tab"] {
    background: #ffffff;
    border: 1px solid #dbe3ef;
    border-bottom: none;
    border-radius: 10px 10px 0 0;
    padding: 0.45rem 0.85rem;
    font-weight: 600;
    color: #334155;
}
.stTabs [aria-selected="true"] {
    background: #2563eb !important;
    color: #ffffff !important;
}
.stTabs [aria-selected="true"] p {
    color: #ffffff !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none;
}
div[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 0.65rem 0.85rem;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
}
div[data-testid="stMetricValue"] {
    color: #1d4ed8;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Reusable display helpers
# ---------------------------------------------------------------------------
def callout(html_text):
    """Show a highlighted explanation box."""
    st.markdown(f'<div class="callout">{html_text}</div>', unsafe_allow_html=True)


def render_circuit(circuit, caption=None):
    """Show a quantum circuit diagram."""
    with viz.PLOT_LOCK:
        st.pyplot(viz.draw_circuit(circuit))
    if caption:
        st.caption(caption)


def render_probability_chart(probabilities, title):
    """Show a bar chart of theoretical probabilities."""
    with viz.PLOT_LOCK:
        st.pyplot(viz.plot_probabilities(probabilities, title=title))


def render_state_table(statevector):
    """Show amplitudes and probabilities as a small table."""
    alpha, beta = statevector
    p0, p1 = qo.get_probabilities(statevector)
    st.dataframe(
        {
            "Basis state": ["|0⟩", "|1⟩"],
            "Amplitude (α or β)": [
                f"α = {qo.format_amplitude(alpha)}",
                f"β = {qo.format_amplitude(beta)}",
            ],
            "Probability |amplitude|²": [
                f"{p0:.4f}  ({p0 * 100:.1f}%)",
                f"{p1:.4f}  ({p1 * 100:.1f}%)",
            ],
        },
        hide_index=True,
        width="stretch",
    )


def render_state(statevector, show_chart=True, chart_title="Theoretical measurement probabilities"):
    """Show the ket, the probability metrics, the table and (optionally) a chart."""
    p0, p1 = qo.get_probabilities(statevector)
    st.latex(rf"|\psi\rangle = {qo.state_to_latex(statevector)}")

    col0, col1 = st.columns(2)
    col0.metric("P(measure 0) = |α|²", f"{p0 * 100:.2f}%")
    col1.metric("P(measure 1) = |β|²", f"{p1 * 100:.2f}%")

    render_state_table(statevector)
    if show_chart:
        render_probability_chart((p0, p1), chart_title)


# ---------------------------------------------------------------------------
# Header and introduction
# ---------------------------------------------------------------------------
st.markdown(
    """
<div class="hero">
  <div class="tag">Quantum Computing · Beginner Lab</div>
  <h1>Qubit States: Representation &amp; Measurement</h1>
  <p>Explore |0⟩, |1⟩, superposition, probability amplitudes and state collapse
  with a real Qiskit simulator that runs on your own computer.</p>
</div>
""",
    unsafe_allow_html=True,
)

intro_col1, intro_col2, intro_col3 = st.columns(3, gap="medium")
with intro_col1:
    callout(
        "<strong>Statevector</strong><br>"
        "A qubit state is written as α|0⟩ + β|1⟩. "
        "The numbers α and β are called probability amplitudes."
    )
with intro_col2:
    callout(
        "<strong>Probability</strong><br>"
        "The chance to measure 0 is |α|². The chance to measure 1 is |β|². "
        "The two probabilities always add to 100%."
    )
with intro_col3:
    callout(
        "<strong>Measurement</strong><br>"
        "A measurement gives one result, 0 or 1, and collapses the "
        "superposition into the matching basis state."
    )

st.write("")
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "1 · Initial State",
        "2 · Superposition",
        "3 · Measurement",
        "4 · Collapse",
        "5 · Custom State",
    ]
)


# ---------------------------------------------------------------------------
# Feature 1: Initial Qubit State
# ---------------------------------------------------------------------------
with tab1:
    st.subheader("Feature 1 · Initial Qubit State")
    st.write(
        "A qubit is the basic unit of quantum information. In this lab it has two "
        "basis states: |0⟩ and |1⟩. Every Qiskit qubit starts in |0⟩. The X gate "
        "flips it to |1⟩. Choose a state to see its circuit, statevector and "
        "measurement probabilities."
    )
    choice = st.radio(
        "Choose the qubit state",
        ["|0⟩  ·  default state", "|1⟩  ·  X gate applied to |0⟩"],
        horizontal=True,
        key="f1_choice",
    )
    is_one = choice.startswith("|1⟩")
    gates = ["X"] if is_one else []
    state = qo.get_statevector(gates)

    left, right = st.columns([1, 1.25], gap="large")
    with left:
        st.markdown("##### Quantum circuit")
        if is_one:
            render_circuit(
                qo.build_circuit(gates),
                "The X gate flips the qubit from |0⟩ to |1⟩.",
            )
        else:
            render_circuit(
                qo.build_circuit(gates),
                "No gate is applied: the qubit stays in |0⟩.",
            )
    with right:
        st.markdown("##### Statevector and probabilities")
        render_state(state, show_chart=False)

    chart_col, text_col = st.columns([1.05, 1], gap="large")
    with chart_col:
        p0, p1 = qo.get_probabilities(state)
        render_probability_chart((p0, p1), "Measurement probabilities")
    with text_col:
        st.markdown("##### What is happening?")
        if is_one:
            callout(
                "The X gate flipped the qubit from |0⟩ to |1⟩. Now α = 0 and β = 1. "
                "A measurement gives 1 with 100% probability and never gives 0. "
                "The X gate works like a NOT gate on a classical bit."
            )
        else:
            callout(
                "This is the default state of every Qiskit qubit. Now α = 1 and β = 0. "
                "A measurement gives 0 with 100% probability and never gives 1. "
                "The state stays |0⟩ after the measurement."
            )


# ---------------------------------------------------------------------------
# Feature 2: Superposition
# ---------------------------------------------------------------------------
with tab2:
    st.subheader("Feature 2 · Superposition with the Hadamard Gate")
    st.write(
        "The Hadamard (H) gate puts a basis state into a superposition. The qubit "
        "is then in both |0⟩ and |1⟩, each with an amplitude of about 0.7071. "
        "Choose the base state that enters the H gate."
    )
    base = st.radio(
        "Base state before the H gate",
        ["|0⟩", "|1⟩"],
        horizontal=True,
        key="f2_base",
    )
    gates = ["H"] if base == "|0⟩" else ["X", "H"]
    state = qo.get_statevector(gates)

    left, right = st.columns([1, 1.25], gap="large")
    with left:
        st.markdown("##### Quantum circuit")
        render_circuit(qo.build_circuit(gates))
    with right:
        st.markdown("##### Statevector and probabilities")
        render_state(state, show_chart=False)

    chart_col, text_col = st.columns([1.05, 1], gap="large")
    with chart_col:
        p0, p1 = qo.get_probabilities(state)
        render_probability_chart((p0, p1), "Measurement probabilities in superposition")
    with text_col:
        st.markdown("##### What is happening?")
        if base == "|0⟩":
            callout(
                "H on |0⟩ gives (|0⟩ + |1⟩) / √2. The amplitudes α and β are both "
                "1/√2 ≈ 0.7071. The probabilities are |α|² = 0.5 and |β|² = 0.5. "
                "One measurement gives 0 or 1 at random, each with 50% probability. "
                "You cannot predict the result of one measurement."
            )
        else:
            callout(
                "H on |1⟩ gives (|0⟩ − |1⟩) / √2. The minus sign is called the "
                "relative phase. The probabilities do not change, because "
                "|−0.7071|² = 0.5. One measurement still gives 0 or 1 with 50% "
                "probability each."
            )


# ---------------------------------------------------------------------------
# Feature 3: Measurement Simulator
# ---------------------------------------------------------------------------
with tab3:
    st.subheader("Feature 3 · Measurement Simulator")
    st.write(
        "A quantum measurement gives one classical result: 0 or 1. To see the "
        "probabilities, we repeat the same experiment many times. Each repeat is "
        "called a shot. The Qiskit Aer simulator runs all shots on this computer, "
        "so no quantum computer or API key is needed."
    )
    MEASURE_STATES = {
        "|0⟩  ·  default state (expected: 100% zero)": [],
        "|1⟩  ·  X on |0⟩ (expected: 100% one)": ["X"],
        "Superposition  ·  H on |0⟩ (expected: 50% / 50%)": ["H"],
        "Minus superposition  ·  H on |1⟩ (expected: 50% / 50%)": ["X", "H"],
    }

    select_col, shots_col = st.columns([1.5, 1], gap="large")
    with select_col:
        state_label = st.selectbox(
            "Qubit state to measure",
            list(MEASURE_STATES),
            key="f3_state",
        )
    with shots_col:
        shots = st.selectbox(
            "Number of shots",
            qo.SHOT_OPTIONS,
            index=2,
            key="f3_shots",
        )

    gates = MEASURE_STATES[state_label]
    if st.button("Run measurement", type="primary", key="f3_run"):
        counts = qo.simulate_measurements(gates, shots)
        st.session_state["f3_result"] = {
            "state_label": state_label,
            "shots": int(shots),
            "gates": gates,
            "counts": counts,
        }

    result = st.session_state.get("f3_result")
    if result is None:
        st.info("Choose a state and a number of shots, then click **Run measurement**.")
    else:
        res_label = result["state_label"]
        res_shots = result["shots"]
        res_gates = result["gates"]
        counts = result["counts"]
        p0, p1 = qo.get_probabilities(qo.get_statevector(res_gates))
        c0 = counts.get("0", 0)
        c1 = counts.get("1", 0)
        m0 = 100.0 * c0 / res_shots
        m1 = 100.0 * c1 / res_shots

        st.markdown(f"##### Results · {res_label} · {res_shots} shots")
        if res_label != state_label or res_shots != int(shots):
            st.caption(
                "These results are from your last run. "
                "Click Run measurement to run again with the current settings."
            )

        left, right = st.columns([1, 1.15], gap="large")
        with left:
            st.markdown("**Circuit with measurement**")
            render_circuit(qo.build_circuit(res_gates, measure=True))
            st.dataframe(
                {
                    "Outcome": ["|0⟩", "|1⟩"],
                    "Count": [c0, c1],
                    "Measured %": [f"{m0:.2f}%", f"{m1:.2f}%"],
                    "Expected %": [f"{p0 * 100:.2f}%", f"{p1 * 100:.2f}%"],
                },
                hide_index=True,
                width="stretch",
            )
        with right:
            st.markdown("**Measurement histogram**")
            with viz.PLOT_LOCK:
                st.pyplot(viz.plot_counts(counts, res_shots))

        st.markdown("##### What is happening?")
        if p0 > 0.999:
            callout(
                f"Every shot gave the result 0: {c0} out of {res_shots} "
                f"({m0:.1f}%). This matches the expected 100%. The state |0⟩ is "
                "not a superposition, so the result is the same every time."
            )
        elif p1 > 0.999:
            callout(
                f"Every shot gave the result 1: {c1} out of {res_shots} "
                f"({m1:.1f}%). This matches the expected 100%. The state |1⟩ is "
                "not a superposition, so the result is the same every time."
            )
        else:
            callout(
                f"Outcome 0 came {c0} times ({m0:.1f}%) and outcome 1 came {c1} "
                f"times ({m1:.1f}%). The expected values are 50% and 50%. The "
                "measured values are close, but not exact, because each shot is "
                "random. With more shots, the result gets closer to 50% / 50%. "
                "Click Run measurement again and compare."
            )


# ---------------------------------------------------------------------------
# Feature 4: Quantum State Collapse
# ---------------------------------------------------------------------------
with tab4:
    st.subheader("Feature 4 · Quantum State Collapse")
    st.write(
        "A superposition is fragile. When you measure the qubit, you get a single "
        "result: 0 or 1. The state then collapses into the matching basis state "
        "and the superposition disappears. Look at the state before and after "
        "one measurement."
    )
    COLLAPSE_STATES = {
        "(|0⟩ + |1⟩) / √2  ·  H on |0⟩": ["H"],
        "(|0⟩ − |1⟩) / √2  ·  H on |1⟩": ["X", "H"],
    }
    choice = st.radio(
        "Superposition before measurement",
        list(COLLAPSE_STATES),
        horizontal=True,
        key="f4_state",
    )
    gates = COLLAPSE_STATES[choice]
    before = qo.get_statevector(gates)

    left, right = st.columns([1, 1.25], gap="large")
    with left:
        st.markdown("##### Circuit that prepares the superposition")
        render_circuit(qo.build_circuit(gates))
    with right:
        st.markdown("##### State before measurement")
        render_state(before, show_chart=False)

    if st.button("Measure the qubit now", type="primary", key="f4_measure"):
        outcome, after = qo.measure_once(before)
        st.session_state["f4_result"] = {
            "choice": choice,
            "before": before,
            "outcome": outcome,
            "after": after,
        }

    result = st.session_state.get("f4_result")
    if result is None:
        st.info(
            "The qubit is ready in a superposition. Click **Measure the qubit now** "
            "to measure it once and see the collapse."
        )
    elif result["choice"] == choice:
        outcome = result["outcome"]
        after = result["after"]
        before_state = result["before"]
        label_after = qo.outcome_label(outcome)

        st.markdown("##### Result of the measurement")
        st.markdown(
            f'<div class="outcome">Measurement outcome: <strong>{outcome}</strong> '
            f"&nbsp;→&nbsp; the state collapsed to <strong>{label_after}</strong></div>",
            unsafe_allow_html=True,
        )

        col_before, col_after = st.columns(2, gap="large")
        with col_before:
            st.markdown("**Before measurement · superposition**")
            st.latex(rf"|\psi_{{\text{{before}}}}\rangle = {qo.state_to_latex(before_state)}")
            b0, b1 = qo.get_probabilities(before_state)
            render_probability_chart((b0, b1), "Before: probabilities were 50% / 50%")
            render_state_table(before_state)
        with col_after:
            st.markdown(f"**After measurement · collapsed to {label_after}**")
            st.latex(rf"|\psi_{{\text{{after}}}}\rangle = {qo.state_to_latex(after)}")
            a0, a1 = qo.get_probabilities(after)
            render_probability_chart(
                (a0, a1),
                f"After: measuring {outcome} again has probability 100%",
            )
            render_state_table(after)

        st.markdown("##### What is happening?")
        callout(
            f"Before the measurement, α and β were both about 0.7071 and the qubit "
            f"was in a superposition. The measurement gave outcome {outcome}, so the "
            f"state collapsed to {label_after}. If you measure the same qubit again "
            f"now, you get {outcome} with 100% probability. The superposition is "
            "lost. The button prepares a new superposition each time, so click it "
            "again to see another random result. Try it a few times to see both 0 and 1."
        )
    else:
        st.info(
            "You changed the prepared state. Click **Measure the qubit now** to "
            "measure the new superposition."
        )


# ---------------------------------------------------------------------------
# Feature 5: Custom Qubit State
# ---------------------------------------------------------------------------
with tab5:
    st.subheader("Feature 5 · Custom Qubit State")
    st.write(
        "Build your own quantum state α|0⟩ + β|1⟩ with real amplitudes α and β. "
        "A valid state must be normalized: α² + β² = 1. The measurement "
        "probabilities are |α|² and |β|²."
    )
    input_col1, input_col2 = st.columns(2, gap="large")
    alpha = input_col1.number_input(
        "Amplitude α  (for |0⟩)",
        value=0.6,
        step=0.01,
        format="%.4f",
        key="f5_alpha",
    )
    beta = input_col2.number_input(
        "Amplitude β  (for |1⟩)",
        value=0.8,
        step=0.01,
        format="%.4f",
        key="f5_beta",
    )

    is_valid, message = qo.validate_custom_state(alpha, beta)

    if is_valid:
        state = qo.custom_statevector(alpha, beta)
        st.success(message)

        left, right = st.columns([1, 1.25], gap="large")
        with left:
            st.markdown("##### Quantum circuit")
            circuit = QuantumCircuit(1)
            circuit.initialize(state, 0)
            render_circuit(
                circuit,
                "The simulator prepares your amplitudes with a state-preparation instruction.",
            )
        with right:
            st.markdown("##### Statevector and probabilities")
            render_state(state, show_chart=False)

        chart_col, text_col = st.columns([1.05, 1], gap="large")
        with chart_col:
            p0, p1 = qo.get_probabilities(state)
            render_probability_chart((p0, p1), "Your measurement probabilities")
        with text_col:
            st.markdown("##### What is happening?")
            callout(
                f"Your state is {qo.state_to_ket(state)}. "
                f"α² = {p0:.4f} and β² = {p1:.4f}. "
                f"A measurement gives 0 with {p0 * 100:.1f}% probability and 1 with "
                f"{p1 * 100:.1f}% probability. The two probabilities add to 100%."
            )
    else:
        st.error(message)
        st.markdown("**Try these examples:**")
        st.markdown(
            "- α = 0.6, β = 0.8 → probabilities 0.36 and 0.64 (36% and 64%)\n"
            "- α = 0.7071, β = 0.7071 → equal superposition (about 50% and 50%)\n"
            "- α = 1.0, β = 0.0 → the |0⟩ state (100% chance of 0)\n"
            "- α = 0.0, β = 1.0 → the |1⟩ state (100% chance of 1)\n"
            "- α = −0.8, β = 0.6 → negative amplitudes are allowed; the probability uses the square"
        )


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.caption(
    "Built with Python, Qiskit, NumPy, Matplotlib and Streamlit. "
    "All simulations run locally with the Qiskit Aer simulator. "
    "No quantum computer and no API key are needed."
)