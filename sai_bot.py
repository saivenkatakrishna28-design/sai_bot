import time

ROWS = 12
COLS = 8
TIME_LIMIT = 0.90
INF = 10**18

NEIGHBORS = {}
CRITICAL = {}

for r in range(ROWS):
    for c in range(COLS):
        nbrs = []
        if r > 0:
            nbrs.append((r - 1, c))
        if r < ROWS - 1:
            nbrs.append((r + 1, c))
        if c > 0:
            nbrs.append((r, c - 1))
        if c < COLS - 1:
            nbrs.append((r, c + 1))
        NEIGHBORS[(r, c)] = nbrs
        CRITICAL[(r, c)] = len(nbrs)


def clone_board(board):
    return [[board[r][c] for c in range(COLS)] for r in range(ROWS)]


def count_occupied(board):
    occupied = 0
    for r in range(ROWS):
        for c in range(COLS):
            if board[r][c][0] is not None and board[r][c][1] > 0:
                occupied += 1
    return occupied


def get_valid_moves(board, player):
    moves = []
    for r in range(ROWS):
        for c in range(COLS):
            owner, _ = board[r][c]
            if owner is None or owner == player:
                moves.append((r, c))
    return moves


def has_any_orb(board, player):
    for r in range(ROWS):
        for c in range(COLS):
            owner, count = board[r][c]
            if owner == player and count > 0:
                return True
    return False


def winner(board):
    p0 = has_any_orb(board, 0)
    p1 = has_any_orb(board, 1)
    if p0 and not p1:
        return 0
    if p1 and not p0:
        return 1
    return None


def apply_move(board, move, player):
    r, c = move
    owner, count = board[r][c]

    if owner is not None and owner != player:
        return None

    new_board = clone_board(board)
    _, count = new_board[r][c]
    new_board[r][c] = (player, count + 1)

    queue = []
    if new_board[r][c][1] >= CRITICAL[(r, c)]:
        queue.append((r, c))

    idx = 0
    while idx < len(queue):
        cr, cc = queue[idx]
        idx += 1

        owner, count = new_board[cr][cc]
        if owner is None or count < CRITICAL[(cr, cc)]:
            continue

        explode_owner = owner
        new_board[cr][cc] = (None, 0)

        for nr, nc in NEIGHBORS[(cr, cc)]:
            _, n_count = new_board[nr][nc]
            new_board[nr][nc] = (explode_owner, n_count + 1)
            if new_board[nr][nc][1] >= CRITICAL[(nr, nc)]:
                queue.append((nr, nc))

    return new_board


def cell_value(r, c):
    crit = CRITICAL[(r, c)]
    if crit == 2:
        return 8.0
    if crit == 3:
        return 4.0
    return 2.0


def danger_score(board, r, c, player):
    owner, count = board[r][c]
    if owner != player:
        return 0.0

    score = 0.0
    for nr, nc in NEIGHBORS[(r, c)]:
        n_owner, n_count = board[nr][nc]
        if n_owner == 1 - player:
            if n_count == CRITICAL[(nr, nc)] - 1:
                score += 7.0
            elif n_count == CRITICAL[(nr, nc)] - 2:
                score += 2.5

    if count == CRITICAL[(r, c)] - 1:
        score *= 1.7

    return score


def chain_potential(board, r, c, player):
    score = 0.0
    for nr, nc in NEIGHBORS[(r, c)]:
        n_owner, n_count = board[nr][nc]
        if n_owner == player:
            if n_count == CRITICAL[(nr, nc)] - 1:
                score += 3.0
            elif n_count == CRITICAL[(nr, nc)] - 2:
                score += 1.2
        elif n_owner == 1 - player:
            if n_count == CRITICAL[(nr, nc)] - 1:
                score += 3.8
            elif n_count == CRITICAL[(nr, nc)] - 2:
                score += 1.5
    return score


def frontier_count(board, r, c):
    owner, _ = board[r][c]
    if owner is None:
        return 0
    cnt = 0
    for nr, nc in NEIGHBORS[(r, c)]:
        n_owner, _ = board[nr][nc]
        if n_owner is not None and n_owner != owner:
            cnt += 1
    return cnt


