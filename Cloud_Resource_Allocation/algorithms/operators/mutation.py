def mutation(chromosome, num_resources, mutation_rate, rng):

    mutated = chromosome[:]

    if rng.random() < mutation_rate:

        idx = rng.randrange(len(mutated)) 
        num = rng.randrange(num_resources)
        mutated[idx] = num if num != mutated[idx] else (num+1)%num_resources

    return mutated

