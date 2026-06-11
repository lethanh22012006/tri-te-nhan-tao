def find_path(start, goal, maze):
    queue = [start]
    visited = {start}
    parent = {}
    
    while queue:
        curr = queue.pop(0)
        if curr == goal:
            path = []
            while curr in parent:
                path.append(curr)
                curr = parent[curr]
            path.append(start)
            return path[::-1]
            
        r, c = curr
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < len(maze) and 0 <= nc < len(maze[0]):
                if maze[nr][nc] != '#' and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    parent[(nr, nc)] = curr
                    queue.append((nr, nc))
    return None

maze = [
    "####################", # 0
    "#....#.........#...#", # 1
    "#.#..#.#######.#.#.#", # 2
    "S.#..#.......#...#.#", # 3  (S at 3, 0)
    "###..#######.#####.#", # 4
    "#........#.......#.#", # 5
    "######.###.#####.#.#", # 6
    "#......#...#...#...E", # 7  (E at 7, 19)
    "#.#.####.###.#.###.#", # 8
    "#.#.#......#.#.#...#", # 9
    "#.###.####.###.#.###", # 10
    "#.#......#.....#...#", # 11
    "#.#.####.#########.#", # 12 (Chest C at 12, 17)
    "#...#..........#...#", # 13
    "####################"  # 14
]

start = (3, 0)
sage = (2, 1)
chest = (12, 17)
exit_door = (7, 19)

path_sage = find_path(start, sage, maze)
path_chest = find_path(start, chest, maze)
path_exit = find_path(chest, exit_door, maze)

print("Path to Sage:", path_sage)
print("Path to Chest:", path_chest)
print("Path to Exit:", path_exit)