def evaluate(board, player):
    opp = 1 - player
    w = winner(board)
    if w == player:
        return 10**12
    if w == opp:
        return -10**12

    my_cells = my_orbs = opp_cells = opp_orbs = 0
    my_pos = opp_pos = 0.0
    my_near = opp_near = 0
    my_safe_near = opp_safe_near = 0
    my_danger = opp_danger = 0.0
    my_chain = opp_chain = 0.0
    my_frontier = opp_frontier = 0
    my_stability = opp_stability = 0.0

    occupied = 0

    for r in range(ROWS):
        for c in range(COLS):
            owner, count = board[r][c]
            if owner is None or count == 0:
                continue

            occupied += 1
            pos = cell_value(r, c)
            near = 1 if count == CRITICAL[(r, c)] - 1 else 0
            enemy_adjacent = frontier_count(board, r, c)

            dng = danger_score(board, r, c, owner)
            chn = chain_potential(board, r, c, owner)
            stability = pos * 2.0 - enemy_adjacent * 1.5

            if owner == player:
                my_cells += 1
                my_orbs += count
                my_pos += pos
                my_near += near
                my_danger += dng
                my_chain += chn
                my_stability += stability
                if near and enemy_adjacent == 0:
                    my_safe_near += 1
                if enemy_adjacent > 0:
                    my_frontier += 1
            else:
                opp_cells += 1
                opp_orbs += count
                opp_pos += pos
                opp_near += near
                opp_danger += dng
                opp_chain += chn
                opp_stability += stability
                if near and enemy_adjacent == 0:
                    opp_safe_near += 1
                if enemy_adjacent > 0:
                    opp_frontier += 1

    score = 0.0

    if occupied <= 16:
        score += (my_cells - opp_cells) * 110.0
        score += (my_orbs - opp_orbs) * 12.0
        score += (my_pos - opp_pos) * 24.0
        score += (my_safe_near - opp_safe_near) * 36.0
        score += (my_chain - opp_chain) * 14.0
        score += (my_stability - opp_stability) * 10.0
        score -= (my_danger - opp_danger) * 24.0
    elif occupied <= 42:
        score += (my_cells - opp_cells) * 130.0
        score += (my_orbs - opp_orbs) * 18.0
        score += (my_pos - opp_pos) * 17.0
        score += (my_near - opp_near) * 14.0
        score += (my_safe_near - opp_safe_near) * 28.0
        score += (my_chain - opp_chain) * 18.0
        score += (my_stability - opp_stability) * 8.0
        score -= (my_danger - opp_danger) * 34.0
        score += (opp_frontier - my_frontier) * 7.0
    else:
        score += (my_cells - opp_cells) * 180.0
        score += (my_orbs - opp_orbs) * 26.0
        score += (my_pos - opp_pos) * 11.0
        score += (my_near - opp_near) * 30.0
        score += (my_chain - opp_chain) * 22.0
        score += (my_stability - opp_stability) * 6.0
        score -= (my_danger - opp_danger) * 42.0
        score += (opp_frontier - my_frontier) * 11.0

    return score


def move_priority(board, move, player):
    r, c = move
    _, count = board[r][c]
    crit = CRITICAL[(r, c)]

    score = cell_value(r, c) * 20.0

    if count == crit - 1:
        score += 140.0
    elif count == crit - 2:
        score += 42.0

    for nr, nc in NEIGHBORS[(r, c)]:
        n_owner, n_count = board[nr][nc]
        if n_owner == player and n_count == CRITICAL[(nr, nc)] - 1:
            score += 20.0
        elif n_owner == 1 - player and n_count == CRITICAL[(nr, nc)] - 1:
            score += 32.0
        elif n_owner == 1 - player and n_count == CRITICAL[(nr, nc)] - 2:
            score += 8.0

    score += chain_potential(board, r, c, player) * 6.0
    score -= danger_score(board, r, c, player) * 5.0
    return score


def ordered_moves(board, player):
    moves = get_valid_moves(board, player)
    moves.sort(key=lambda mv: move_priority(board, mv, player), reverse=True)
    return moves


