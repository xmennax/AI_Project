def one_point_crossover(parent1, parent2, rng):

    if len(parent1) < 2:
        return parent1[:], parent2[:]

    point = rng.randint(1, len(parent1) - 1)

    child1 = parent1[:point] + parent2[point:]
    child2 = parent2[:point] + parent1[point:]

    return child1, child2

# only for expirements not in use
def two_points_crossover(parent1 , parent2 , rng):

    if len(parent1) < 3:
            return parent1[:], parent2[:]

    point1 = rng.randint(1,len(parent1)-2);
    point2 = rng.randint(point1+1 , len(parent1)-1)

    child1 = parent1[:point1]+parent2[point1:point2]+parent1[point2:]
    child2 = parent2[:point1]+parent1[point1:point2]+parent2[point2:]

    return child1,child2
