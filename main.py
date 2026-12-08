"""Fast exact 0/1 knapsack for batches of bounded cases.
Filters trivial items, then selects capacity DP, value DP, or Pareto-pruned MITM.
"""

import os
from bisect import bisect_right


def frontier(items, capacity):
    pairs = [(0, 0)]
    for weight, value in items:
        pairs += [(w + weight, v + value) for w, v in pairs
                  if w + weight <= capacity]
    pairs.sort()
    result = []
    best = -1
    for weight, value in pairs:
        if value > best:
            result.append((weight, value))
            best = value
    return result


def solve(items, capacity, usable_count, total_weight, total_value):
    if total_weight <= capacity:
        return total_value
    n = len(items)
    weight_cost = n * capacity
    value_cost = n * total_value
    mitm_cost = (1 << ((n + 1) // 2)) * 8 if usable_count <= 30 else float('inf')
    if weight_cost > 2000000:
        weight_cost = float('inf')
    if value_cost > 2000000:
        value_cost = float('inf')
    if weight_cost <= value_cost and weight_cost <= mitm_cost:
        dp = [0] * (capacity + 1)
        table = dp
        for weight, value in items:
            for room in range(capacity, weight - 1, -1):
                candidate = table[room - weight] + value
                if candidate > table[room]:
                    table[room] = candidate
        return table[capacity]
    if value_cost <= mitm_cost:
        unreachable = capacity + 1
        dp = [unreachable] * (total_value + 1)
        dp[0] = 0
        reached = 0
        for weight, value in items:
            reached += value
            for target in range(reached, value - 1, -1):
                candidate = dp[target - value] + weight
                if candidate < dp[target]:
                    dp[target] = candidate
        for target in range(total_value, -1, -1):
            if dp[target] <= capacity:
                return target
    middle = n // 2
    left = frontier(items[:middle], capacity)
    right = frontier(items[middle:], capacity)
    weights = [w for w, v in right]
    values = [v for w, v in right]
    answer = 0
    for weight, value in left:
        candidate = value + values[bisect_right(weights, capacity - weight) - 1]
        if candidate > answer:
            answer = candidate
    return answer


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    filename = next(name for name in os.listdir(input_dir) if name.endswith('.in'))
    with open(os.path.join(input_dir, filename), 'rb') as source:
        numbers = iter(map(int, source.read().split()))
    answers = []
    for _ in range(next(numbers)):
        count = next(numbers)
        capacity = next(numbers)
        items = []
        total_weight = total_value = usable_count = 0
        for _ in range(count):
            weight = next(numbers)
            value = next(numbers)
            if weight <= capacity:
                usable_count += 1
                if value:
                    items.append((weight, value))
                    total_weight += weight
                    total_value += value
        answers.append(str(solve(items, capacity, usable_count, total_weight, total_value)))
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, filename[:-3] + '.out'), 'w') as destination:
        destination.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
