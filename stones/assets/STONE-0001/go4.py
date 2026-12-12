"""go4.py — 小棋盘围棋规则引擎（STONE-0001 候选 · 4×4 最优谱枚举器的核心）

规则：中国规则（数子法/area scoring）、黑先、禁自杀、简单劫（禁 immediate recapture）。
两连续虚手终局。终局计分：子空皆地（存活子 + 单方控制空点）。

状态（全部可哈希，压进元组）：
    board     : int，每点 2 bit（0 空 / 1 黑 / 2 白），点位 = row*size + col
    player    : 1 黑 / 2 白
    ko        : 劫点（0..size²-1）或 -1（无劫）
    prev_pass : 前一手是否为虚手

已知限制（v0.1）：简单劫 ≠ 全局同型禁着（superko）。多劫循环在本引擎语义下
经逆向归纳自动归为和棋。升级路径：状态中加入局面哈希历史（代价是状态爆炸），
或采用 van der Werf 5×5 求解时的近似方案。此差异会写入任何发布物的规则哈希。
"""

EMPTY, BLACK, WHITE = 0, 1, 2
OPP = {BLACK: WHITE, WHITE: BLACK}

class Board:
    __slots__ = ("size", "nb")

    def __init__(self, size):
        self.size = size
        # 邻接表（预计算）
        self.nb = []
        for p in range(size * size):
            r, c = divmod(p, size)
            ns = []
            if r > 0: ns.append(p - size)
            if r < size - 1: ns.append(p + size)
            if c > 0: ns.append(p - 1)
            if c < size - 1: ns.append(p + 1)
            self.nb.append(ns)

    # ---- 基本位操作 ----
    def get(self, board, p):
        return (board >> (2 * p)) & 3

    def set(self, board, p, color):
        board &= ~(3 << (2 * p))
        return board | (color << (2 * p))

    def _group_and_liberties(self, board, start):
        """从 start 出发的同色棋块及其气。返回 (stones_frozenset, liberties_set)"""
        color = self.get(board, start)
        stones, libs, stack = {start}, set(), [start]
        while stack:
            p = stack.pop()
            for q in self.nb[p]:
                cq = self.get(board, q)
                if cq == EMPTY:
                    libs.add(q)
                elif cq == color and q not in stones:
                    stones.add(q)
                    stack.append(q)
        return frozenset(stones), libs

    def play(self, state, move):
        """move: 0..size²-1 落子，或 -1 虚手。返回新 state；非法返回 None。"""
        board, player, ko, prev_pass = state
        if move == -1:  # 虚手：清劫点；连续两虚手由调用方判终局
            return (board, OPP[player], -1, True)
        if self.get(board, move) != EMPTY or move == ko:
            return None
        nb2 = self.set(board, move, player)
        # 提子：对方无气棋块
        captured = []
        for q in self.nb[move]:
            if self.get(nb2, q) == OPP[player]:
                stones, libs = self._group_and_liberties(nb2, q)
                if not libs:
                    captured.append(stones)
        for stones in captured:
            for s in stones:
                nb2 = self.set(nb2, s, EMPTY)
        # 禁自杀
        _, own_libs = self._group_and_liberties(nb2, move)
        if not own_libs:
            return None
        # 简单劫检测：恰提一子，且落下之子为单子且仅一气
        new_ko = -1
        if len(captured) == 1 and len(captured[0]) == 1:
            _, libs1 = self._group_and_liberties(nb2, move)
            stones1, _ = self._group_and_liberties(nb2, move)
            if len(stones1) == 1 and len(libs1) == 1:
                new_ko = next(iter(captured[0]))
        return (nb2, OPP[player], new_ko, False)

    def legal_moves(self, state):
        """全部合法着（含虚手在最后）。"""
        ms = []
        for p in range(self.size * self.size):
            if self.play(state, p) is not None:
                ms.append(p)
        ms.append(-1)
        return ms

    def pass_ends_game(self, state):
        """当前状态下再虚一手是否终局（前一手已是虚手）。"""
        return state[3]

    def score_diff(self, board):
        """数子法：黑得分 - 白得分（存活子 + 单方控制空点）。"""
        b = w = 0
        seen = [False] * (self.size * self.size)
        for p in range(self.size * self.size):
            c = self.get(board, p)
            if c == BLACK:
                b += 1
            elif c == WHITE:
                w += 1
            elif not seen[p]:
                # 空点区域 flood fill，看邻接颜色
                region, borders, stack = [p], set(), [p]
                seen[p] = True
                while stack:
                    x = stack.pop()
                    for q in self.nb[x]:
                        cq = self.get(board, q)
                        if cq == EMPTY and not seen[q]:
                            seen[q] = True
                            region.append(q)
                            stack.append(q)
                        elif cq != EMPTY:
                            borders.add(cq)
                if borders == {BLACK}:
                    b += len(region)
                elif borders == {WHITE}:
                    w += len(region)
                # 双方邻接（公气/双活）不计
        return b - w

    def initial_state(self):
        return (0, BLACK, -1, False)

    # ---- 引擎无关适配层（与 go4fast 同名同语义）----
    def score_diff_of_state(self, state):
        return self.score_diff(state[0])

    def player_of_state(self, state):
        return state[1]

    def render(self, board):
        sym = {EMPTY: "·", BLACK: "●", WHITE: "○"}
        rows = []
        for r in range(self.size):
            rows.append(" ".join(sym[self.get(board, r * self.size + c)] for c in range(self.size)))
        return "\n".join(rows)
