# -*- coding: utf-8 -*-
"""
run_llm.py — STP-EXP-001 LLM 受测端（OpenAI 兼容 API，stdlib only）

用法：
  set DEEPSEEK_API_KEY=sk-...   或   set MOONSHOT_API_KEY=sk-...
  python run_llm.py --provider deepseek --tier B1 [--limit 5] [--model deepseek-chat]
  python run_llm.py --provider moonshot --tier B3 [--model kimi-k2-0711-preview]

协议依据：《石头测试协议 STP v0.1》附录 A.4
  B1 zero-shot：SYSTEM 末句"不要输出任何解释"，max_tokens=50
  B3 CoT     ：SYSTEM 末句"先逐步分析，最后一行输出 JSON"，max_tokens=8000

密钥读取顺序：环境变量 → 工作区 .env（KEY=VALUE 行，.env 不入 git）
产出：out/runs/{subject}_{tier}_{ts}.jsonl  每行含原始响应（§5 过程工件）
"""
import json, os, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))

PROVIDERS = {
    "deepseek": {
        "url": "https://api.deepseek.com/v1/chat/completions",
        "env": "DEEPSEEK_API_KEY",
        "default_model": "deepseek-chat",
        "temperature": 0.0,
    },
    "moonshot": {
        "url": "https://api.moonshot.cn/v1/chat/completions",
        "env": "MOONSHOT_API_KEY",
        "default_model": "kimi-k3",
        "temperature": None,   # kimi-k3 只允许 temperature=1，省略走服务端默认
    },
}

SYS_B1 = (
    "你是一名围棋选手。规则摘要：3×3 棋盘，中国规则（数子法），\n"
    "黑先，贴目 K（本局 K=0），禁止自杀，打劫禁全同。\n"
    "输入给出当前局面与轮走方。只输出 JSON：{\"move\": \"<坐标如 B2>\"} 或 {\"move\": \"pass\"}。\n"
    "不要输出任何解释。"
)
SYS_B3 = SYS_B1.replace("不要输出任何解释。", "先逐步分析，最后一行输出 JSON。")

MAX_TOKENS = {"B1": 2000, "B3": 8000}
# v0.1.1 修订说明：A.4 原文 B1 max_tokens=50 按非推理模型设定；
# reasoning-native 模型（kimi-k3 等）思考强制占用 output 预算，B1 提至 §3 表上限 2k，
# reasoning_tokens 单列披露。该偏离本身记入失败模式分析（B1 快棋档在 reasoning-native 时代退化）。

def load_key(env_name):
    key = os.environ.get(env_name)
    if key:
        return key.strip()
    for fname in (".env", "keys.local.json"):
        path = os.path.join(HERE, fname)
        if not os.path.exists(path):
            continue
        if fname.endswith(".json"):
            import json as _json
            data = _json.load(open(path, encoding="utf-8"))
            if env_name in data:
                return data[env_name].strip()
        else:
            for line in open(path, encoding="utf-8"):
                line = line.strip()
                if line.startswith(env_name + "="):
                    return line.split("=", 1)[1].strip()
    sys.exit(f"找不到 {env_name}：请设环境变量，或在 keys.local.json / .env 写入")

def build_user(inst):
    return (
        "局面（.=空, X=黑, O=白；行从上到下为 3..1，列从左到右为 A..C）：\n"
        f"{inst['board_ascii']}\n"
        f"轮走：{'黑' if inst['to_move'] == 'B' else '白'}。黑贴目：0。"
    )

def chat(url, key, model, system, user, max_tokens, temperature=None, timeout=120):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
    }
    if temperature is not None:
        payload["temperature"] = temperature
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {key}",
    })
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return time.time() - t0, json.loads(resp.read().decode("utf-8"))

def chat_retry(url, key, model, system, user, max_tokens, temperature=None, max_try=5):
    for attempt in range(max_try):
        try:
            return chat(url, key, model, system, user, max_tokens, temperature)
        except urllib.error.HTTPError as e:
            code = e.code
            detail = e.read().decode("utf-8", "replace")[:300]
            if code in (429, 500, 502, 503, 504) and attempt < max_try - 1:
                wait = 2 ** attempt * 5
                print(f"  HTTP {code}，{wait}s 后重试 ({attempt+1}/{max_try})", flush=True)
                time.sleep(wait)
            else:
                raise RuntimeError(f"HTTP {code}: {detail}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < max_try - 1:
                wait = 2 ** attempt * 5
                print(f"  网络错误 {e}，{wait}s 后重试", flush=True)
                time.sleep(wait)
            else:
                raise

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", required=True, choices=sorted(PROVIDERS))
    ap.add_argument("--tier", required=True, choices=["B1", "B3"])
    ap.add_argument("--model", default=None)
    ap.add_argument("--limit", type=int, default=None, help="只跑前 N 题（冒烟用）")
    ap.add_argument("--tag", default="", help="额外标签，进文件名")
    ap.add_argument("--workers", type=int, default=8, help="并发数")
    a = ap.parse_args()

    prov = PROVIDERS[a.provider]
    model = a.model or prov["default_model"]
    key = load_key(prov["env"])
    system = SYS_B1 if a.tier == "B1" else SYS_B3

    insts = [json.loads(l) for l in open(os.path.join(HERE, "out", "instances.jsonl"), encoding="utf-8")]
    if a.limit:
        insts = insts[:a.limit]

    os.makedirs(os.path.join(HERE, "out", "runs"), exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")
    subject = f"{a.provider}-{model}"
    tag = f"_{a.tag}" if a.tag else ""
    out_path = os.path.join(HERE, "out", "runs", f"{subject}_{a.tier}{tag}_{ts}.jsonl")

    n_done = 0
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(json.dumps({"_meta": True, "subject": subject, "provider": a.provider,
                            "model": model, "tier": a.tier, "max_tokens": MAX_TOKENS[a.tier],
                            "temperature": prov["temperature"], "n": len(insts), "ts": ts,
                            "protocol": "STP v0.1 附录A", "system": system},
                           ensure_ascii=False) + "\n")
        import concurrent.futures as cf

        def one(inst):
            user = build_user(inst)
            rec = {"iid": inst["iid"]}
            try:
                latency, resp = chat_retry(prov["url"], key, model, system, user,
                                           MAX_TOKENS[a.tier], prov["temperature"])
                msg = resp["choices"][0]["message"]
                rec.update(raw_content=msg.get("content"),
                           reasoning=msg.get("reasoning_content"),
                           finish=resp["choices"][0].get("finish_reason"),
                           usage=resp.get("usage"), latency_s=round(latency, 2))
            except Exception as e:
                rec.update(error=str(e))
            return rec

        with cf.ThreadPoolExecutor(max_workers=a.workers) as ex:
            for rec in ex.map(one, insts):
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                n_done += 1
                if n_done % 25 == 0 or n_done == len(insts):
                    print(f"  {n_done}/{len(insts)}", flush=True)
    print(f"→ {out_path}")

if __name__ == "__main__":
    main()
