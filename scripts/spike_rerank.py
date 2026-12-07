"""Spike MIG-02 follow-up: kesetaraan Qwen3-Reranker-0.6B INT4 (OpenVINO GenAI
`TextRerankPipeline`, GPU) vs referensi HF/PyTorch FP32.

    scripts\\conda-run.bat python scripts\\spike_rerank.py                 :: artefak seed (INT4)
    scripts\\conda-run.bat python scripts\\spike_rerank.py --ir <folder> --name int8

Referensi = format & skor model card Qwen3-Reranker (prompt yes/no, skor = softmax([no, yes])[yes])
lewat transformers di torch CPU FP32, HANYA sebagai pembanding. Kandidat = jalur produksi
(OVRerankBackend + config seed, termasuk query_template/document_template) di GPU.
Bobot sumber: local_models/hf_src/qwen3-reranker-0.6b (unduh lewat scripts/_hfhttp.py).
Hasil: local_models/spike/qwen3-reranker/<name>.json (+ ref.json, dipakai ulang)."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SRC = ROOT / "local_models" / "hf_src" / "qwen3-reranker-0.6b"
SEED_ALIAS = "local/qwen3-reranker-0.6b"
OUT = ROOT / "local_models" / "spike" / "qwen3-reranker"
MAX_LENGTH = 2048
TIE = 0.05  # selisih skor referensi yang dianggap seri
INSTRUCTION = "Given a web search query, retrieve relevant passages that answer the query"
PREFIX = (
    "<|im_start|>system\nJudge whether the Document meets the requirements based on the Query "
    'and the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>\n'
    "<|im_start|>user\n"
)
SUFFIX = "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"

# (query, dokumen) campuran ID/EN; tiap query punya dokumen relevan, setengah relevan, dan pengecoh
EVAL: list[tuple[str, list[str]]] = [
    (
        "Berapa kenaikan penjualan kopi kemasan kuartal ketiga?",
        [
            "Penjualan kopi kemasan naik 12% pada kuartal ketiga.",
            "Harga bahan baku gula diperkirakan stabil hingga akhir tahun.",
            "Kopi susu gula aren menjadi menu terlaris di gerai kami.",
            "Laporan keuangan tahunan dirilis akhir Maret.",
            "Q3 packaged coffee revenue grew twelve percent year over year.",
            "Pabrik di Karawang beroperasi tiga shift sejak Oktober.",
        ],
    ),
    (
        "What is the capital of Australia?",
        [
            "Canberra is the capital city of Australia.",
            "Sydney is the largest city in Australia.",
            "Ibu kota Australia adalah Canberra, bukan Sydney.",
            "Kangaroos are native to Australia.",
            "Jakarta adalah ibu kota Indonesia.",
            "The Australian dollar fell against the US dollar.",
        ],
    ),
    (
        "Bagaimana cara mengatasi error DLL load failed OpenVINO di Windows?",
        [
            "Jalankan lewat scripts conda-run agar PATH Library\\bin conda diatur.",
            "OpenVINO mendukung inferensi di CPU, GPU, dan NPU Intel.",
            "DLL load failed biasanya terjadi karena PATH tidak memuat folder bin dependensi.",
            "Resep nasi goreng kampung dengan terasi.",
            "Windows 11 menambah fitur snap layout.",
            "Install the Visual C++ redistributable if a DLL is missing.",
        ],
    ),
    (
        "Which payment method do most survey respondents prefer?",
        [
            "Survei menunjukkan 60% responden memilih pembayaran dompet digital.",
            "Most respondents preferred e-wallets over cash and cards.",
            "Biaya iklan per klik naik menjelang Hari Belanja Nasional.",
            "Credit card fraud cases dropped last year.",
            "Program loyalitas meningkatkan pembelian ulang sebesar delapan persen.",
            "The survey had 1,200 respondents across five cities.",
        ],
    ),
    (
        "def binary_search python implementation",
        [
            "def binary_search(a, x):\n    lo, hi = 0, len(a)\n    while lo < hi:\n"
            "        mid = (lo + hi) // 2\n        if a[mid] < x: lo = mid + 1\n"
            "        else: hi = mid\n    return lo",
            "Binary search finds an element in a sorted array in O(log n).",
            "def bubble_sort(a):\n    for i in range(len(a)):\n        pass",
            "Pencarian biner membagi rentang menjadi dua setiap langkah.",
            "A binary tree has at most two children per node.",
            "Python 3.13 menghapus beberapa modul lama.",
        ],
    ),
    (
        "Siapa yang mendapat pendanaan seri B?",
        [
            "Startup agritech itu mendapat pendanaan seri B.",
            "Series B funding usually follows product-market fit.",
            "Distributor di Surabaya meminta tambahan stok untuk musim liburan.",
            "Investor ventura memimpin putaran seri A perusahaan logistik.",
            "Ekspor kerajinan rotan ke Eropa tumbuh dua digit.",
            "The agritech startup closed a Series B round led by regional VCs.",
        ],
    ),
]


def _fmt(query: str, doc: str) -> str:
    return f"{PREFIX}<Instruct>: {INSTRUCTION}\n<Query>: {query}\n<Document>: {doc}{SUFFIX}"


def reference() -> list[list[float]]:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(SRC, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(SRC, torch_dtype=torch.float32).eval()
    yes, no = tok.convert_tokens_to_ids("yes"), tok.convert_tokens_to_ids("no")
    out = []
    with torch.inference_mode():
        for query, docs in EVAL:
            enc = tok(
                [_fmt(query, d) for d in docs],
                padding=True,
                truncation=True,
                max_length=MAX_LENGTH,
                return_tensors="pt",
            )
            logits = model(**enc).logits[:, -1, [no, yes]]
            out.append(torch.softmax(logits.float(), dim=-1)[:, 1].tolist())
    return out


def candidate(ir: str | None = None) -> list[list[float]]:
    """Jalur produksi: OVRerankBackend dengan spec dari seed (template prompt ikut terpakai).
    `ir` = folder IR lain (mis. ekspor INT8) untuk perbandingan; sha256 tidak diperiksa."""
    import asyncio

    from runtime.backends.ov_rerank_backend import OVRerankBackend
    from runtime.core.catalog import LocalModelSpec
    from scripts._seedfile import load_seed

    m = next(m for m in load_seed()["models"] if m["alias"] == SEED_ALIAS)
    fields = ("alias", "upstream_name", "device", "runtime_backend", "model_type")
    spec = LocalModelSpec(
        **{k: m[k] for k in fields},
        artifact_path=ir or m["artifact_path"],
        artifact_sha256=None if ir else m.get("artifact_sha256"),
        config=m["config"],
    )

    async def run() -> list[list[float]]:
        backend = OVRerankBackend(spec)
        await backend.load()
        out = []
        for query, docs in EVAL:
            res = await backend.rerank({"query": query, "documents": docs})
            scores = {r["index"]: r["relevance_score"] for r in res["results"]}
            out.append([float(scores[i]) for i in range(len(docs))])
        return out

    return asyncio.run(run())


def _ranks(xs: list[float]) -> list[int]:
    order = sorted(range(len(xs)), key=lambda i: -xs[i])
    ranks = [0] * len(xs)
    for r, i in enumerate(order):
        ranks[i] = r
    return ranks


def spearman(a: list[float], b: list[float]) -> float:
    ra, rb, n = _ranks(a), _ranks(b), len(a)
    return 1 - 6 * sum((x - y) ** 2 for x, y in zip(ra, rb, strict=True)) / (n * (n * n - 1))


def compare(ref: list[list[float]], cand: list[list[float]]) -> dict[str, Any]:
    """top1_match: dokumen teratas kandidat (hampir) sama relevannya dengan teratas referensi
    (selisih ≤ TIE); dokumen seri tidak dihitung salah. label: relevan bila skor ≥ 0,5."""
    per_query: list[dict[str, Any]] = []
    for (query, _), r, c in zip(EVAL, ref, cand, strict=True):
        top = lambda xs, k: sorted(range(len(xs)), key=lambda i: -xs[i])[:k]  # noqa: E731
        per_query.append(
            {
                "query": query,
                "spearman": round(spearman(r, c), 4),
                "top1_match": r[top(c, 1)[0]] >= max(r) - TIE,
                "top3_set_match": set(top(r, 3)) == set(top(c, 3)),
                "max_abs_diff": round(max(abs(x - y) for x, y in zip(r, c, strict=True)), 4),
                "ref": [round(x, 4) for x in r],
                "ov": [round(x, 4) for x in c],
            }
        )
    pairs = [(x, y) for r, c in zip(ref, cand, strict=True) for x, y in zip(r, c, strict=True)]
    diffs = [abs(x - y) for x, y in pairs]
    result: dict[str, Any] = {
        "queries": len(EVAL),
        "pairs": len(diffs),
        "top1_agreement": sum(q["top1_match"] for q in per_query) / len(per_query),
        "top3_set_agreement": sum(q["top3_set_match"] for q in per_query) / len(per_query),
        "spearman_mean": round(sum(q["spearman"] for q in per_query) / len(per_query), 4),
        "spearman_min": min(q["spearman"] for q in per_query),
        "label_agreement": round(sum((x >= 0.5) == (y >= 0.5) for x, y in pairs) / len(pairs), 4),
        "mean_abs_diff": round(sum(diffs) / len(diffs), 4),
        "max_abs_diff": round(max(diffs), 4),
        "per_query": per_query,
    }
    result["passed"] = result["top1_agreement"] == 1.0 and result["label_agreement"] >= 0.9
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ir", help="folder IR pembanding (default: artefak seed)")
    ap.add_argument("--name", default="int4", help="nama file hasil")
    args = ap.parse_args()
    if not SRC.exists():
        print(f"sumber HF tidak ada: {SRC}")
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    ref_file = OUT / "ref.json"
    if not ref_file.exists():
        ref_file.write_text(json.dumps(reference()))
    result = compare(json.loads(ref_file.read_text()), candidate(args.ir))
    (OUT / f"{args.name}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
    print(json.dumps({k: v for k, v in result.items() if k != "per_query"}, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
