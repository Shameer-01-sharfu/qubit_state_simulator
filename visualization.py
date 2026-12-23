"""Charts and circuit drawings for the Qubit States Simulator.

Every function in this module returns a Matplotlib Figure. The Streamlit app
shows these figures with st.pyplot(). Keeping the plotting code here makes the
app file short and easy to read.
"""

import threading

import matplotlib.pyplot as plt

# Matplotlib is not thread-safe, and Streamlit runs each session in its own
# thread. Hold this lock while creating and showing a figure.
PLOT_LOCK = threading.RLock()

# One color for |0> and one color for |1>. The same colors are used in all charts.
STATE_COLORS = ("#2563eb", "#f97316")
BASIS_LABELS = (r"$|0\rangle$", r"$|1\rangle$")

# Qiskit's default circuit style works well. We make the labels a little larger.
CIRCUIT_STYLE = {
    "fontsize": 13,
    "subfontsize": 11,
    "backgroundcolor": "#ffffff",
}


def _clean_axes(ax):
    """Remove the top and right borders and put the grid behind the bars."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_axisbelow(True)


def plot_probabilities(probabilities, title="Theoretical measurement probabilities"):
    """Draw a bar chart with the theoretical probabilities P(0) and P(1).

    Args:
        probabilities: A sequence with two values [P(0), P(1)].
        title: Text above the chart.

    Returns:
        A matplotlib.figure.Figure.
    """
    p0, p1 = [max(0.0, min(1.0, float(p))) for p in probabilities]

    fig, ax = plt.subplots(figsize=(5.4, 3.4), dpi=130)
    bars = ax.bar(BASIS_LABELS, [p0, p1], color=STATE_COLORS, width=0.55)

    for bar, value in zip(bars, (p0, p1)):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.035,
            f"{value * 100:.1f}%",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
            color="#0f172a",
        )

    ax.set_ylim(0, 1.18)
    ax.set_yticks([0.0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_ylabel("Probability of measuring the state")
    ax.set_xlabel("Basis state (measurement outcome)")
    ax.set_title(title, fontsize=11, pad=10, color="#0f172a")
    _clean_axes(ax)
    ax.grid(axis="y", color="#cbd5e1", linewidth=0.7, alpha=0.7)
    fig.tight_layout()
    return fig


def plot_counts(counts, shots, title="Measurement results"):
    """Draw a bar chart with the measured counts for outcomes 0 and 1.

    Args:
        counts: A dictionary {"0": count_0, "1": count_1}.
        shots: Total number of measurements (used for the percentages).
        title: Text above the chart.

    Returns:
        A matplotlib.figure.Figure.
    """
    shots = max(int(shots), 1)
    values = [int(counts.get("0", 0)), int(counts.get("1", 0))]

    fig, ax = plt.subplots(figsize=(5.8, 3.6), dpi=130)
    bars = ax.bar(BASIS_LABELS, values, color=STATE_COLORS, width=0.55)

    top = max(max(values), 1)
    for bar, value in zip(bars, values):
        percent = 100.0 * value / shots
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.025 * top,
            f"{value}\n({percent:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=10.5,
            fontweight="bold",
            color="#0f172a",
        )

    ax.set_ylim(0, top * 1.30)
    ax.set_ylabel("Count (number of shots)")
    ax.set_xlabel("Measurement outcome")
    ax.set_title(f"{title} · {shots} shots", fontsize=11, pad=10, color="#0f172a")
    _clean_axes(ax)
    ax.grid(axis="y", color="#cbd5e1", linewidth=0.7, alpha=0.7)
    fig.tight_layout()
    return fig


def draw_circuit(circuit):
    """Draw a Qiskit circuit as a Matplotlib figure.

    Args:
        circuit: A qiskit.QuantumCircuit.

    Returns:
        A matplotlib.figure.Figure made by Qiskit's Matplotlib drawer.
    """
    fig = circuit.draw("mpl", style=CIRCUIT_STYLE)
    # Make small one-qubit circuits easier to read on screen.
    fig.set_size_inches(fig.get_size_inches() * 1.5)
    fig.set_dpi(120)
    return fig