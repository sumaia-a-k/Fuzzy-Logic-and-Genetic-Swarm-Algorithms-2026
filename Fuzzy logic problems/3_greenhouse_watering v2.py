"""
Problem 3: Greenhouse watering (fuzzy logic)

A greenhouse decides how long to water the plants.
Inputs:  soil moisture in % (0 to 100), temperature in C (0 to 45)
Output:  watering time in minutes (0 to 30)

Same 4 steps and same function names as Problem 1.
New in this problem: OR (max) and NOT (1 - degree) in the rules.

Run:  python 3_greenhouse_watering.py
"""

# Every fuzzy set is a trapezoid (a, b, c, d)
SOIL = {
    "dry": (0, 0, 20, 40),
    "moist": (20, 40, 40, 60),
    "wet": (40, 60, 100, 100),
}
TEMPERATURE = {
    "cold": (0, 0, 10, 20),
    "hot": (20, 30, 45, 45),
}
WATERING = {
    "short": (0, 0, 5, 15),
    "medium": (5, 15, 15, 25),
    "long": (15, 25, 30, 30),
}


def trapezoid(x, a, b, c, d):
    """Membership degree of x in the trapezoid (a, b, c, d)."""
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    # Left side: going up
    if x < b:
        return (x - a) / (b - a)
    # Right side: going down
    return (d - x) / (d - c)


def fuzzify(value, fuzzy_sets):
    """Step 1: how much does the value belong to every word?

    value      : one crisp input number, for example 35 (soil moisture in %)
    fuzzy_sets : all the words of one variable with their shapes, for example
                 SOIL = {"dry": (0, 0, 20, 40), "moist": (20, 40, 40, 60), ...}
                 Each word with its shape (a, b, c, d) is one fuzzy set.
    name       : one word inside fuzzy_sets, for example "dry"

    Example: fuzzify(35, SOIL) gives {"dry": 0.25, "moist": 0.75, "wet": 0.0}
    """
    degrees = {}
    # Visit the words one by one: "dry", then "moist", then "wet"
    for name in fuzzy_sets:
        # The 4 corners of this word. For "dry": a=0, b=0, c=20, d=40
        a, b, c, d = fuzzy_sets[name]
        # How well the value fits this word. For 35 and "dry": 0.25
        degrees[name] = trapezoid(value, a, b, c, d)
    return degrees


def evaluate_rules(soil, temp):
    """Step 2: how true is the IF part of each rule? (its firing strength)

    soil : the degrees from fuzzify(), for example
           {"dry": 0.25, "moist": 0.75, "wet": 0.0}
    temp : the degrees from fuzzify(), for example
           {"cold": 0.0, "hot": 0.6}

    AND = min, OR = max, NOT = 1 - degree.

    Returns one pair (strength, output word) for each rule.
    Example for 35 % and 26 C:
        [(0.0, "short"), (0.4, "medium"), (0.6, "long"), (0.25, "long")]
    """
    # NOT hot = 1 - hot. Example: 1 - 0.6 = 0.4
    not_hot = 1 - temp["hot"]

    # IF soil is wet OR temperature is cold THEN watering is short
    # Example: max(0.0, 0.0) = 0.0
    rule1 = max(soil["wet"], temp["cold"])

    # IF soil is moist AND temperature is NOT hot THEN watering is medium
    # Example: min(0.75, 0.4) = 0.4
    rule2 = min(soil["moist"], not_hot)

    # IF soil is moist AND temperature is hot THEN watering is long
    # Example: min(0.75, 0.6) = 0.6
    rule3 = min(soil["moist"], temp["hot"])

    # IF soil is dry THEN watering is long
    # Example: 0.25
    rule4 = soil["dry"]

    return [(rule1, "short"), (rule2, "medium"), (rule3, "long"), (rule4, "long")]


