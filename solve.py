
# Solvers: greedy first-fit (baseline) and plain backtracking.

import time
from csp import add, domain, empty_assignment, is_consistent, variables

def create_stats():
    """
    Initialize performance counters for a solver.
    """
    return {
        "consistency_checks": 0,
        "backtracks": 0,
        "execution_time": 0.0,
        "success": False
    }

def greedy_first_fit(stats=None):
    if stats is None:
        stats = create_stats()

    start_time = time.perf_counter()
    """Baseline. Walk the week in order. Assign the first legal recipe.
    Return None if a slot has no legal recipe left."""
    assignment = empty_assignment()

    for _, variable in variables().iterrows():
        day = variable["day"]
        meal = variable["meal"]

        assigned = False

        for _, recipe in domain().iterrows():
            stats["consistency_checks"] += 1
            if is_consistent(assignment, day, meal, recipe):
                assignment = add(assignment, day, meal, recipe)
                assigned = True
                break
        
        if not assigned:
            return None
    stats["execution_time"] = time.perf_counter() - start_time
    stats["success"] = assignment is not None
    return assignment


def backtracking(stats=None):
    if stats is None:
        stats = create_stats()
    """Plain backtracking. Variables in order, values in domain order."""
    
    all_variables = variables()
    recipes = domain()

    def search(assignment):
        if len(assignment) == len(all_variables):
            return assignment.copy()

        for _, variable in all_variables.iterrows():
            day = variable["day"]
            meal = variable["meal"]

            already_assigned = (
                (assignment["day"] == day) &
                (assignment["meal"] == meal)
            ).any()

            if not already_assigned:
                break
        for _, recipe in recipes.iterrows():
            stats["consistency_checks"] += 1
            if is_consistent(assignment, day, meal, recipe):
                new_assignment = add(
                    assignment, day, meal, recipe
                )
                result = search(new_assignment)

                if result is not None:
                    return result
                stats["backtracks"] += 1
        return None
    return search(empty_assignment())

def backtracking_mrv(stats=None):
    if stats is None:
        stats = create_stats()

    all_variables = variables()
    recipes = domain()

    def get_legal_recipes(assignment, day, meal):
        """Return all recipes currently legal for a variable."""

        legal = []

        for _, recipe in recipes.iterrows():
            stats["consistency_checks"] += 1
            if is_consistent(assignment, day, meal, recipe):
                legal.append(recipe)

        return legal

    def search(assignment):

        # All variables have been assigned.
        if len(assignment) == len(all_variables):
            return assignment.copy()

        # Find the unassigned variable with the smallest domain.
        best_variable = None
        best_domain = None

        for _, variable in all_variables.iterrows():
            day = variable["day"]
            meal = variable["meal"]

            already_assigned = (
                (assignment["day"] == day) &
                (assignment["meal"] == meal)
            ).any()

            if already_assigned:
                continue

            legal_recipes = get_legal_recipes(
                assignment, day, meal
            )

            # MRV: select the variable with the fewest options.
            if best_domain is None or len(legal_recipes) < len(best_domain):
                best_variable = (day, meal)
                best_domain = legal_recipes

            # An empty domain means this branch cannot succeed.
            if len(legal_recipes) == 0:
                return None

        day, meal = best_variable

        # Try each legal recipe.
        for recipe in best_domain:

            new_assignment = add(
                assignment, day, meal, recipe
            )

            result = search(new_assignment)

            if result is not None:
                return result
            stats["backtracks"] += 1

        return None

    return search(empty_assignment())

def backtracking_mrv_fc(stats=None):
    if stats is None:
        stats = create_stats()

    all_variables = variables()
    recipes = domain()

    def forward_check(assignment):

        remaining_domains = {}

        for _, variable in all_variables.iterrows():
            day = variable["day"]
            meal = variable["meal"]

            already_assigned = (
                (assignment["day"] == day) &
                (assignment["meal"] == meal)
            ).any()

            if already_assigned:
                continue

            legal_recipes = []

            for _, recipe in recipes.iterrows():
                stats["consistency_checks"] += 1
                if is_consistent(
                    assignment, day, meal, recipe
                ):
                    legal_recipes.append(recipe)

            # Forward checking detects a dead end.
            if len(legal_recipes) == 0:
                return None

            remaining_domains[(day, meal)] = legal_recipes

        return remaining_domains

    def search(assignment, remaining_domains):

        # All variables are assigned.
        if len(assignment) == len(all_variables):
            return assignment.copy()

        # MRV: select the variable with the smallest domain.
        selected_variable = min(
            remaining_domains,
            key=lambda variable: len(remaining_domains[variable])
        )

        day, meal = selected_variable

        # Try the recipes currently available.
        for recipe in remaining_domains[selected_variable]:

            new_assignment = add(
                assignment, day, meal, recipe
            )

            # Forward checking after the assignment.
            new_domains = forward_check(new_assignment)

            # If any domain is empty, backtrack immediately.
            if new_domains is None:
                # Forward checking detected an impossible branch.
                stats["backtracks"] += 1
                continue

            result = search(
                new_assignment,
                new_domains
            )

            if result is not None:
                return result

        return None

    # Initial domains.
    initial_assignment = empty_assignment()

    initial_domains = forward_check(initial_assignment)

    if initial_domains is None:
        return None

    return search(
        initial_assignment,
        initial_domains
    )