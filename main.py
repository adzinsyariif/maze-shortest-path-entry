import os

# Bytes of a maze mapped to bit characters: open cells become '1',
# walls and the newline at each row end become '0'.  The newline bit
# is the extra wall column that stops a horizontal step wrapping.
_BITS = bytes.maketrans(b'#.\nSE', b'01011')


def _cell_bfs(maze, stride, bidirectional):
    """Breadth-first search over a padded byte grid.

    A wall row above and below plus newlines turned into walls mean
    the four neighbours of any cell are always inside the grid.
    """
    grid = bytearray(b'#' * stride + maze.replace(b'\n', b'#') + b'#' * (stride + 1))
    start = grid.find(83)  # 'S'
    goal = grid.find(69)   # 'E'
    if not bidirectional:
        grid[start] = 35
        queue = [start]
        append = queue.append
        head = 0
        dist = 0
        while head < len(queue):
            dist += 1
            end = len(queue)
            while head < end:
                cell = queue[head]
                head += 1
                nb = cell - 1
                if nb == goal:
                    return dist
                if grid[nb] == 46:  # '.'
                    grid[nb] = 35
                    append(nb)
                nb = cell + 1
                if nb == goal:
                    return dist
                if grid[nb] == 46:
                    grid[nb] = 35
                    append(nb)
                nb = cell - stride
                if nb == goal:
                    return dist
                if grid[nb] == 46:
                    grid[nb] = 35
                    append(nb)
                nb = cell + stride
                if nb == goal:
                    return dist
                if grid[nb] == 46:
                    grid[nb] = 35
                    append(nb)
        return -1
    grid[start] = 97  # reached from S
    grid[goal] = 98   # reached from E
    front_a = [start]
    front_b = [goal]
    dist_a = 0
    dist_b = 0
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            dist_a += 1
            nxt = []
            append = nxt.append
            for cell in front_a:
                nb = cell - 1
                c = grid[nb]
                if c == 46:
                    grid[nb] = 97
                    append(nb)
                elif c == 98:
                    return dist_a + dist_b
                nb = cell + 1
                c = grid[nb]
                if c == 46:
                    grid[nb] = 97
                    append(nb)
                elif c == 98:
                    return dist_a + dist_b
                nb = cell - stride
                c = grid[nb]
                if c == 46:
                    grid[nb] = 97
                    append(nb)
                elif c == 98:
                    return dist_a + dist_b
                nb = cell + stride
                c = grid[nb]
                if c == 46:
                    grid[nb] = 97
                    append(nb)
                elif c == 98:
                    return dist_a + dist_b
            front_a = nxt
        else:
            dist_b += 1
            nxt = []
            append = nxt.append
            for cell in front_b:
                nb = cell - 1
                c = grid[nb]
                if c == 46:
                    grid[nb] = 98
                    append(nb)
                elif c == 97:
                    return dist_a + dist_b
                nb = cell + 1
                c = grid[nb]
                if c == 46:
                    grid[nb] = 98
                    append(nb)
                elif c == 97:
                    return dist_a + dist_b
                nb = cell - stride
                c = grid[nb]
                if c == 46:
                    grid[nb] = 98
                    append(nb)
                elif c == 97:
                    return dist_a + dist_b
                nb = cell + stride
                c = grid[nb]
                if c == 46:
                    grid[nb] = 98
                    append(nb)
                elif c == 97:
                    return dist_a + dist_b
            front_b = nxt
    return -1


def solve(maze):
    nl = maze.find(b'\n')
    width = len(maze) if nl < 0 else nl
    stride = width + 1
    total = len(maze)
    open_mask = int(maze.translate(_BITS), 2)
    # Junction share (open cells with at least three open neighbours),
    # counted bit-parallel.  Corridors and perfect mazes have almost
    # no junctions and a path far longer than the grid is wide, so a
    # level-at-a-time bitset search would crawl there; open grids
    # have junctions everywhere and the bitset wins by a wide margin.
    left = (open_mask << 1) & open_mask
    right = (open_mask >> 1) & open_mask
    up = (open_mask << stride) & open_mask
    down = (open_mask >> stride) & open_mask
    junctions = ((left & right & up) | (left & right & down)
                 | (left & up & down) | (right & up & down)).bit_count()
    open_cells = open_mask.bit_count()
    if junctions * 6 < open_cells:
        # Junction-poor: search cell by cell.  Nearly junction-free
        # mazes keep a frontier a handful of cells wide, so one end
        # is enough; with a few more junctions, meeting in the
        # middle halves the ground covered.
        return _cell_bfs(maze, stride, junctions * 16 >= open_cells)
    start = maze.find(b'S')
    goal = maze.find(b'E')
    s_row, s_col = divmod(start, stride)
    e_row, e_col = divmod(goal, stride)
    manhattan = abs(s_row - e_row) + abs(s_col - e_col)
    if manhattan * total > open_cells * 1500:
        return _cell_bfs(maze, stride, True)
    # Bitset search: the whole frontier advances one level per step
    # of big-integer shifts.  Bit total-1-i holds maze byte i.
    unvisited = open_mask
    front = 1 << (total - 1 - start)
    goal_bit = 1 << (total - 1 - goal)
    unvisited ^= front
    dist = 0
    while front:
        dist += 1
        front = ((front << 1) | (front >> 1)
                 | (front << stride) | (front >> stride)) & unvisited
        if dist >= manhattan and front & goal_bit:
            return dist
        unvisited ^= front
    return -1


def main():
    name = os.listdir('/input')[0]
    with open('/input/' + name, 'rb') as fh:
        data = fh.read()
    answers = [str(solve(maze)) for maze in data.rstrip(b'\n').split(b'\n\n')]
    out = '/output/' + name.rsplit('.', 1)[0] + '.out'
    with open(out, 'w') as fh:
        fh.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
