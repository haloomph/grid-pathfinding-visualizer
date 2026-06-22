from data_structure import Stack, Queue, PriorityQueue
import time


def getNeighbors(row, col, grid):
    numRows = len(grid)
    numCols = len(grid[0]) if numRows > 0 else 0

    neighborsList = []

    directions = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    for deltaRow, deltaCol in directions:
        newRow = row + deltaRow
        newCol = col + deltaCol

        if 0 <= newRow < numRows and 0 <= newCol < numCols:
            if grid[newRow][newCol] == 0:
                neighborsList = neighborsList + [(newRow, newCol)]

    return neighborsList


def reconstructPath(parentMap, start, goal):
    if goal not in parentMap:
        return None

    pathList = []
    currentCell = goal

    while currentCell != start:
        pathList = [currentCell] + pathList
        currentCell = parentMap.get(currentCell)

        if currentCell is None:
            return None

    pathList = [start] + pathList

    return pathList


def bfsSearch(grid, start, goal, visualizeCallback=None, delay=0.05):
    numRows = len(grid)
    numCols = len(grid[0]) if numRows > 0 else 0

    frontierQueue = Queue(numRows * numCols)
    visitedCells = {}
    parentMap = {}
    visitedOrder = []

    startRow, startCol = start
    frontierQueue.enqueue(start)
    visitedCells[start] = True
    parentMap[start] = None

    foundGoal = False

    while not frontierQueue.is_empty():
        currentCell = frontierQueue.dequeue()
        currentRow, currentCol = currentCell

        if currentCell != start:
            visitedOrder = visitedOrder + [currentCell]

            if visualizeCallback:
                visualizeCallback(currentRow, currentCol, 'visited')
                time.sleep(delay)

        if currentCell == goal:
            foundGoal = True
            break

        neighbors = getNeighbors(currentRow, currentCol, grid)

        for neighbor in neighbors:
            if neighbor not in visitedCells:
                visitedCells[neighbor] = True
                parentMap[neighbor] = currentCell
                frontierQueue.enqueue(neighbor)

    if foundGoal:
        finalPath = reconstructPath(parentMap, start, goal)
        return visitedOrder, finalPath
    else:
        return visitedOrder, None


def dfsSearch(grid, start, goal, visualizeCallback=None, delay=0.05):
    numRows = len(grid)
    numCols = len(grid[0]) if numRows > 0 else 0

    frontierStack = Stack(numRows * numCols)
    visitedCells = {}
    parentMap = {}
    visitedOrder = []

    startRow, startCol = start
    frontierStack.push(start)
    visitedCells[start] = True
    parentMap[start] = None

    foundGoal = False

    while not frontierStack.is_empty():
        currentCell = frontierStack.pop()
        currentRow, currentCol = currentCell

        if currentCell != start:
            visitedOrder = visitedOrder + [currentCell]

            if visualizeCallback:
                visualizeCallback(currentRow, currentCol, 'visited')
                time.sleep(delay)

        if currentCell == goal:
            foundGoal = True
            break

        neighbors = getNeighbors(currentRow, currentCol, grid)

        reversedNeighbors = []
        for i in range(len(neighbors) - 1, -1, -1):
            reversedNeighbors = reversedNeighbors + [neighbors[i]]

        for neighbor in reversedNeighbors:
            if neighbor not in visitedCells:
                visitedCells[neighbor] = True
                parentMap[neighbor] = currentCell
                frontierStack.push(neighbor)

    if foundGoal:
        finalPath = reconstructPath(parentMap, start, goal)
        return visitedOrder, finalPath
    else:
        return visitedOrder, None


