import random

def generate_maze(width, height, start, sage, chest, exit_door):
    # Initialize maze with walls
    maze = [['#' for _ in range(width)] for _ in range(height)]
    
    # Simple recursive backtracking or randomized DFS to build maze
    # To ensure connectivity, we can carve paths explicitly between key locations first.
    # Or we can just run a standard maze generator and carve out connections.
    
    def carve_path(p1, p2):
        # Carve a simple Manhattan path from p1 to p2
        r1, c1 = p1
        r2, c2 = p2
        
        # Move vertically
        step = 1 if r2 > r1 else -1
        for r in range(r1, r2 + step, step):
            maze[r][c1] = '.'
            
        # Move horizontally
        step = 1 if c2 > c1 else -1
        for c in range(c1, c2 + step, step):
            maze[r2][c] = '.'

    # Carve critical pathways
    carve_path(start, sage)
    carve_path(sage, chest)
    carve_path(chest, exit_door)
    
    # Now let's add some complexity and random paths (maze feeling)
    # We can randomly carve rooms and hallways
    for _ in range(30):
        r = random.randint(1, height - 2)
        c = random.randint(1, width - 2)
        maze[r][c] = '.'
        # carve a short corridor
        length = random.randint(3, 6)
        direction = random.choice([(-1,0), (1,0), (0,-1), (0,1)])
        for _ in range(length):
            r += direction[0]
            c += direction[1]
            if 1 <= r < height - 1 and 1 <= c < width - 1:
                maze[r][c] = '.'
                
    # Re-apply key locations to be empty
    for p in [start, sage, chest, exit_door]:
        maze[p[0]][p[1]] = '.'
        
    # Set borders as walls (except start and exit edges)
    for r in range(height):
        maze[r][0] = '#'
        maze[r][width-1] = '#'
    for c in range(width):
        maze[0][c] = '#'
        maze[height-1][c] = '#'
        
    # Open start and exit borders
    maze[start[0]][start[1]] = '.'
    maze[exit_door[0]][exit_door[1]] = '.'
    
    return ["".join(row) for row in maze]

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

# Seed for reproducibility
random.seed(42)

start = (3, 0)
sage = (2, 1)
chest = (12, 17)
exit_door = (7, 19)

maze = generate_maze(20, 15, start, sage, chest, exit_door)

path_sage = find_path(start, sage, maze)
path_chest = find_path(start, chest, maze)
path_exit = find_path(chest, exit_door, maze)

print("Generated Maze:")
for row in maze:
    print(f'    "{row}",')
    
print("Path to Sage:", path_sage)
print("Path to Chest:", path_chest)
print("Path to Exit:", path_exit)
