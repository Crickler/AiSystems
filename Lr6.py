import random


MIN_VAL = -5.12
MAX_VAL = 5.12
BITS_PER_VAR = 20
TOTAL_BITS = BITS_PER_VAR * 2
MAX_INT = (1 << BITS_PER_VAR) - 1


def decode_var(bits: list[int]) -> float:
    int_val = 0
    for bit in bits:
        int_val = (int_val << 1) | bit
    return MIN_VAL + (MAX_VAL - MIN_VAL) * (int_val / MAX_INT)


def decode_chromosome(chrom: list[int]) -> tuple[float, float]:
    x = decode_var(chrom[:BITS_PER_VAR])
    y = decode_var(chrom[BITS_PER_VAR:])
    return x, y


def objective(chrom: list[int]) -> float:
    x, y = decode_chromosome(chrom)
    return x * x + y * y


def random_individual() -> list[int]:
    return [random.randint(0, 1) for _ in range(TOTAL_BITS)]


def tournament_selection(pop: list[list[int]], fitnesses: list[float]) -> list[list[int]]:
    n = len(pop)
    mating_pool: list[list[int]] = []

    for _ in range(2):
        indices = list(range(n))
        if mating_pool:
            random.shuffle(indices)
        for i in range(0, n - 1, 2):
            idx1, idx2 = indices[i], indices[i + 1]
            winner = pop[idx1] if fitnesses[idx1] <= fitnesses[idx2] else pop[idx2]
            mating_pool.append(winner[:])

    while len(mating_pool) < n:
        idx1, idx2 = random.sample(range(n), 2)
        winner = pop[idx1] if fitnesses[idx1] <= fitnesses[idx2] else pop[idx2]
        mating_pool.append(winner[:])

    return mating_pool[:n]


def one_point_crossover(parent1: list[int], parent2: list[int], pc: float = 0.8) -> tuple[list[int], list[int]]:
    if random.random() >= pc:
        return parent1[:], parent2[:]
    k = random.randint(1, TOTAL_BITS - 1)
    child1 = parent1[:k] + parent2[k:]
    child2 = parent2[:k] + parent1[k:]
    return child1, child2


def inversion_mutation(chrom: list[int], pm: float = 0.005) -> list[int]:
    return [1 - bit if random.random() < pm else bit for bit in chrom]


POP_SIZE = 20
GENERATIONS = 80
RUNS = 30


def num(value: float, digits: int) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def run_ga_once(pop_size: int, generations: int, pc: float = 0.8, pm: float = 0.005) -> float:
    population = [random_individual() for _ in range(pop_size)]
    run_min = float("inf")

    for gen in range(generations):
        fitnesses = [objective(ind) for ind in population]
        parents = tournament_selection(population, fitnesses)
        next_pop: list[list[int]] = []

        for i in range(0, pop_size - 1, 2):
            c1, c2 = one_point_crossover(parents[i], parents[i + 1], pc=pc)
            next_pop.append(inversion_mutation(c1, pm=pm))
            next_pop.append(inversion_mutation(c2, pm=pm))

        if len(next_pop) < pop_size:
            next_pop.append(inversion_mutation(parents[-1], pm=pm))

        population = next_pop
        best = min(population, key=objective)
        best_z = objective(best)
        x, y = decode_chromosome(best)
        run_min = min(run_min, best_z)
        print(f"Gen {gen} Best Fitness: {num(best_z, 6)} (x = {num(x, 4)}, y = {num(y, 4)})")

    return run_min


def main() -> None:
    random.seed(42)
    minimums = []

    for run in range(1, RUNS + 1):
        print(f"--- Run{run} ---")
        minimums.append(run_ga_once(POP_SIZE, GENERATIONS))
        print()

    print(f"Best min: {num(min(minimums), 6)}")
    print(f"Avrg min:  {num(sum(minimums) / len(minimums), 6)}")


if __name__ == "__main__":
    main()