def tournament_selection(population, fitnesses, k, rng):

    contenders = rng.sample(range(len(population)), k)
    winner = min(contenders, key=lambda i: fitnesses[i])
    return population[winner]

# only for expirements not in use
def roulette_selection(population, fitnesses, rng):
    weights = [1.0 / (f + 1e-9) for f in fitnesses]
    return rng.choices(population, weights=weights, k=1)[0]
