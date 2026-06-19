from collections import deque

class Grid:

    def __init__(self, size, obstacles, start, end):
        self.size = size
        self.start = start
        self.end = end
        self.cells = [[0] * size for _ in range(size)]
        for (r, c) in obstacles:
            if 0 <= r < size and 0 <= c < size:
                self.cells[r][c] = 1 

    def is_obstacle(self, r, c):
        return self.cells[r][c] == 1

    def in_bounds(self, r, c):
        return 0 <= r < self.size and 0 <= c < self.size

    def neighbors(self, r, c):
        dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        result = []
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if self.in_bounds(nr, nc) and not self.is_obstacle(nr, nc):
                result.append((nr, nc))
        return result

    def bfs(self):
    
        start, end = self.start, self.end
        queue = deque([(start, [start])])
        visited = {start: None}   
        visited_order = [start]

        while queue:
            (r, c), path = queue.popleft()
            if (r, c) == end:
            
                return path, visited_order, visited

            for nb in self.neighbors(r, c):
                if nb not in visited:
                    visited[nb] = (r, c)
                    visited_order.append(nb)
                    queue.append((nb, path + [nb]))

        return None, visited_order, visited  

    def bfs_path_only(self):
        
        path, _, _ = self.bfs()
        return path