def opponent_has_immediate_win(board, player):
    opp = 1 - player
    moves = ordered_moves(board, opp)[:5]
    for mv in moves:
        nxt = apply_move(board, mv, opp)
        if nxt is not None and winner(nxt) == opp:
            return True
    return False


def safe_moves(board, player):
    moves = ordered_moves(board, player)
    safe = []
    risky = []

    for mv in moves[:10]:
        nxt = apply_move(board, mv, player)
        if nxt is None:
            continue
        if opponent_has_immediate_win(nxt, player):
            risky.append(mv)
        else:
            safe.append(mv)

    return safe + risky


def board_key(board):
    rows = []
    for r in range(ROWS):
        row = []
        for c in range(COLS):
            row.append(board[r][c])
        rows.append(tuple(row))
    return tuple(rows)


def alphabeta(board, depth, alpha, beta, maximizing, root_player, start, memo):
    if time.time() - start > TIME_LIMIT:
        return evaluate(board, root_player)

    w = winner(board)
    if w is not None:
        return 10**12 if w == root_player else -10**12

    if depth == 0:
        return evaluate(board, root_player)

    key = (board_key(board), depth, maximizing, root_player)
    if key in memo:
        return memo[key]

    current = root_player if maximizing else 1 - root_player
    occupied = count_occupied(board)

    if occupied <= 16:
        branch = 10
    elif occupied <= 40:
        branch = 8
    else:
        branch = 6

    moves = ordered_moves(board, current)[:branch]

    if maximizing:
        best = -INF
        for mv in moves:
            if time.time() - start > TIME_LIMIT:
                break
            nxt = apply_move(board, mv, current)
            if nxt is None:
                continue
            val = alphabeta(nxt, depth - 1, alpha, beta, False, root_player, start, memo)
            if val > best:
                best = val
            if best > alpha:
                alpha = best
            if beta <= alpha:
                break
    else:
        best = INF
        for mv in moves:
            if time.time() - start > TIME_LIMIT:
                break
            nxt = apply_move(board, mv, current)
            if nxt is None:
                continue
            val = alphabeta(nxt, depth - 1, alpha, beta, True, root_player, start, memo)
            if val < best:
                best = val
            if best < beta:
                beta = best
            if beta <= alpha:
                break

    memo[key] = best
    return best


def opening_move(board, player):
    preferred = [
        (0, 0), (0, COLS - 1), (ROWS - 1, 0), (ROWS - 1, COLS - 1),
        (0, 1), (1, 0), (0, COLS - 2), (1, COLS - 1),
        (ROWS - 2, 0), (ROWS - 1, 1), (ROWS - 2, COLS - 1), (ROWS - 1, COLS - 2),
        (1, 1), (1, COLS - 2), (ROWS - 2, 1), (ROWS - 2, COLS - 2)
    ]
    valid = set(get_valid_moves(board, player))
    for mv in preferred:
        if mv in valid:
            return mv
    return None


def get_move(state, player_id):
    start = time.time()
    board = [[state[r][c] for c in range(COLS)] for r in range(ROWS)]

    moves = safe_moves(board, player_id)
    if not moves:
        return (0, 0)

    occupied = count_occupied(board)

    if occupied == 0:
        mv = opening_move(board, player_id)
        if mv is not None:
            return mv

    for mv in moves[:6]:
        nxt = apply_move(board, mv, player_id)
        if nxt is not None and winner(nxt) == player_id:
            return mv

    if occupied <= 10:
        depth = 3
        candidates = moves[:8]
    elif occupied <= 24:
        depth = 3
        candidates = moves[:7]
    elif occupied <= 45:
        depth = 2
        candidates = moves[:6]
    else:
        depth = 1
        candidates = moves[:5]

    best_move = candidates[0]
    best_score = -INF
    memo = {}

    for mv in candidates:
        if time.time() - start > TIME_LIMIT:
            break
        nxt = apply_move(board, mv, player_id)
        if nxt is None:
            continue
        score = alphabeta(nxt, depth, -INF, INF, False, player_id, start, memo)
        if score > best_score:
            best_score = score
            best_move = mv

    return best_move