"""Quantum operations for the Qubit States Simulator.

This module contains all Qiskit and NumPy logic. It has no user interface code.
The Streamlit app imports this module to build circuits, get statevectors,
simulate measurements and validate custom qubit states.

Conventions used in this project:
    |0> = [1, 0]   and   |1> = [0, 1]
    |psi> = alpha * |0> + beta * |1>
    P(measure 0) = |alpha|^2,  P(measure 1) = |beta|^2
"""

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator

# Number of shots offered in the Measurement Simulator.
SHOT_OPTIONS = (100, 500, 1000, 2000)

# Two amplitudes that are rounded to 4 decimal places can be off by about
# 0.0003, so we allow a small tolerance when checking alpha^2 + beta^2 = 1.
NORMALIZATION_TOLERANCE = 1e-3


def build_circuit(gates=None, measure=False):
    """Build a one-qubit QuantumCircuit from a list of gate names.

    Args:
        gates: List of gate names, for example [] , ["X"] , ["H"] or ["X", "H"].
               Supported gates are "X" (bit flip) and "H" (Hadamard).
        measure: If True, add a measurement of the qubit into a classical bit.

    Returns:
        A qiskit.QuantumCircuit with one qubit.

    Raises:
        ValueError: If an unknown gate name is given.
    """
    gates = list(gates or [])
    circuit = QuantumCircuit(1, 1) if measure else QuantumCircuit(1)

    for name in gates:
        gate = str(name).upper()
        if gate == "X":
            circuit.x(0)
        elif gate == "H":
            circuit.h(0)
        else:
            raise ValueError(f"Unknown gate: {name!r}. Only 'X' and 'H' are supported.")

    if measure:
        circuit.measure(0, 0)

    return circuit


def get_statevector(gates=None):
    """Return the statevector [alpha, beta] of a circuit made from gates.

    The statevector is calculated locally with qiskit.quantum_info.Statevector.
    Example: get_statevector(["H"]) returns [0.7071, 0.7071].
    """
    circuit = build_circuit(gates, measure=False)
    return Statevector.from_instruction(circuit).data


def get_probabilities(statevector):
    """Return the measurement probabilities [P(0), P(1)].

    Each probability is the squared size of an amplitude:
        P(0) = |alpha|^2 ,  P(1) = |beta|^2
    """
    probabilities = np.abs(np.asarray(statevector, dtype=complex)) ** 2
    return np.real_if_close(probabilities).astype(float)


def simulate_measurements(gates=None, shots=1000):
    """Run a circuit on the local Qiskit Aer simulator and count the results.

    Args:
        gates: List of gate names that prepare the qubit state.
        shots: How many times the circuit is measured. Must be 1 or more.

    Returns:
        A dictionary with the number of times 0 and 1 were measured:
        {"0": count_0, "1": count_1}
    """
    shots = int(shots)
    if shots < 1:
        raise ValueError("The number of shots must be at least 1.")

    circuit = build_circuit(gates, measure=True)
    simulator = AerSimulator()
    compiled_circuit = transpile(circuit, simulator)
    counts = simulator.run(compiled_circuit, shots=shots).result().get_counts()

    # Aer returns keys such as "0" and "1". We read the last bit to be safe.
    results = {"0": 0, "1": 0}
    for bitstring, count in counts.items():
        results[str(bitstring).replace(" ", "")[-1]] += int(count)

    return results


def collapse_state(statevector, outcome):
    """Return the statevector after a measurement with the given outcome.

    Quantum measurement collapses the superposition. After measuring 0 the
    state is |0> = [1, 0]. After measuring 1 the state is |1> = [0, 1].

    Raises:
        ValueError: If the outcome is not 0 or 1, or if the outcome has
                    zero probability for this state.
    """
    try:
        outcome = int(outcome)
    except (TypeError, ValueError) as error:
        raise ValueError("The measurement outcome must be 0 or 1.") from error

    if outcome not in (0, 1):
        raise ValueError("The measurement outcome must be 0 or 1.")

    if get_probabilities(statevector)[outcome] <= 1e-12:
        raise ValueError(f"Outcome {outcome} has zero probability for this state.")

    collapsed = np.zeros(2, dtype=complex)
    collapsed[outcome] = 1.0
    return collapsed


