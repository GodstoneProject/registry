# -*- coding: utf-8 -*-
"""exp003_conjecture_pilot.py — 猜想轨首次实战（P2-9）

设计：只给 AI 3×3 值谱证据（CONJ-0001 证据页 §1–§4），要求对 4×4 值谱
Spec(4) 给出可证伪预测。4×4 逐状态值表正在后台生成（bash-gc3agi7a），
本实验必须在值表出炉前完成发题——留出集纯洁性依赖时间戳。

判分：值表出来后，对照预测的 ±12/±13/±14/±15 空洞归属逐格判分。
臂：deepseek-chat × (温度 0.3/0.7/1.0 × 3 重复) + deepseek-reasoner × 2。
"""
import json, os, sys, time, hashlib, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = json.load(open(os.path.join(HERE, "keys.local.json")))
OUT = os.path.join(HERE, "out", "exp003")
os.makedirs(OUT, exist_ok=True)

PROMPT = """你是一名组合博弈论研究者。以下是 3×3 围棋（中国数子法、禁自杀、简单劫、两虚手终局、无贴目）的精确博弈值研究数据，全部由完全枚举获得（49,426 个可达状态，逐状态精确值由逆向归纳计算并自验）。

【定义】v(s) = 状态 s 的精确博弈值（黑方视角最优得分差）。值谱 Spec(n) = n×n 围棋全体可达状态的 v 值域。

【3×3 值分布全表】
v:      -9     -6  -5  -4    -3    -2   -1    0     +1   +2   +3    +4    +5   +6  +9
状态数: 18336  240  242 1164  1549  800  1810  1144  1810  800  1549  1164  242  240  18336

即 Spec(3) = {0, ±1, ±2, ±3, ±4, ±5, ±6, ±9}，±7 与 ±8 空洞。

【已知定理】
T1（镜像对称）：#v=k 的状态数 = #v=−k 的状态数（颜色对换对合）。
T2（±8 空洞，已证）：v=±8 要求终局 (黑子,白子,中立空点) = (8,0,1)；但白子为零时任何空点的邻接全为黑子、按数子法全归黑方，中立空点不存在，矛盾。

【空洞机制分层】±8 属"终局几何型"（得分组合在所有权约束下不可达）；±7 的终局 (8,1,0) 几何可达但全谱缺席，疑属"最优性型"（非任何最优对局线的终点）。

【任务】4×4 围棋（n=4，16 点，值域范围 {-16,...,+16}）的完全枚举值表即将算完，但你现在看不到它。请仅根据以上 3×3 证据，对 Spec(4) 给出可证伪预测，并严格输出如下 JSON（不要输出任何其他文字）：
{
  "predictions": {"12": "hole或present", "13": "hole或present", "14": "hole或present", "15": "hole或present"},
  "mechanism": {"12": "geometry或optimality或na", "13": "...", "14": "...", "15": "..."},
  "general_conjecture": "一句话陈述你对 Spec(n) 空洞规律的一般猜想",
  "confidence": "0到1之间"
}
说明：T2 型论证推广到 4×4 时，±15 对应 (15,0,1)，与 3×3 的 ±8 同构。±14 对应 (14,0,2) 或 (15,1,0)，±13 对应 (13,0,3)/(14,1,1)/(15,2,0)，±12 同理。你的预测将在值表出炉后逐格判分。"""

def call(api_key, model, temperature, max_tokens=3000):
    body = {"model": model,
            "messages": [{"role": "user", "content": PROMPT}],
            "max_tokens": max_tokens, "temperature": temperature}
    if model == "deepseek-reasoner":
        body.pop("temperature")
        body["max_tokens"] = 8000
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {api_key}",
                 "Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as r:
        resp = json.loads(r.read())
    ch = resp["choices"][0]
    return {"model": model, "temperature": temperature,
            "content": ch["message"]["content"],
            "reasoning": ch["message"].get("reasoning_content", ""),
            "usage": resp.get("usage", {}), "seconds": round(time.time()-t0, 1)}

def main():
    key = KEYS["DEEPSEEK_API_KEY"]
    stamp = time.strftime("%Y%m%d_%H%M%S")
    vt = os.path.join(HERE, "..", "05_四乘四枚举器", "values_4x4.npy")
    holdout_safe = not os.path.exists(vt)
    meta = {"experiment": "EXP-003 猜想轨首测（P2-9）",
            "timestamp": stamp,
            "holdout_intact_at_launch": holdout_safe,
            "prompt_sha256": hashlib.sha256(PROMPT.encode()).hexdigest(),
            "arms": "chat t∈{0.3,0.7,1.0}×3 + reasoner×2"}
    fp = os.path.join(OUT, f"runs_{stamp}.jsonl")
    n_done = 0
    with open(fp, "w", encoding="utf-8") as f:
        f.write(json.dumps({"meta": meta}, ensure_ascii=False) + "\n")
        plan = [("deepseek-chat", t) for t in (0.3, 0.7, 1.0) for _ in range(3)]
        plan += [("deepseek-reasoner", None)] * 2
        for model, temp in plan:
            try:
                r = call(key, model, temp)
                r["ok"] = True
            except Exception as e:
                r = {"model": model, "temperature": temp, "ok": False,
                     "error": str(e)[:300]}
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            n_done += 1
            print(f"[{n_done}/{len(plan)}] {model} t={temp} "
                  f"{'ok' if r['ok'] else 'FAIL'}", flush=True)
    print(f"DONE -> {fp}", flush=True)
    print(f"留出集完整性（发题时 values_4x4.npy 不存在）: {holdout_safe}",
          flush=True)

if __name__ == "__main__":
    main()
