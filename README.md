# Qubit States Representation and Measurement Simulator Using Python and Qiskit
**Live demo:** https://qubitstatesimulator-5pdsuve7wgctmemc5gvkbd.streamlit.app
A beginner-level, interactive quantum computing project. It shows how a single
qubit is represented, how the Hadamard gate creates superposition, how
probability amplitudes work, how measurement gives random results, and how
measurement collapses a superposition.

The application is a **Streamlit dashboard** that uses **Qiskit** and the local
**Qiskit Aer simulator**. It runs fully on a normal laptop. No quantum computer
and no API key are needed.

![Overview of the Qubit States Simulator](screenshots/00_overview.png)

---

## 1. What you can do (features)

| # | Feature | What it shows |
|---|---------|---------------|
| 1 | **Initial Qubit State** | The default `|0⟩` state and the `|1⟩` state after an X gate. Shows the circuit, statevector (`α`, `β`) and probabilities. |
| 2 | **Superposition** | The Hadamard (H) gate on `|0⟩` and on `|1⟩`. Shows `(|0⟩ + |1⟩)/√2`, `(|0⟩ − |1⟩)/√2` and the 50% / 50% probabilities. |
| 3 | **Measurement Simulator** | Runs the circuit on the Qiskit Aer simulator for 100, 500, 1000 or 2000 shots. Shows counts, measured %, expected %, and a histogram. |
| 4 | **Quantum State Collapse** | One measurement on a superposition. Shows the state before and after the collapse, with a chart for each. |
| 5 | **Custom Qubit State** | Enter real amplitudes `α` and `β`. The app checks `α² + β² = 1` and shows the state and probabilities. |

Each tab has a circuit diagram, a statevector table, a bar chart, and a short
"What is happening?" explanation.

---

## 2. Project structure

```
qubit_state_simulator/
├── app.py                     # Streamlit dashboard (user interface, 5 tabs)
├── quantum_operations.py      # Qiskit + NumPy logic (circuits, states, measurement)
├── visualization.py           # Matplotlib charts and circuit drawings
├── requirements.txt           # Python packages and tested versions
├── README.md                  # This file
├── .streamlit/
│   └── config.toml            # Blue theme for Streamlit (optional but recommended)
└── screenshots/               # Preview images used in this README
    ├── 00_overview.png
    ├── 01_initial_state.png
    ├── 02_superposition.png
    ├── 03_measurement.png
    ├── 04_collapse.png
    └── 05_custom_state.png
```

---

## 3. How each module works

### `quantum_operations.py` — the quantum logic

This file has all the Qiskit and NumPy code. The app calls these functions; the
functions never call Streamlit.

| Function | What it does |
|----------|--------------|
| `build_circuit(gates, measure=False)` | Builds a one-qubit `QuantumCircuit`. `gates` is a list such as `["H"]` or `["X", "H"]`. If `measure=True`, it adds a measurement into a classical bit. |
| `get_statevector(gates)` | Uses `Statevector.from_instruction()` to get `[α, β]` for the circuit. Example: `["H"]` → `[0.7071, 0.7071]`. |
| `get_probabilities(statevector)` | Returns `[P(0), P(1)] = [|α|², |β|²]` with NumPy. |
| `simulate_measurements(gates, shots)` | Adds a measurement, transpiles for `AerSimulator`, runs `shots` measurements locally, and returns `{"0": count_0, "1": count_1}`. |
| `measure_once(statevector)` | Simulates one measurement. Chooses 0 or 1 at random using `|α|²` and `|β|²` as probabilities, then returns `(outcome, collapsed_statevector)`. |
| `collapse_state(statevector, outcome)` | Returns the state after collapse: `|0⟩ = [1, 0]` or `|1⟩ = [0, 1]`. Raises an error if the outcome has zero probability. |
| `validate_custom_state(alpha, beta)` | Checks that both values are real numbers and that `α² + β² = 1` (with a tolerance of ±0.001 for rounded input). Returns `(is_valid, message)`. |
| `custom_statevector(alpha, beta)` | Returns the normalized statevector for valid custom amplitudes. |
| `format_amplitude`, `state_to_ket`, `state_to_latex`, `outcome_label` | Small text helpers for showing amplitudes, kets like `0.7071|0⟩ + 0.7071|1⟩`, LaTeX, and result labels. |

How the simulator works, step by step (Feature 3):

1. `build_circuit` creates a one-qubit circuit with the chosen gates and a measurement.
2. `transpile(circuit, simulator)` translates the circuit for the Aer simulator.
3. `simulator.run(compiled_circuit, shots=shots)` repeats the experiment `shots` times.
4. `get_counts()` gives the number of times 0 and 1 were measured.

All steps run on the local CPU. Nothing is sent to the internet.