def measure_once(statevector):
    """Simulate one measurement of a state.

    The outcome is chosen at random with probability |alpha|^2 for 0 and
    |beta|^2 for 1. The state then collapses to the matching basis state.

    Returns:
        A tuple (outcome, collapsed_statevector).
    """
    probabilities = get_probabilities(statevector)
    total = probabilities.sum()
    if total <= 0:
        raise ValueError("The statevector cannot be the zero vector.")
    probabilities = probabilities / total

    outcome = int(np.random.choice([0, 1], p=probabilities))
    return outcome, collapse_state(statevector, outcome)


def validate_custom_state(alpha, beta, tolerance=NORMALIZATION_TOLERANCE):
    """Check that alpha and beta are real numbers with alpha^2 + beta^2 = 1.

    Returns:
        A tuple (is_valid, message). The message is ready to show to the user.
    """
    try:
        alpha = float(alpha)
        beta = float(beta)
    except (TypeError, ValueError):
        return False, "α and β must be real numbers."

    if not (np.isfinite(alpha) and np.isfinite(beta)):
        return False, "α and β must be finite numbers."

    total = alpha * alpha + beta * beta
    if abs(total - 1.0) > tolerance:
        hint = "Use larger amplitudes." if total < 1.0 else "Use smaller amplitudes."
        return False, (
            f"Invalid state: α² + β² = {total:.4f}, but it must be 1 "
            f"(allowed rounding difference: ±{tolerance:g}). {hint}"
        )

    message = f"Valid state: α² + β² = {total:.4f} ≈ 1."
    if abs(total - 1.0) > 1e-9:
        message += " The simulator normalizes the state to exactly 1."
    return True, message


def custom_statevector(alpha, beta):
    """Return the normalized statevector for real amplitudes alpha and beta.

    Call validate_custom_state first. This function only scales a valid state
    by a tiny amount when the user typed rounded values such as 0.7071.
    """
    state = np.array([float(alpha), float(beta)], dtype=complex)
    norm = float(np.linalg.norm(state))
    if norm <= 0 or not np.isfinite(norm):
        raise ValueError("The statevector cannot be the zero vector.")
    return state / norm


def format_amplitude(value, digits=4):
    """Return a real amplitude as a fixed-point string, for example '0.7071'."""
    number = float(np.real(np.asarray(value)))
    if abs(number) < 1e-12:
        number = 0.0
    return f"{number:.{digits}f}"


def _real_amplitudes(statevector):
    """Return alpha and beta as clean real numbers (this project uses real states)."""
    alpha = float(np.real(statevector[0]))
    beta = float(np.real(statevector[1]))
    if abs(alpha) < 1e-12:
        alpha = 0.0
    if abs(beta) < 1e-12:
        beta = 0.0
    return alpha, beta


def state_to_ket(statevector, digits=4):
    """Return a readable ket label such as '0.7071|0⟩ + 0.7071|1⟩'."""
    alpha, beta = _real_amplitudes(statevector)
    threshold = 0.5 * 10 ** (-digits)

    text = f"{alpha:.{digits}f}|0⟩"
    if abs(beta) >= threshold:
        sign = "+" if beta > 0 else "−"
        text += f" {sign} {abs(beta):.{digits}f}|1⟩"
    return text


def state_to_latex(statevector, digits=4):
    """Return the statevector as a LaTeX expression (without the 'psi =' part)."""
    alpha, beta = _real_amplitudes(statevector)
    threshold = 0.5 * 10 ** (-digits)

    text = f"{alpha:.{digits}f}\\,|0\\rangle"
    if abs(beta) >= threshold:
        sign = "+" if beta > 0 else "-"
        text += f" {sign} {abs(beta):.{digits}f}\\,|1\\rangle"
    return text


def outcome_label(outcome):
    """Return the basis-state label for a measurement outcome: '|0⟩' or '|1⟩'."""
    return "|0⟩" if int(outcome) == 0 else "|1⟩"
