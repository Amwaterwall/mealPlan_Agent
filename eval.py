# Run both solvers and print the plans.

from csp import COOK_CAP, variables
from solve import backtracking, greedy_first_fit,  backtracking_mrv, backtracking_mrv_fc

# TODO: write a show(title, plan) function that:
#   - prints "no plan found" if plan is None or empty
#   - otherwise walks variables() in order and prints day, meal, name, minutes, tags
#   - prints the total cook time and the cap
def show(title, plan):
    """Print one plan in week order, or say that none was found.

    title  -- label for the solver ("Greedy first-fit", "Backtracking")
    plan   -- DataFrame of assigned meals, or None if the solver failed
    """
    print(f"\n{title}")

    # A failed solver returns None. An empty frame is also a failure.
    if plan is None or len(plan) == 0:
        print("  no plan found")
        return

    # Total cook time is the sum of the minutes column.
    total = int(plan["minutes"].sum())

    # Walk the variables in week order so the printout is Mon-lunch first
    for _, var in variables().iterrows():
        rows = plan[(plan["day"] == var["day"]) & (plan["meal"] == var["meal"])]
        if rows.empty:
            continue
        row = rows.iloc[0]
        tags = sorted(row["tags"])
        print(f"  {row['day']:3s} {row['meal']:7s}  {row['name']:16s}  "
              f"{int(row['minutes']):3d} min  {tags}")

    print(f"  total cook time: {total} min  (cap {COOK_CAP})")

def ask_recipes():
    """Let the user type their own recipes or keep the defaults.

    Returns a DataFrame of custom recipes, or None if the user
    wants the built-in list.
    """
    # Ask once at the start
    answer = input("Enter your own recipes? (y/n): ").strip().lower()
    if answer != "y":
        print("Using default recipes.")
        return None                     # caller will keep the original domain

    print("Enter recipes one per line: name,minutes,tag1,tag2,...")
    print("Empty line to finish.")
    rows = []
    while True:
        line = input().strip()
        if not line:
            break                       # blank line ends the input
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            print("Need at least name,minutes,tag")
            continue                    # skip bad lines and keep going
        name, minutes, *tags = parts
        rows.append({
            "name": name,
            "minutes": int(minutes),
            "tags": set(tags),          # tags stored as a set, same as the defaults
        })
    if not rows:
        print("No recipes entered, using defaults.")
        return None
    import pandas as pd
    return pd.DataFrame(rows)           # same shape the rest of the code expects

if __name__ == "__main__":
    # Ask the user before we start solving
    custom = ask_recipes()
    if custom is not None:
        import csp
        # Replace the domain function so every solver sees the new list
        csp.domain = lambda: custom
        import solve
        solve.domain = csp.domain           # rebind in the solver module too
    
    # Baseline first, then the search, compare side by side.
    show("Greedy first-fit (baseline)", greedy_first_fit())
    show("Backtracking", backtracking())
    show("Backtracking + MRV", backtracking_mrv())
    show("Backtracking + MRV + FC", backtracking_mrv_fc())