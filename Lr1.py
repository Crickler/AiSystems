import time


def read_board(name):
    while True:
        parts = input(name).split()
        board = tuple(int(p) for p in parts)
        return board


def inversions(board):
    count = 0
    for i in range(9):
        for j in range(i + 1, 9):
            if board[i] != 0 and board[j] != 0 and board[i] > board[j]:
                count += 1
    return count


def solvable(start, goal):
    return inversions(start) % 2 == inversions(goal) % 2


def neighbors(state):
    result = []
    i = state.index(0)
    r = i // 3
    c = i % 3
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr = r + dr
        nc = c + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            j = nr * 3 + nc
            lst = list(state)
            lst[i] = lst[j]
            lst[j] = 0
            result.append(tuple(lst))
    return result


def heuristic(state, goal):
    total = 0
    for i in range(9):
        if state[i] != 0:
            j = goal.index(state[i])
            total += abs(i // 3 - j // 3) + abs(i % 3 - j % 3)
    return total


def build_path(parent, state):
    path = []
    while state is not None:
        path.append(state)
        state = parent[state]
    path.reverse()
    return path


def bfs(start, goal):
    parent = {start: None}
    queue = [start]
    pos = 0
    while pos < len(queue):
        s = queue[pos]
        pos += 1
        if s == goal:
            return build_path(parent, s), pos
        for n in neighbors(s):
            if n not in parent:
                parent[n] = s
                queue.append(n)
    return None, pos


def dfs(start, goal, limit):
    parent = {start: None}
    depth = {start: 0}
    stack = [start]
    count = 0
    while stack:
        s = stack.pop()
        count += 1
        if s == goal:
            return build_path(parent, s), count
        if depth[s] >= limit:
            continue
        for n in neighbors(s):
            d = depth[s] + 1
            if n not in depth or d < depth[n]:
                depth[n] = d
                parent[n] = s
                stack.append(n)
    return None, count


def greedy(start, goal):
    parent = {start: None}
    h_val = {start: heuristic(start, goal)}
    open_list = [start]
    count = 0
    while open_list:
        s = open_list[0]
        for x in open_list:
            if h_val[x] < h_val[s]:
                s = x
        open_list.remove(s)
        count += 1
        if s == goal:
            return build_path(parent, s), count
        for n in neighbors(s):
            if n not in parent:
                parent[n] = s
                h_val[n] = heuristic(n, goal)
                open_list.append(n)
    return None, count


def show(state):
    for r in range(3):
        line = ""
        for c in range(3):
            v = state[r * 3 + c]
            if v == 0:
                line += "_ "
            else:
                line += str(v) + " "
        print(line)


def report(title, path, count, elapsed, goal, with_h):
    print("=== " + title + " ===")
    if path is None:
        print("Solution not found")
        print("States examined:", count)
        print("Time:", round(elapsed, 4), "s")
        print()
        return
    step = 0
    for st in path:
        if step == 0:
            print("Step 0 (start)")
        else:
            print("Step " + str(step))
        if with_h:
            print("Evaluation function h =", heuristic(st, goal))
        show(st)
        print()
        step += 1
    print("Result: " + title)
    print("Number of moves:", len(path) - 1)
    print("States examined:", count)
    print("Time:", round(elapsed, 4), "s")
    print()


start = read_board("Start configuration:")
goal = read_board("Goal configuration:")

if not solvable(start, goal):
    print("No solution exists: the inversion parity of the start and goal states differs")
else:
    print("A solution exists")
    print()

    t = time.perf_counter()
    path, count = bfs(start, goal)
    elapsed = time.perf_counter() - t
    report("Breadth-first search", path, count, elapsed, goal, False)

    t = time.perf_counter()
    path, count = dfs(start, goal, 100)
    elapsed = time.perf_counter() - t
    report("Depth-first search", path, count, elapsed, goal, False)

    t = time.perf_counter()
    path, count = greedy(start, goal)
    elapsed = time.perf_counter() - t
    report("Greedy search", path, count, elapsed, goal, True)