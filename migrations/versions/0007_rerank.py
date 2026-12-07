"""rerank: model_type `rerank`, backend runtime `openvino_rerank`, endpoint `rerank` (MIG-02)

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-07 09:00:00

"""

from collections.abc import Sequence

from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

OLD_TYPES = ("chat", "completion", "embedding", "image")
NEW_TYPES = (*OLD_TYPES, "rerank")
OLD_BACKENDS = ("openvino_llm", "openvino_vlm", "openvino_diffusion", "openvino_embed", "retired")
NEW_BACKENDS = (*OLD_BACKENDS, "openvino_rerank")
OLD_ENDPOINTS = (
    "chat.completions",
    "completions",
    "embeddings",
    "images.generations",
    "images.edits",
)
NEW_ENDPOINTS = (*OLD_ENDPOINTS, "rerank")


def _in(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN (" + ", ".join(f"'{v}'" for v in values) + ")"


def _replace(table: str, name: str, column: str, values: tuple[str, ...]) -> None:
    op.drop_constraint(op.f(name), table, type_="check")
    op.create_check_constraint(op.f(name), table, _in(column, values))


def upgrade() -> None:
    _replace("models", "ck_models_model_type", "model_type", NEW_TYPES)
    _replace("models", "ck_models_runtime_backend", "runtime_backend", NEW_BACKENDS)
    _replace("requests", "ck_requests_endpoint", "endpoint", NEW_ENDPOINTS)


def downgrade() -> None:
    # riwayat (biaya/usage) dipertahankan: request rerank dicatat sebagai embeddings
    op.execute("UPDATE requests SET endpoint = 'embeddings' WHERE endpoint = 'rerank'")
    op.execute(
        "UPDATE models SET runtime_backend = 'retired', is_enabled = false, model_type = 'chat' "
        "WHERE runtime_backend = 'openvino_rerank' OR model_type = 'rerank'"
    )
    _replace("requests", "ck_requests_endpoint", "endpoint", OLD_ENDPOINTS)
    _replace("models", "ck_models_runtime_backend", "runtime_backend", OLD_BACKENDS)
    _replace("models", "ck_models_model_type", "model_type", OLD_TYPES)
