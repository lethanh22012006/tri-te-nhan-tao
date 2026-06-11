import pygame
import sys
import os
import random

# Adjust path to import from parent directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from levels.level4 import Level4
from entities.player import Player
from bh_shared import find_path_astar, find_path_bfs, get_grid_pos

def test_level4_paths():
    pygame.init()
    pygame.display.set_mode((1, 1), pygame.NOFRAME)
    
    # Instantiate Level 4
    # Set seed to make it reproducible
    random.seed(42)
    level = Level4(1280, 720)
    player = Player(96, 352)
    
    # Target chest center
    chest_center = (level.chest_rect.centerx, level.chest_rect.centery)
    
    TILE = 64
    grid_w = int(level.W // TILE) + 1
    grid_h = int(level.H // TILE) + 1
    
    start_pixel = (player.x, player.y)
    goal_pixel = chest_center
    
    start_node = get_grid_pos(start_pixel, TILE)
    goal_node = get_grid_pos(goal_pixel, TILE)
    
    print(f"Level size: {level.W}x{level.H}, Grid: {grid_w}x{grid_h}")
    print(f"Player start pixel: {start_pixel}, grid: {start_node}")
    print(f"Chest target pixel: {goal_pixel}, grid: {goal_node}")
    
    # Try BFS
    path_bfs = find_path_bfs(start_pixel, goal_pixel, grid_w, grid_h, level.walls, TILE)
    print(f"BFS path found: {path_bfs is not None}")
    if path_bfs:
        print(f"BFS path length: {len(path_bfs)} nodes")
        
    # Try A*
    path_astar = find_path_astar(start_pixel, goal_pixel, grid_w, grid_h, level.walls, TILE)
    print(f"A* path found: {path_astar is not None}")
    if path_astar:
        print(f"A* path length: {len(path_astar)} nodes")

if __name__ == "__main__":
    test_level4_paths()