### `visualization.py` — the charts

This file turns numbers into Matplotlib figures. Every function returns a
`matplotlib.figure.Figure`, and `app.py` shows it with `st.pyplot()`.

| Function | What it draws |
|----------|---------------|
| `plot_probabilities(probabilities, title)` | A bar chart of the theoretical probabilities `P(0)` and `P(1)` with percentage labels. |
| `plot_counts(counts, shots, title)` | A bar chart of measured counts with count and percentage labels above each bar. |
| `draw_circuit(circuit)` | A Qiskit circuit diagram using `circuit.draw("mpl")` (Qiskit's Matplotlib drawer). |

The same colors are used in every chart: blue for `|0⟩` and orange for `|1⟩`.

### `app.py` — the dashboard

This file only builds the user interface and calls the other two modules.

- **Page setup:** `st.set_page_config` sets the title, icon and wide layout. A
  small block of CSS adds the gradient header, white explanation cards, blue
  tabs and styled metric boxes.
- **Header and intro:** The title banner and three cards (`Statevector`,
  `Probability`, `Measurement`) introduce the main ideas.
- **Helper functions:** `callout()`, `render_circuit()`, `render_state()`,
  `render_state_table()` and `render_probability_chart()` avoid repeating the
  same layout code in all five tabs.
- **Five tabs:** One tab for each feature. Widgets (radio buttons, select boxes,
  number inputs, buttons) collect the user's choices.
- **Session state:** `st.session_state["f3_result"]` keeps the last measurement
  result so it stays on screen after the next interaction.
  `st.session_state["f4_result"]` keeps the last collapse result.

### `.streamlit/config.toml` — theme

Sets the blue primary color and a light background so buttons, radio buttons
and highlights match the dashboard. Streamlit reads this file when you run the
app from the project folder. Without it the app still works, but the accent
color is the Streamlit default red.

### `requirements.txt` — packages

Lists Qiskit, Qiskit Aer, NumPy, Matplotlib, Streamlit and `pylatexenc`.
`pylatexenc` is a small helper that Qiskit's Matplotlib circuit drawer needs.

---

## 4. Requirements

- Python 3.10 or newer (tested with Python 3.12)
- pip
- Internet access only for the first `pip install`
- Tested versions:
  - Qiskit 2.4.2
  - Qiskit Aer 0.18.4
  - NumPy 2.5.5
  - Matplotlib 3.11.2
  - Streamlit 1.69.0
  - pylatexenc 2.10

No GPU, no IBM Quantum account, no token and no paid service are required.

---

## 5. Installation

Open a terminal in the `qubit_state_simulator` folder and run:

```bash
cd qubit_state_simulator

# 1. Create a virtual environment (recommended)
python -m venv .venv

# 2. Activate it
#    Windows (PowerShell):
.venv\Scripts\Activate.ps1
#    Windows (Command Prompt):
.venv\Scripts\activate.bat
#    macOS / Linux:
source .venv/bin/activate

# 3. Install the packages
pip install -r requirements.txt
```

> **Important version note:** Qiskit 2.5.x and 2.6.x can crash with a
> segmentation fault when Streamlit reruns the script in a new thread.
> `requirements.txt` pins `qiskit>=2.4.2,<2.5`, which was tested and works.
> Do not upgrade Qiskit to 2.5 or 2.6 for this project until the crash is fixed
> in Qiskit.

---

## 6. How to run the app

From the `qubit_state_simulator` folder, with the virtual environment active:

```bash
streamlit run app.py
```

If the `streamlit` command is not found, use:

```bash
python -m streamlit run app.py
```

Streamlit starts a local web server and opens the dashboard in your browser at
`http://localhost:8501`. If the port is busy, use another port:

```bash
streamlit run app.py --server.port 8502
```

To stop the app, press `Ctrl + C` in the terminal.

---

## 7. How to demonstrate each feature

### Feature 1 · Initial Qubit State

![Initial state tab](screenshots/01_initial_state.png)

1. Open the **1 · Initial State** tab. The default state is `|0⟩`.
2. Point out the circuit (one qubit, no gates), the statevector
   `|ψ⟩ = 1.0000|0⟩` and the table: `α = 1.0000`, `β = 0.0000`.
3. Point out the metrics: `P(measure 0) = 100.00%`, `P(measure 1) = 0.00%`.
4. Select **|1⟩ · X gate applied to |0⟩**.
5. Show that the circuit now has an X gate, the state is
   `|ψ⟩ = 0.0000|0⟩ + 1.0000|1⟩`, and the probabilities changed to
   `0.00%` and `100.00%`.
6. Read the "What is happening?" box: the X gate works like a NOT gate.

**Expected output**

| Choice | Statevector `[α, β]` | P(0) | P(1) |
|--------|----------------------|------|------|
| `|0⟩` (default) | `[1.0000, 0.0000]` | 100% | 0% |
| X gate applied | `[0.0000, 1.0000]` | 0% | 100% |

### Feature 2 · Superposition

![Superposition tab](screenshots/02_superposition.png)

1. Open the **2 · Superposition** tab. The default is **H on |0⟩**.
2. Show the state `|ψ⟩ = 0.7071|0⟩ + 0.7071|1⟩`. Both amplitudes are
   `1/√2 ≈ 0.7071`.
3. Show the probabilities: `|α|² = 0.5` and `|β|² = 0.5`, so both outcomes
   have a 50% chance.
4. Select **|1⟩** as the base state. The circuit now has an X gate then an H
   gate. The state becomes `|ψ⟩ = 0.7071|0⟩ − 0.7071|1⟩` (the minus state).
5. Show that the probabilities are still 50% / 50%, because `|−0.7071|² = 0.5`.
6. Explain that one measurement gives only one result, 0 or 1, and you cannot
   predict which one.

**Expected output**

| Circuit | Statevector `[α, β]` | P(0) | P(1) |
|---------|----------------------|------|------|
| H on `|0⟩` | `[0.7071, 0.7071]` | 50% | 50% |
| X then H | `[0.7071, −0.7071]` | 50% | 50% |

### Feature 3 · Measurement Simulator

![Measurement tab](screenshots/03_measurement.png)

1. Open the **3 · Measurement** tab.
2. Keep **Superposition · H on |0⟩** and choose **1000** shots.
3. Click **Run measurement**. The app runs the circuit on the Qiskit Aer
   simulator and shows:
   - the circuit with an H gate and a measurement symbol,
   - a table with counts, measured % and expected %,
   - a histogram of the counts.
4. Read the "What is happening?" box. The counts are near 500 and 500, but not
   exactly equal.
5. Click **Run measurement** again. Show that the numbers change each time.
6. Change the state to **|0⟩ · default state**. Every shot gives 0 (100%).
   Then try **|1⟩ · X on |0⟩**. Every shot gives 1 (100%).
7. Optional: run the superposition with **100** shots and then with **2000**
   shots. More shots give a result closer to 50% / 50%.

**Expected output**

- `|0⟩`: 1000 shots → `{"0": 1000, "1": 0}` (always deterministic).
- `|1⟩`: 1000 shots → `{"0": 0, "1": 1000}`.
- Superposition, 2000 shots (one real test run):
  `{"0": 992, "1": 1008}` → 49.6% and 50.4%.
- Superposition, 1000 shots (one real test run):
  `{"0": 528, "1": 472}` → 52.8% and 47.2%.

The exact numbers change on every run because each shot is random. The
expected percentages are always 50.00% and 50.00% for a superposition.

### Feature 4 · Quantum State Collapse

![Collapse tab](screenshots/04_collapse.png)

1. Open the **4 · Collapse** tab. The qubit is prepared in
   `(|0⟩ + |1⟩)/√2` by the H gate.
2. Show the "State before measurement" section: both amplitudes are 0.7071 and
   both probabilities are 50%.
3. Click **Measure the qubit now**.
   - The app gives one random outcome: 0 or 1.
   - A green box says: "Measurement outcome: 1 → the state collapsed to |1⟩".
   - The **Before** column shows the superposition and the 50% / 50% chart.
   - The **After** column shows `|ψ⟩ = 0.0000|0⟩ + 1.0000|1⟩` (or the matching
     state for outcome 0) and a chart with 100% for the measured outcome.
4. Click **Measure the qubit now** again. Each click prepares a new
   superposition and measures it once. Click it several times and collect both
   0 and 1 results.
5. Select the minus superposition **H on |1⟩** and repeat. The outcome is still
   random with 50% / 50% probability.
6. Explain the key idea of collapse: if you measure the same qubit a second
   time, you get the same result with 100% probability. The superposition is
   gone; to get a random result again, you must prepare a new superposition.

**Expected output**

| Stage | Statevector | P(0) | P(1) |
|-------|-------------|------|------|
| Before measurement | `[0.7071, 0.7071]` | 50% | 50% |
| After measuring 0 | `[1.0000, 0.0000]` | 100% | 0% |
| After measuring 1 | `[0.0000, 1.0000]` | 0% | 100% |

### Feature 5 · Custom Qubit State

![Custom state tab](screenshots/05_custom_state.png)

1. Open the **5 · Custom State** tab. The defaults are `α = 0.6`, `β = 0.8`.
2. Show the green message: `Valid state: α² + β² = 1.0000 ≈ 1.`
3. Show the state `|ψ⟩ = 0.6000|0⟩ + 0.8000|1⟩`, the state-preparation circuit,
   and the probabilities: `36.00%` for 0 and `64.00%` for 1
   (`0.6² = 0.36`, `0.8² = 0.64`).
4. Test an invalid state: type `α = 0.5` and `β = 0.5`.
   A red error appears: `Invalid state: α² + β² = 0.5000, but it must be 1 ...`.
5. Try these valid examples:
   - `α = 0.7071`, `β = 0.7071` → 50% / 50%. The app says it normalizes the
     state to exactly 1, because `0.7071` is a rounded value.
   - `α = 1.0`, `β = 0.0` → 100% / 0% (`|0⟩`).
   - `α = 0.0`, `β = 1.0` → 0% / 100% (`|1⟩`).
   - `α = −0.8`, `β = 0.6` → 64% / 36%. Negative amplitudes are allowed; the
     probability uses the square of the amplitude.

**Expected output**

| Input | Result | P(0) | P(1) |
|-------|--------|------|------|
| `α = 0.6`, `β = 0.8` | Valid | 36% | 64% |
| `α = 0.5`, `β = 0.5` | Error: `α² + β² = 0.5` | – | – |
| `α = 0.7071`, `β = 0.7071` | Valid (normalized) | 50% | 50% |
| `α = −0.8`, `β = 0.6` | Valid | 64% | 36% |

---

## 8. Quick theory recap

| Idea | Formula |
|------|---------|
| Qubit state | `|ψ⟩ = α|0⟩ + β|1⟩` |
| Normalization | `|α|² + |β|² = 1` |
| Measurement probability | `P(0) = |α|²`, `P(1) = |β|²` |
| X gate | `X|0⟩ = |1⟩`, `X|1⟩ = |0⟩` |
| Hadamard gate | `H|0⟩ = (|0⟩ + |1⟩)/√2`, `H|1⟩ = (|0⟩ − |1⟩)/√2` |
| Collapse | After measuring 0 the state is `|0⟩`; after measuring 1 the state is `|1⟩` |

---

## 9. Troubleshooting

| Problem | Fix |
|---------|-----|
| `MissingOptionalLibraryError: ... 'pylatexenc' ...` | Run `pip install pylatexenc` (it is already in `requirements.txt`). |
| The server crashes with `Segmentation fault` when you click a button | You have Qiskit 2.5.x or 2.6.x installed. Run `pip install "qiskit>=2.4.2,<2.5"` and restart Streamlit. |
| `streamlit: command not found` | Use `python -m streamlit run app.py`, or activate the virtual environment first. |
| Port 8501 is already in use | Run `streamlit run app.py --server.port 8502`. |
| The accent color is red instead of blue | Start Streamlit from inside the `qubit_state_simulator` folder so `.streamlit/config.toml` is found. |
| `ModuleNotFoundError: No module named 'qiskit'` | Activate the virtual environment and run `pip install -r requirements.txt`. |
| `streamlit` keeps asking for an email on first start | Press Enter when asked, or start with `streamlit run app.py --browser.gatherUsageStats false`. |

---

## 10. Testing notes

The project was checked with the following tests before delivery:

- **Core logic tests:** statevectors for `[]`, `["X"]`, `["H"]`, `["X", "H"]`;
  probabilities; simulator counts for deterministic and superposition states
  (sum of counts equals shots); collapse for both outcomes; custom-state
  validation for valid, invalid, rounded and negative inputs; text formatting;
  all charts and circuit drawings saved as images without errors.
- **Headless UI test:** Streamlit's `AppTest` ran `app.py` and interacted with
  all five tabs: radio buttons, select boxes, **Run measurement**,
  **Measure the qubit now**, valid and invalid custom amplitudes.
- **Real browser test:** The app was started with `streamlit run app.py` and
  every tab was used in a browser. Example results: 2000 shots on the
  superposition gave 992 zeros (49.6%) and 1008 ones (50.4%); a collapse
  measurement of `(|0⟩ + |1⟩)/√2` gave outcome 1 and collapsed to `|1⟩`;
  custom state `α = −0.8`, `β = 0.6` gave 64% / 36%.

These checks found and fixed one important issue: newer Qiskit versions
(2.5.x and 2.6.x) crash inside Streamlit reruns. The project therefore pins
`qiskit>=2.4.2,<2.5`.

---

## 11. References

- Qiskit documentation: <https://docs.quantum.ibm.com/>
- Qiskit Aer simulator: <https://qiskit.github.io/qiskit-aer/>
- Streamlit documentation: <https://docs.streamlit.io/>
- Matplotlib documentation: <https://matplotlib.org/stable/>
- Nielsen, M. A., & Chuang, I. L. (2010). *Quantum Computation and Quantum
  Information* (10th anniversary ed.). Cambridge University Press.
