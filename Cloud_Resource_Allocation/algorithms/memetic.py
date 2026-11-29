from algorithms.operators.selection import tournament_selection
from algorithms.operators.crossover import one_point_crossover
from algorithms.operators.mutation import mutation
import random

def local_search(chromosome, problem, rng, max_iterations=5):

    best = chromosome[:]
    best_fitness = problem.fitness(best)

    for _ in range(max_iterations):

        improved = False
        new_best = best[:]
        new_best_fitness = best_fitness

        # Try assigning each task to another resource
        for i in range(len(best)):

            for resource_id in range(len(problem.resources)):

                if resource_id == best[i]:
                    continue

                candidate = best[:]
                candidate[i] = resource_id

                # Fix memory capacity violations
                candidate = problem.repair(candidate, rng)

                candidate_fitness = problem.fitness(candidate)

                # Keep the best improvement
                if candidate_fitness < new_best_fitness:
                    new_best = candidate
                    new_best_fitness = candidate_fitness
                    improved = True

        # Stop if no better solution was found
        if not improved:
            break

        best = new_best
        best_fitness = new_best_fitness

    return best


def memetic_algorithm(
    problem,
    population_size=50,
    generations=100,
    crossover_rate=0.8,
    mutation_rate=0.1,
    tournament_k=3,
    elite_size=2,
    local_search_rate = 0.3,
    local_search_iterations=5,
    patience=20,
    seed=None
):

    rng = random.Random(seed)

    if population_size < 2:
        raise ValueError("Population size must be at least 2.")

    if generations < 1:
        raise ValueError("Generations must be at least 1.")

    if not problem.tasks or not problem.resources:
        raise ValueError("Tasks and resources must not be empty.")

    elite_size = max(1, min(elite_size, population_size - 1))
    k = min(tournament_k, population_size)

    # 1. Initialize population
    population = problem.initialize_population(population_size, rng)

    best_chromosome = None
    best_fitness = float("inf")
    history = []
    no_improve = 0

    # 2. Evolution process
    for generation in range(generations):

        # Evaluate population (fitness computed once per chromosome)
        fitnesses = [problem.fitness(c) for c in population]

        # Sort population from best to worst
        scored = sorted(zip(fitnesses, population), key=lambda x: x[0])
        fitnesses = [f for f, _ in scored]
        population = [c for _, c in scored]

        # Update best solution
        current_best = population[0]
        current_fitness = fitnesses[0]

        if current_fitness < best_fitness:
            best_chromosome = current_best[:]
            best_fitness = current_fitness
            no_improve = 0
        else:
            no_improve += 1

        history.append(best_fitness)

        # Stopping condition: no improvement for `patience` generations
        if patience is not None and no_improve >= patience:
            break

        # 3. Elitism
        new_population = [
            chromosome[:]
            for chromosome in population[:elite_size]
        ]

        # 4. Create new generation
        while len(new_population) < population_size:

            # Selection
            parent1 = tournament_selection(population, fitnesses,k, rng)
            parent2 = tournament_selection(population, fitnesses,k, rng)

            # Crossover
            if rng.random() < crossover_rate:
                child1, child2 = one_point_crossover(parent1, parent2, rng)
            else:
                child1, child2 = parent1[:], parent2[:]

            # Mutation
            child1 = mutation(
                child1, len(problem.resources), mutation_rate, rng
            )

            child2 = mutation(
                child2, len(problem.resources), mutation_rate, rng
            )

            # Repair invalid solutions
            child1 = problem.repair(child1, rng)
            child2 = problem.repair(child2, rng)

            if rng.random() < local_search_rate:
                child1 = local_search(child1 , problem , rng , max_iterations=local_search_iterations)
            if rng.random() < local_search_rate:
                child2 = local_search(child2 , problem , rng , max_iterations=local_search_iterations)
            
            new_population.append(child1)

            if len(new_population) < population_size:
                new_population.append(child2)

        population = new_population

    # 5. Return best solution
    return {
        "best_chromosome": best_chromosome,
        "best_fitness": best_fitness,
        "best_metrics": problem.evaluate(best_chromosome),
        "history": history
    }