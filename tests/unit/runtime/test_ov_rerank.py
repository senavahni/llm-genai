"""MIG-02: backend `openvino_rerank` (TextRerankPipeline) dengan `openvino_genai` palsu."""

import pytest

from app.utils.errors import CapabilityNotSupported, InputTooLong, InvalidRequestError
from runtime.backends import create_backend, ov_common, ov_rerank_backend
from runtime.backends.ov_rerank_backend import OVRerankBackend
from runtime.core.artifacts import sha256_artifact
from runtime.core.catalog import LocalModelSpec
from tests.fakes import fake_genai

DOCS = ["kucing tidur di sofa", "harga saham naik", "kucing makan ikan", "cuaca cerah"]


@pytest.fixture
def fake(monkeypatch):
    monkeypatch.setattr(ov_rerank_backend, "genai", fake_genai.module)
    fake_genai.TextRerankPipeline.instances.clear()
    ov_common._verified.clear()
    return fake_genai


@pytest.fixture
def spec(tmp_path):
    model = tmp_path / "qwen3-reranker-0.6b-int4"
    model.mkdir()
    (model / "openvino_model.xml").write_text("ir")

    def make(**config):
        cfg = {"device": "GPU", "max_batch": 2, "cache_dir": str(tmp_path / "cache"), **config}
        return LocalModelSpec(
            alias="local/qwen3-reranker-0.6b",
            upstream_name="qwen3-reranker-0.6b",
            device="gpu",
            runtime_backend="openvino_rerank",
            model_type="rerank",
            artifact_path=str(model),
            artifact_sha256=sha256_artifact(model),
            config=cfg,
        )

    return make


async def _loaded(spec) -> OVRerankBackend:
    backend = OVRerankBackend(spec)
    await backend.load()
    return backend


def test_factory_creates_rerank_backend(spec):
    assert isinstance(create_backend(spec()), OVRerankBackend)


async def test_load_on_gpu_with_batch_top_n(fake, spec):
    backend = await _loaded(spec(max_input_tokens=1024))

    pipe = fake.TextRerankPipeline.instances[-1]
    assert pipe.device == "GPU"
    assert pipe.config.top_n == 2  # = max_batch: skor semua dokumen per batch
    assert pipe.config.max_length == 1024
    assert "CACHE_DIR" in pipe.props
    assert backend.actual_device() == "gpu"


async def test_rerank_scores_all_documents_across_batches_sorted(fake, spec):
    backend = await _loaded(spec())

    result = await backend.rerank({"model": "x", "query": "kucing", "documents": DOCS})

    pipe = fake.TextRerankPipeline.instances[-1]
    assert pipe.calls == [2, 2]  # 4 dokumen, max_batch 2
    indices = [r["index"] for r in result["results"]]
    assert sorted(indices) == [0, 1, 2, 3]  # indeks asli, bukan indeks per batch
    assert set(indices[:2]) == {0, 2}
    scores = [r["relevance_score"] for r in result["results"]]
    assert scores == sorted(scores, reverse=True)
    assert result["usage"]["prompt_tokens"] > 0


async def test_prompt_templates_wrap_query_and_documents(fake, spec):
    # TextRerankPipeline tidak memakai chat_template.jinja: reranker decoder (Qwen3) butuh
    # prompt yes/no yang dirakit backend, dan token prompt ikut dihitung.
    backend = await _loaded(
        spec(query_template="<Q>: {query}\n<D>:", document_template=" {document}<END>")
    )
    plain = await _loaded(spec())

    result = await backend.rerank({"model": "x", "query": "kucing", "documents": DOCS[:2]})
    raw = await plain.rerank({"model": "x", "query": "kucing", "documents": DOCS[:2]})

    query, texts = fake.TextRerankPipeline.instances[0].inputs[0]
    assert query == "<Q>: kucing\n<D>:"
    assert texts == [" kucing tidur di sofa<END>", " harga saham naik<END>"]
    assert fake.TextRerankPipeline.instances[1].inputs[0] == ("kucing", DOCS[:2])
    assert result["usage"]["prompt_tokens"] > raw["usage"]["prompt_tokens"]


async def test_top_n_truncates(fake, spec):
    backend = await _loaded(spec())

    result = await backend.rerank({"model": "x", "query": "kucing", "documents": DOCS, "top_n": 1})

    assert len(result["results"]) == 1


@pytest.mark.parametrize(
    "body",
    [
        {"query": "", "documents": ["a"]},
        {"query": "q", "documents": []},
        {"query": "q", "documents": ["a", 3]},
        {"query": "q", "documents": ["a"], "top_n": 0},
    ],
)
async def test_invalid_input_rejected(fake, spec, body):
    backend = await _loaded(spec())
    with pytest.raises(InvalidRequestError):
        await backend.rerank({"model": "x", **body})


async def test_too_long_document_rejected_unless_truncate(fake, spec):
    backend = await _loaded(spec(max_input_tokens=4))
    long_doc = "kata " * 10

    with pytest.raises(InputTooLong):
        await backend.rerank({"model": "x", "query": "q", "documents": [long_doc]})
    result = await backend.rerank(
        {"model": "x", "query": "q", "documents": [long_doc], "truncate": True}
    )
    assert result["_warnings"] == ["input_truncated:1"]


async def test_other_capabilities_not_supported(fake, spec):
    backend = await _loaded(spec())
    with pytest.raises(CapabilityNotSupported):
        await backend.chat({"messages": []})