def ucsSearch(grid, start, goal, costGrid=None, visualizeCallback=None, delay=0.05):
    numRows = len(grid)
    numCols = len(grid[0]) if numRows > 0 else 0

    if costGrid is None:
        costGrid = []
        for i in range(numRows):
            rowCosts = []
            for j in range(numCols):
                rowCosts = rowCosts + [1]
            costGrid = costGrid + [rowCosts]

    priorityFrontier = PriorityQueue(numRows * numCols * 10)
    visitedCells = {}
    parentMap = {}
    costSoFar = {}
    visitedOrder = []

    startRow, startCol = start
    priorityFrontier.insert(0, start)
    costSoFar[start] = 0
    parentMap[start] = None

    foundGoal = False

    while not priorityFrontier.is_empty():
        currentCost, currentCell = priorityFrontier.extract_min()
        currentRow, currentCol = currentCell

        if currentCell in visitedCells:
            if currentCost > visitedCells[currentCell]:
                continue

        visitedCells[currentCell] = currentCost

        if currentCell != start:
            visitedOrder = visitedOrder + [currentCell]

            if visualizeCallback:
                visualizeCallback(currentRow, currentCol, 'visited')
                time.sleep(delay)

        if currentCell == goal:
            foundGoal = True
            break

        neighbors = getNeighbors(currentRow, currentCol, grid)

        for neighbor in neighbors:
            neighborRow, neighborCol = neighbor

            moveCost = costGrid[neighborRow][neighborCol]
            newCost = currentCost + moveCost

            if neighbor not in costSoFar or newCost < costSoFar[neighbor]:
                costSoFar[neighbor] = newCost
                parentMap[neighbor] = currentCell

                priorityFrontier.insert(newCost, neighbor)

    if foundGoal:
        finalPath = reconstructPath(parentMap, start, goal)
        totalCost = costSoFar.get(goal, 0)
        return visitedOrder, finalPath, totalCost
    else:
        return visitedOrder, None, None


def manhattanDistance(pos1, pos2):
    row1, col1 = pos1
    row2, col2 = pos2
    return abs(row1 - row2) + abs(col1 - col2)


def euclideanDistance(pos1, pos2):
    row1, col1 = pos1
    row2, col2 = pos2
    return ((row1 - row2) ** 2 + (col1 - col2) ** 2) ** 0.5


def astarSearch(grid, start, goal, heuristic='manhattan', visualizeCallback=None, delay=0.05):
    numRows = len(grid)
    numCols = len(grid[0]) if numRows > 0 else 0

    if heuristic == 'euclidean':
        heuristicFunc = euclideanDistance
    else:
        heuristicFunc = manhattanDistance

    openSet = PriorityQueue(numRows * numCols * 10)
    closedSet = {}
    gScore = {}
    fScore = {}
    parentMap = {}
    visitedOrder = []

    startHeuristic = heuristicFunc(start, goal)
    gScore[start] = 0
    fScore[start] = startHeuristic
    parentMap[start] = None

    openSet.insert((fScore[start], -gScore[start]), start)

    foundGoal = False

    while not openSet.is_empty():
        priority, currentCell = openSet.extract_min()
        currentRow, currentCol = currentCell

        if currentCell in closedSet:
            continue

        closedSet[currentCell] = True

        if currentCell != start:
            visitedOrder = visitedOrder + [currentCell]

            if visualizeCallback:
                visualizeCallback(currentRow, currentCol, 'visited')
                time.sleep(delay)

        if currentCell == goal:
            foundGoal = True
            break

        currentG = gScore[currentCell]

        neighbors = getNeighbors(currentRow, currentCol, grid)

        for neighbor in neighbors:
            neighborRow, neighborCol = neighbor

            if neighbor in closedSet:
                continue

            tentativeG = currentG + 1

            if neighbor not in gScore or tentativeG < gScore[neighbor]:
                parentMap[neighbor] = currentCell
                gScore[neighbor] = tentativeG

                hValue = heuristicFunc(neighbor, goal)
                fValue = tentativeG + hValue
                fScore[neighbor] = fValue

                openSet.insert((fValue, -tentativeG), neighbor)

    if foundGoal:
        finalPath = reconstructPath(parentMap, start, goal)
        totalCost = gScore[goal]
        return visitedOrder, finalPath, totalCost
    else:
        return visitedOrder, None, None


