"""go4fast.py — 位棋盘引擎（go4.py 的高性能版，接口一致）

状态打包为单个 int：
    bits [0, N²)      : 黑子位
    bits [N², 2N²)    : 白子位
    bit  2N²          : 轮走方（0=黑，1=白）
    bits [2N²+1, 2N²+1+⌈log2(N²+1)⌉) : 劫点+1（0=无劫）
    再下一位           : 前一手是否虚手

规则与 go4.py 完全一致：中国规则、禁自杀、简单劫、两虚手终局、数子法计分。
验证方式：test_go4.py 全部测试 + 与参考引擎的 2×2/3×3 状态数/值逐一对表。
"""

EMPTY, BLACK, WHITE = 0, 1, 2
OPP = {BLACK: WHITE, WHITE: BLACK}


class BoardFast:
    __slots__ = ("size", "npts", "nb_mask", "col0", "colmax", "ko_bits", "ko_shift", "pp_bit", "allmask", "_sym_luts")

    def __init__(self, size):
        self.size = size
        self.npts = size * size
        # 邻接位掩码
        self.nb_mask = []
        for p in range(self.npts):
            r, c = divmod(p, size)
            m = 0
            if r > 0: m |= 1 << (p - size)
            if r < size - 1: m |= 1 << (p + size)
            if c > 0: m |= 1 << (p - 1)
            if c < size - 1: m |= 1 << (p + 1)
            self.nb_mask.append(m)
        # 列掩码（防左右移位跨行）
        self.col0 = sum(1 << (r * size) for r in range(size))
        self.colmax = sum(1 << (r * size + size - 1) for r in range(size))
        # 状态布局
        self.ko_bits = (self.npts).bit_length() + 1  # 存 ko+1
        self.ko_shift = 2 * self.npts + 1
        self.pp_bit = self.ko_shift + self.ko_bits
        self.allmask = (1 << self.npts) - 1
        # D4 对称群（8 个置换）+ 位掩码变换查找表（低/高字节各一张；要求 npts ≤ 16）
        def pid(r, c):
            return r * size + c
        base = [(r, c) for r in range(size) for c in range(size)]
        def mk(fn):
            return [pid(*fn(r, c, size)) for (r, c) in base]
        perms = [
            mk(lambda r, c, n: (r, c)),
            mk(lambda r, c, n: (c, n - 1 - r)),
            mk(lambda r, c, n: (n - 1 - r, n - 1 - c)),
            mk(lambda r, c, n: (n - 1 - c, r)),
            mk(lambda r, c, n: (r, n - 1 - c)),
            mk(lambda r, c, n: (n - 1 - r, c)),
            mk(lambda r, c, n: (c, r)),
            mk(lambda r, c, n: (n - 1 - c, n - 1 - r)),
        ]
        self._sym_luts = []
        for perm in perms:
            lut_lo = [0] * 256
            lut_hi = [0] * 256
            for b in range(256):
                lo = hi = 0
                for i in range(8):
                    if (b >> i) & 1:
                        if i < self.npts:
                            lo |= 1 << perm[i]
                        if 8 + i < self.npts:
                            hi |= 1 << perm[8 + i]
                lut_lo[b] = lo
                lut_hi[b] = hi
            self._sym_luts.append((lut_lo, lut_hi, perm))

    # ---- 状态打包/解包 ----
    def pack(self, bm, wm, player, ko, prev_pass):
        s = bm | (wm << self.npts)
        if player == WHITE:
            s |= 1 << (2 * self.npts)
        s |= (ko + 1) << self.ko_shift
        if prev_pass:
            s |= 1 << self.pp_bit
        return s

    def unpack(self, s):
        bm = s & ((1 << self.npts) - 1)
        wm = (s >> self.npts) & ((1 << self.npts) - 1)
        player = WHITE if (s >> (2 * self.npts)) & 1 else BLACK
        ko = ((s >> self.ko_shift) & ((1 << self.ko_bits) - 1)) - 1
        prev_pass = bool((s >> self.pp_bit) & 1)
        return bm, wm, player, ko, prev_pass

    def _flood(self, seed, mask):
        """从 seed 位出发，在 mask 内做连通洪泛。"""
        g = seed
        while True:
            e = g | ((((g >> self.size) | (g << self.size)) |
                      ((g & ~self.col0) >> 1) | ((g & ~self.colmax) << 1)) & mask)
            if e == g:
                return g
            g = e

    def _libs_of_group(self, g, occupied):
        nb = ((g >> self.size) | (g << self.size) |
              ((g & ~self.col0) >> 1) | ((g & ~self.colmax) << 1))
        return nb & ~occupied & self.allmask  # allmask 挡掉越出棋盘的移位比特

    def play(self, state, move):
        bm, wm, player, ko, prev_pass = self.unpack(state)
        if move == -1:
            return self.pack(bm, wm, OPP[player], -1, True)
        occ = bm | wm
        bit = 1 << move
        if occ & bit or move == ko:
            return None
        if player == BLACK:
            bm |= bit
        else:
            wm |= bit
        mover = bm if player == BLACK else wm
        opp = wm if player == BLACK else bm
        occ = bm | wm
        # 提子
        captured_stones = 0
        captured_last = -1
        nb = self.nb_mask[move]
        om = opp
        tmp = nb & opp
        checked = 0
        while tmp:
            low = tmp & -tmp
            tmp ^= low
            if checked & low:
                continue
            g = self._flood(low, opp)
            checked |= g
            libs = self._libs_of_group(g, occ)
            if libs == 0:
                opp &= ~g
                captured_stones += g.bit_count()
                captured_last = low.bit_length() - 1
                occ = bm | wm  # 注意 opp 变了，occ 稍后重算
        if player == BLACK:
            wm = opp
        else:
            bm = opp
        occ = bm | wm
        # 禁自杀
        mygroup = self._flood(bit, mover)
        if self._libs_of_group(mygroup, occ) == 0:
            return None
        # 简单劫：恰提一子 + 落子为单子且仅一气
        new_ko = -1
        if captured_stones == 1 and mygroup == bit:
            libs = self._libs_of_group(bit, occ)
            if libs.bit_count() == 1:
                new_ko = captured_last
        return self.pack(bm, wm, OPP[player], new_ko, False)

    def legal_moves(self, state):
        bm, wm, _p, ko, _pp = self.unpack(state)
        occ = bm | wm
        ms = []
        for p in range(self.npts):
            if not (occ >> p) & 1 and p != ko:
                if self.play(state, p) is not None:
                    ms.append(p)
        ms.append(-1)
        return ms

    def pass_ends_game(self, state):
        return bool((state >> self.pp_bit) & 1)

    def score_diff(self, state_or_bm):
        """数子法。入参为打包状态或 (bm, wm) 元组。"""
        if isinstance(state_or_bm, tuple):
            bm, wm = state_or_bm
        else:
            bm, wm, _p, _k, _pp = self.unpack(state_or_bm)
        occ = bm | wm
        b = bm.bit_count()
        w = wm.bit_count()
        empty = ~occ & ((1 << self.npts) - 1)
        while empty:
            low = empty & -empty
            region = self._flood(low, empty)
            empty &= ~region
            nb = self._libs_of_group(region, region)  # 区域的外围点（含占用点）
            touches_b = bool(nb & bm)
            touches_w = bool(nb & wm)
            if touches_b and not touches_w:
                b += region.bit_count()
            elif touches_w and not touches_b:
                w += region.bit_count()
        return b - w

    def canon(self, s):
        """状态的 D4 对称规范形：8 个对称像中取打包值最小者。
        棋盘对称下得分、轮走方、终局性全部不变；劫点随点集一起置换。"""
        bm, wm, player, ko, pp = self.unpack(s)
        best = None
        for lut_lo, lut_hi, perm in self._sym_luts:
            bm2 = lut_lo[bm & 0xFF] | lut_hi[(bm >> 8) & 0xFF]
            wm2 = lut_lo[wm & 0xFF] | lut_hi[(wm >> 8) & 0xFF]
            ko2 = perm[ko] if ko >= 0 else -1
            cand = self.pack(bm2, wm2, player, ko2, pp)
            if best is None or cand < best:
                best = cand
        return best

    def initial_state(self):
        return self.pack(0, 0, BLACK, -1, False)

    # ---- 引擎无关适配层（与 go4 同名同语义）----
    def score_diff_of_state(self, state):
        return self.score_diff(state)

    def player_of_state(self, state):
        return WHITE if (state >> (2 * self.npts)) & 1 else BLACK

    def render(self, state):
        bm, wm, _p, _k, _pp = self.unpack(state)
        rows = []
        for r in range(self.size):
            row = []
            for c in range(self.size):
                p = r * self.size + c
                row.append("●" if (bm >> p) & 1 else ("○" if (wm >> p) & 1 else "·"))
            rows.append(" ".join(row))
        return "\n".join(rows)


# 兼容层：让 enumerate.py / test_go4.py 不经修改即可切换引擎
Board = BoardFast
