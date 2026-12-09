import time
import pandas as pd

from solve import (
    greedy_first_fit,
    backtracking,
    backtracking_mrv,
    backtracking_mrv_fc
)


def benchmark_solver(solver, solver_name, repetitions=5):
    """
    Run a solver multiple times and collect performance metrics.

    Metrics:
        - Average execution time
        - Success rate
        - Average consistency checks
        - Average backtracks
    """

    results = []

    for run in range(repetitions):

        # Initialize counters for this run.
        stats = {
            "consistency_checks": 0,
            "backtracks": 0
        }

        # Measure execution time.
        start_time = time.perf_counter()

        # Run the solver.
        solution = solver(stats=stats)

        end_time = time.perf_counter()

        # Store the results.
        results.append({
            "solver": solver_name,
            "execution_time": end_time - start_time,
            "success": solution is not None,
            "consistency_checks": stats["consistency_checks"],
            "backtracks": stats["backtracks"]
        })

    # Calculate average performance across all runs.
    average_time = sum(
        result["execution_time"] for result in results
    ) / repetitions

    success_rate = sum(
        result["success"] for result in results
    ) / repetitions * 100

    average_checks = sum(
        result["consistency_checks"] for result in results
    ) / repetitions

    average_backtracks = sum(
        result["backtracks"] for result in results
    ) / repetitions

    return {
        "Solver": solver_name,
        "Avg. Time (s)": round(average_time, 6),
        "Success Rate (%)": round(success_rate, 2),
        "Avg. Consistency Checks": round(average_checks, 2),
        "Avg. Backtracks": round(average_backtracks, 2)
    }


# ------------------------------------------------
# RUN ALL FOUR SOLVERS
# ------------------------------------------------

solvers = [
    (greedy_first_fit, "Greedy First-Fit"),
    (backtracking, "Backtracking"),
    (backtracking_mrv, "Backtracking + MRV"),
    (backtracking_mrv_fc, "Backtracking + MRV + FC")
]

results = []

for solver, name in solvers:

    print(f"Running {name}...")

    result = benchmark_solver(
        solver,
        name,
        repetitions=5
    )

    results.append(result)


# ------------------------------------------------
# DISPLAY COMPARISON TABLE
# ------------------------------------------------

comparison = pd.DataFrame(results)

print("\n========================= SOLVER PERFORMANCE COMPARISON =========================\n")

print(comparison.to_string(index=False))

# Optionally save the results.
comparison.to_csv(
    "solver_benchmark_results.csv",
    index=False
)