def testAlgorithms():
    testGrid = [
        [0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0],
        [0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0],
        [0, 0, 0, 0, 0]
    ]

    startPos = (0, 0)
    goalPos = (4, 4)

    print("test grid:")
    for row in testGrid:
        print(row)
    print("start:", startPos)
    print("goal:", goalPos)
    print()

    print("bfs search")
    print("=" * 40)
    visitedBfs, pathBfs = bfsSearch(testGrid, startPos, goalPos)
    print("visited cells:", len(visitedBfs))
    print("path found:", pathBfs is not None)
    if pathBfs:
        print("path length:", len(pathBfs))
        print("path:", pathBfs)
    print()

    print("dfs search")
    print("=" * 40)
    visitedDfs, pathDfs = dfsSearch(testGrid, startPos, goalPos)
    print("visited cells:", len(visitedDfs))
    print("path found:", pathDfs is not None)
    if pathDfs:
        print("path length:", len(pathDfs))
        print("path:", pathDfs)
    print()

    print("test with blocked goal")
    print("=" * 40)
    blockedGrid = [
        [0, 0, 0],
        [1, 1, 1],
        [0, 0, 0]
    ]
    startBlocked = (0, 0)
    goalBlocked = (2, 2)

    visitedNoPath, pathNoPath = bfsSearch(blockedGrid, startBlocked, goalBlocked)
    print("bfs path found:", pathNoPath is not None)
    print("visited cells:", len(visitedNoPath))
    print()

    print("ucs search with variable costs")
    print("=" * 40)

    costTestGrid = [
        [1, 1, 1, 1, 1],
        [1, 5, 5, 5, 1],
        [1, 1, 1, 1, 1],
        [1, 5, 5, 5, 1],
        [1, 1, 1, 1, 1]
    ]

    print("cost grid:")
    for row in costTestGrid:
        print(row)
    print()

    visitedUcs, pathUcs, totalCost = ucsSearch(
        testGrid, startPos, goalPos, costGrid=costTestGrid
    )
    print("visited cells:", len(visitedUcs))
    print("path found:", pathUcs is not None)
    if pathUcs:
        print("path length:", len(pathUcs))
        print("total cost:", totalCost)
        print("path:", pathUcs)
    print()

    print("a* search - manhattan heuristic")
    print("=" * 40)
    visitedAstarM, pathAstarM, costAstarM = astarSearch(
        testGrid, startPos, goalPos, heuristic='manhattan'
    )
    print("visited cells:", len(visitedAstarM))
    print("path found:", pathAstarM is not None)
    if pathAstarM:
        print("path length:", len(pathAstarM))
        print("total cost:", costAstarM)
        print("path:", pathAstarM)
    print()

    print("a* search - euclidean heuristic")
    print("=" * 40)
    visitedAstarE, pathAstarE, costAstarE = astarSearch(
        testGrid, startPos, goalPos, heuristic='euclidean'
    )
    print("visited cells:", len(visitedAstarE))
    print("path found:", pathAstarE is not None)
    if pathAstarE:
        print("path length:", len(pathAstarE))
        print("total cost:", costAstarE)
        print("path:", pathAstarE)
    print()

    print("comparison of all algorithms")
    print("=" * 40)
    print("bfs - visited:", len(visitedBfs), "path length:", len(pathBfs) if pathBfs else 0)
    print("dfs - visited:", len(visitedDfs), "path length:", len(pathDfs) if pathDfs else 0)
    print("ucs - visited:", len(visitedUcs), "path length:", len(pathUcs) if pathUcs else 0)
    print("a* manhattan - visited:", len(visitedAstarM), "path length:", len(pathAstarM) if pathAstarM else 0)
    print("a* euclidean - visited:", len(visitedAstarE), "path length:", len(pathAstarE) if pathAstarE else 0)


if __name__ == "__main__":
    testAlgorithms()