def output_degree(x, fired_rules):
    """Step 3: the height of the final shape at one point x.

    x           : one possible watering time in minutes, for example 20
    fired_rules : the list from evaluate_rules()

    For each rule: cut its output set at the rule strength (min).
    Then keep the highest cut at this point (max).

    Example for 35 % and 26 C at x = 20 minutes:
        rule 1: short  at 20 is 0.0, strength 0.0  -> min(0.0, 0.0)  = 0.0
        rule 2: medium at 20 is 0.5, strength 0.4  -> min(0.4, 0.5)  = 0.4
        rule 3: long   at 20 is 0.5, strength 0.6  -> min(0.6, 0.5)  = 0.5
        rule 4: long   at 20 is 0.5, strength 0.25 -> min(0.25, 0.5) = 0.25
        height = max(0.0, 0.4, 0.5, 0.25) = 0.5
    """
    # The highest cut found so far (we start with 0)
    result = 0.0
    # Visit the rules one by one. Example: strength 0.4, set_name "medium"
    for strength, set_name in fired_rules:
        # The 4 corners of the output word. For "medium": 5, 15, 15, 25
        a, b, c, d = WATERING[set_name]
        # How well x fits the output word. For x = 20 and "medium": 0.5
        degree = trapezoid(x, a, b, c, d)
        # Cut: the rule cannot be more sure than its strength
        clipped = min(strength, degree)
        # Join: keep the highest cut so far
        result = max(result, clipped)
    return result


def defuzzify(fired_rules, low, high, step):
    """Step 4: turn the final shape into one number (the centroid).

    centroid = sum(x * height) / sum(height)
    low, high : the range of the output, here 0 and 30 minutes
    step      : the distance between the points we check.
                Step 5 checks 0, 5, 10, 15, 20, 25, 30.

    Example for 35 % and 26 C with step 5: 53 / 2.5 = 21.2 minutes
    """
    # Sum of x * height (the top of the fraction)
    top = 0.0
    # Sum of height (the bottom of the fraction)
    bottom = 0.0
    # How many steps from low to high. For 0 to 30 with step 5: 6
    # (round() fixes tiny errors with decimal steps like 0.1)
    steps = round((high - low) / step)
    # i = 0, 1, 2, ..., 6 (the + 1 includes the last point)
    for i in range(steps + 1):
        # The point to check. With step 5: 0, 5, 10, ..., 30
        x = low + i * step
        # The height of the final shape at this point (Step 3)
        mu = output_degree(x, fired_rules)
        # Add this point to both sums ("+=" means "add to")
        top += x * mu
        bottom += mu
    # No rule fired: the shape is empty, so there is no answer
    if bottom == 0:
        return None
    # The weighted average. Example: 53 / 2.5 = 21.2
    return top / bottom


def show_example(moisture, temperature):
    """Print every step for one input."""
    print(f"Input: soil moisture = {moisture} %, temperature = {temperature} C")

    soil = fuzzify(moisture, SOIL)
    temp = fuzzify(temperature, TEMPERATURE)
    print("\nStep 1. Fuzzification")
    for name in soil:
        label = f"soil is {name}"
        print(f"  {label:<22}: {soil[name]:.2f}")
    for name in temp:
        label = f"temperature is {name}"
        print(f"  {label:<22}: {temp[name]:.2f}")
    label = "temperature is NOT hot"
    print(f"  {label:<22}: {1 - temp['hot']:.2f}")

    fired_rules = evaluate_rules(soil, temp)
    print("\nStep 2. Rule evaluation")
    for number, (strength, set_name) in enumerate(fired_rules, start=1):
        print(f"  rule {number} -> watering is {set_name:<6}: {strength:.2f}")

    print("\nStep 3. Aggregation (height of the final shape)")
    for minutes in range(0, 31, 5):
        print(f"  {minutes:>2} min: {output_degree(minutes, fired_rules):.2f}")

    print("\nStep 4. Defuzzification (centroid)")
    coarse = defuzzify(fired_rules, 0, 30, 5)
    fine = defuzzify(fired_rules, 0, 30, 0.1)
    print(f"  with step 5 (by hand) : {coarse:.2f} min")
    print(f"  with step 0.1 (finer) : {fine:.2f} min")


show_example(35, 26)
print("\n" + "-" * 50 + "\n")
show_example(10, 5)
