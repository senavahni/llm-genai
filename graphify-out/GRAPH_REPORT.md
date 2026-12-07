# Graph Report - llm-genai  (2026-12-07)

## Corpus Check
- 360 files · ~176,107 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 29 file(s) not represented in the graph (top: .bat 17, (none) 7, .example 1)

## Summary
- 4296 nodes · 13052 edges · 211 communities (167 shown, 44 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1152 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- model_service.py
- Chat/Image Service Context
- Rate Limit & Quota
- Admin Catalog CRUD
- app/core/lifespan.py
- errors.py
- SSE Streaming
- Router Service & Fallback
- OVLLMBackend
- Usage Accounting
- AuthContext
- Device Manager
- manage_models.py
- Runtime App State
- usage_service.py
- fake_genai.py
- BaseProvider
- test_gemini.py
- Traefik Dynamic Config
- ORM Models Base
- Tool Call Parsers
- gemini_map.py
- actor
- utcnow
- ProviderRegistry
- Logger & Redaction
- Model Download & Measure Scripts
- Traefik Static Config
- manage.py CLI
- Metrics & Runtime Health
- OpenAI Provider
- LocalRuntimeProvider
- Console Env Status
- OpenVINO Common Loading
- manage_models.py
- image_controller.py
- Provider Billing
- OpenRouter Free Models
- Hardware E2E Tests
- Admin Console JS
- error_handler.py
- API Key Service
- test_ov_embed.py
- OV LLM Tests
- Device Manager Tests
- OpenVINO Model Conversion
- InvalidRequestError
- test_api_v1.py
- test_llm.py
- model_inspect.py
- Profile: full
- project_service.py
- Seed Models: Models
- Error Handling Tests
- unit/test_provider_discovery.py
- Backend Threading Helpers
- Profile: ram16
- tests/conftest.py
- OV Diffusion Tests
- python_openai_sdk.py
- Profile: remote-only
- UnifiedChunk
- Admin Integration Tests
- Auth Integration Tests
- local_model_service.py
- spike_embed.py
- test_ov_rerank.py
- Seed Models: Local Params
- SessionLocal
- UnifiedChatRequest
- test_anthropic.py
- Model Memory Measurement
- pricing.py
- json_response
- pytest
- Settings
- helper.py
- UnifiedChatRequest
- test_model_inspect.py
- CapabilityNotSupported
- crypto.py
- DeviceMemory
- EventService
- time
- migrations/env.py
- redact_processor
- test_runtime_embed.py
- Admin Usage Verification
- integration/conftest.py
- bench_embed.py
- models
- llm_gateway (OpenAI-compatible LLM gateway)
- NPU & FIM Model Notes
- converters.py
- Local Smoke Script
- test_priority.py
- Seed Models: Providers
- asyncio
- TASK-11 — Runtime Backend OpenVINO GenAI: Qwen Teks, Kode (FIM), Vision
- PRD — LLM Gateway
- migrations/env.py
- observe.py
- tasks/README.md
- Console Route
- test_openai_sdk_http.py
- JS SDK Example
- Langkah
- ModelOptions
- retention
- controllers/admin/local_models.py
- tool_prompt.py
- Seed Models: Routes
- strip_images
- B. Gemini — `gemini_provider.py`, `code="gemini"`
- openai_compat.py
- set_env_value
- Image2ImagePipeline
- convert_openvino.py
- SD1.5 img2img Smoke
- Request
- SD1.5 txt2img Smoke
- Vision Smoke Input
- SD Component Devices
- .generate
- TASKS — LLM Gateway
- Console Kit
- Usage Charts
- Test Layers & Quality Gate
- _BrokenSession
- gguf.py
- Stub: llm_gateway
- Langkah
- Task v1.0.0 — LLM Gateway (Embedding Lokal OpenVINO GPU & Dukungan Market Intelligence)
- TASK-12 — Runtime Backend OpenVINO: Stable Diffusion v1.5 (Text-to-Image & Image-to-Image) di NPU
- Spesifikasi
- test_live_providers.py
- env_status
- models-page.js
- adr/README.md
- .mcp.json
- Script
- seed_copy
- Langkah
- embedding_instructions
- Isi Dokumentasi
- Spesifikasi
- Spesifikasi
- Langkah
- 7. Arsitektur
- InferenceService
- test_swap_n_times_without_oom_within_budget
- parse_request_tags
- 9. Desain Database
- autocomplete
- MIG-01–03 — Gateway mandiri & adapter dinamis
- 10. Spesifikasi API
- ADR-017 — Konfigurasi env dan rahasia
- ADR-018 — Pengujian dan kontrak rilis
- 8. Alur Request
- PRD — LLM Gateway
- ADR-001 — Layering HTTP, service, dan data
- ADR-002 — API OpenAI-compatible
- ADR-003 — Alias, kapabilitas, dan fallback
- ADR-004 — Project, scope, dan key
- ADR-005 — Kontrak dan registry adapter
- ADR-006 — Proses inferensi lokal
- ADR-007 — Budget perangkat dan profil
- ADR-008 — Backend teks, FIM, vision, dan gambar
- ADR-009 — Embedding lokal dan batch
- ADR-010 — PostgreSQL, migrasi, dan katalog
- ADR-011 — Pencatatan request, attempt, dan biaya
- ADR-012 — Rate limit dan kuota project
- ADR-013 — Admin API, konsol, dan audit
- ADR-014 — Status, metrics, dan log
- ADR-015 — Retensi, backup, dan restore
- ADR-016 — Deployment portable dan proxy opsional
- ADR-019 — Kepemilikan dan rilis tiap repo
- ADR-020 — Integrasi agent lokal dan berbasis API
- 15. Deployment
- AGENTS.md

## God Nodes (most connected - your core abstractions)
1. `SessionLocal()` - 164 edges
2. `ModelConfig` - 130 edges
3. `AuthContext` - 129 edges
4. `Request` - 125 edges
5. `get_settings()` - 102 edges
6. `InvalidRequestError` - 94 edges
7. `LocalModelSpec` - 75 edges
8. `RequestCtx` - 60 edges
9. `DeviceManager` - 60 edges
10. `GatewayError` - 58 edges

## Surprising Connections (you probably didn't know these)
- `Tujuan` --references--> `tools()`  [INFERRED]
  docs/migration/MIG_TASKS.md → examples/python_openai_sdk.py
- `Model lokal` --references--> `ArtifactInfo`  [INFERRED]
  docs/migration/MIG_TASKS.md → app/services/model_inspect.py
- ``app/services/usage_service.py`` --references--> `ServiceUnavailable`  [INFERRED]
  docs/archive/prd-v2/tasks/TASK-15-usage-accounting.md → app/utils/errors.py
- ``AuthContext` (dataclass, `app/schemas/common.py`)` --references--> `AuthContext`  [INFERRED]
  docs/archive/prd-v2/tasks/TASK-05-auth-api-key.md → app/schemas/common.py
- `2. Kontrak backend (`runtime/backends/base.py`)` --references--> `LocalModelSpec`  [INFERRED]
  docs/archive/prd-v2/tasks/TASK-10-local-runtime-device-manager.md → runtime/core/catalog.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **NVIDIA Nemotron free model family on OpenRouter** — docs_openrouter_nvidia_free_nemotron_3_ultra_550b_a55b, docs_openrouter_nvidia_free_nemotron_3_5_super_vl, docs_openrouter_nvidia_free_nemotron_3_5_lightning, docs_openrouter_nvidia_free_nemotron_3_nano_omni_30b_a3b_reasoning, docs_openrouter_nvidia_free_nemotron_3_5_content_safety [EXTRACTED 1.00]
- **Free OpenRouter models with no public standard endpoint or listed price** — docs_openrouter_dots_studio_free_dots_3_note_preview, docs_openrouter_north_mini_code_free_north_mini_code, docs_openrouter_nvidia_free_nemotron_3_nano_omni_30b_a3b_reasoning, docs_openrouter_recursive_free_flint_v1_0, docs_openrouter_xingchen_free_xing4_0_29b_a4b [EXTRACTED 1.00]
- **Mode B network exposure security controls** — docs_deployment_mode_b_traefik, docs_deployment_behind_proxy, docs_deployment_tls_self_signed, docs_client_integration_coding_assistants [INFERRED 0.75]
- **Local models constrained by shared UMA GPU/NPU memory** — docs_hardware_uma_memory_budget, docs_model_catalog_qwen2_5_7b, docs_model_catalog_qwen2_5_coder_7b, docs_model_catalog_qwen2_5_coder_1_5b, docs_model_catalog_qwen2_vl_2b, docs_model_catalog_sd_1_5, docs_model_catalog_operational_profiles [INFERRED 0.85]
- **OpenRouter request lifecycle: auth, chat completions, streaming, errors** — openrouter_bearer_api_key_auth, openrouter_chat_completions_api, openrouter_sse_streaming, openrouter_error_codes [INFERRED 0.85]
- **Request recording & usage accounting pipeline** — docs_database_requests, docs_database_request_attempts, docs_database_usage_daily, docs_operations_usage_fallback_replay, docs_operations_orphan_sweeper, docs_database_usage_consistency_check [INFERRED 0.85]

## Communities (211 total, 44 thin omitted)

### Community 0 - "model_service.py"
Cohesion: 0.09
Nodes (45): validate_model_options(), ModelOut, ProviderOut, RouteOut, derive_tasks(), Actor, record(), _scrub() (+37 more)

### Community 1 - "Chat/Image Service Context"
Cohesion: 0.07
Nodes (24): create_chat_completion(), ModelConfig, chat_capabilities(), UnifiedCompletionRequest, absorb_chunk(), ChatService, clamp_max_tokens(), stream_with_fallback() (+16 more)

### Community 2 - "Rate Limit & Quota"
Cohesion: 0.05
Nodes (37): period_start(), QuotaRule, QuotaService, seconds_to_reset(), Totals, _UsageEntry, _Bucket, Decision (+29 more)

### Community 3 - "Admin Catalog CRUD"
Cohesion: 0.07
Nodes (43): create_model(), create_provider(), create_route(), delete_model(), delete_provider(), delete_route(), get_catalog(), list_models() (+35 more)

### Community 4 - "app/core/lifespan.py"
Cohesion: 0.17
Nodes (4): create_app(), _header(), _incoming_request_id(), RequestContextMiddleware

### Community 5 - "errors.py"
Cohesion: 0.11
Nodes (14): _message(), AuthenticationError, DeviceOOM, DeviceUnavailable, GatewayError, ImageNotFound, ProviderUnavailable, UpstreamBadRequest (+6 more)

### Community 6 - "SSE Streaming"
Cohesion: 0.10
Nodes (27): _has_payload(), body(), event(), aiter_sse(), _DisconnectAware, guarded_stream(), parse_sse_lines(), _run_on_finish() (+19 more)

### Community 7 - "Router Service & Fallback"
Cohesion: 0.11
Nodes (39): RouteConfig, RouteTarget, AllCandidatesFailed, Capabilities, CircuitBreaker, Router, ModelNotAllowed, ModelNotFound (+31 more)

### Community 8 - "OVLLMBackend"
Cohesion: 0.08
Nodes (10): OVLLMBackend, chunk(), events_to_chunks(), on_text(), put(), work(), write(), Prepared (+2 more)

### Community 9 - "Usage Accounting"
Cohesion: 0.06
Nodes (34): _clip(), UsageService, _on_finish(), _utc_day(), write_record(), observe_request(), Acceptance Criteria, Akuntabilitas device (model lokal) (+26 more)

### Community 10 - "AuthContext"
Cohesion: 0.08
Nodes (20): audit_logs(), delete_model(), get_catalog(), list_models(), update_model(), delete_provider(), update_provider(), completions() (+12 more)

### Community 11 - "Device Manager"
Cohesion: 0.07
Nodes (8): ModelNotWhitelisted, LocalModelSpec, DeviceManager, DeviceStatus, EventRecorder, LoadedModel, _NullRecorder, _make()

### Community 12 - "manage_models.py"
Cohesion: 0.09
Nodes (29): registry(), discover(), import_models(), presets(), ProviderImport, alias_for(), discover(), _discover() (+21 more)

### Community 13 - "Runtime App State"
Cohesion: 0.07
Nodes (34): get_settings(), clear_ov_cache(), RuntimeCatalog, build_state(), create_runtime_app(), _client(), _Events, _local_provider() (+26 more)

### Community 14 - "usage_service.py"
Cohesion: 0.06
Nodes (27): admit_and_start(), estimate_request_tokens(), finish_error(), get_router(), open_sse(), payload_body(), create_completion(), create_rerank() (+19 more)

### Community 15 - "fake_genai.py"
Cohesion: 0.08
Nodes (11): ChatHistory, CppStdGenerator, _EmbedConfig, FinishReason, module(), _PerfMetrics, _PoolingType, _RerankConfig (+3 more)

### Community 16 - "BaseProvider"
Cohesion: 0.09
Nodes (12): _dotenv(), valid_provider_key_env(), adapter_of(), keyless(), ProviderConfig, ProviderHealth, UnifiedCompletionResponse, UnifiedEmbeddingResponse (+4 more)

### Community 17 - "test_gemini.py"
Cohesion: 0.17
Nodes (15): sse_response(), _provider(), _req(), test_base64_image_inline_data(), test_finish_mapping(), test_json_mode_and_schema(), test_multi_turn_parallel_tools_and_schema_cleaning(), test_parse_response_usage_thoughts() (+7 more)

### Community 18 - "Traefik Dynamic Config"
Cohesion: 0.04
Nodes (46): ipAllowList, buffering, maxRequestBodyBytes, memRequestBodyBytes, Server, entryPoints, rule, service (+38 more)

### Community 19 - "ORM Models Base"
Cohesion: 0.15
Nodes (22): Base, check_in(), CreatedAtMixin, TimestampMixin, uuid_pk(), GeneratedImage, Model, Project (+14 more)

### Community 20 - "Tool Call Parsers"
Cohesion: 0.11
Nodes (24): Deliverables, _could_be_lenient_call(), parse_hermes(), parse_lenient(), parse_tool_output(), ParsedOutput, _partial_suffix(), StreamToolParser (+16 more)

### Community 21 - "gemini_map.py"
Cohesion: 0.08
Nodes (39): FunctionCall, FunctionDef, ImagePart, ImageURL, _Model, RuntimeMeta, TextPart, ToolCall (+31 more)

### Community 22 - "actor"
Cohesion: 0.08
Nodes (35): actor(), archive_project(), create_key(), create_project(), get_project(), list_keys(), list_projects(), list_quotas() (+27 more)

### Community 23 - "utcnow"
Cohesion: 0.11
Nodes (11): get_usage(), MaintenanceService, utcnow(), Retensi (`app/services/maintenance_service.py`), _bulk_requests(), _count(), test_expired_images_file_row_and_url_removed(), test_old_requests_purged_in_batches_while_new_ones_recorded() (+3 more)

### Community 24 - "ProviderRegistry"
Cohesion: 0.06
Nodes (32): load_registry(), ModelCatalog, ProviderRegistry, HealthService, render(), Acceptance Criteria, Deliverables, Parser SSE upstream (+24 more)

### Community 25 - "Logger & Redaction"
Cohesion: 0.09
Nodes (18): _attach(), _console_formatter(), _file_handler(), _InProcessQueueHandler, _is_sensitive_key(), _json_formatter(), redact_value(), setup_logging() (+10 more)

### Community 26 - "Model Download & Measure Scripts"
Cohesion: 0.16
Nodes (15): main(), plan(), main(), round_vram(), validate_budget(), load_seed(), local_models(), patch_model_value() (+7 more)

### Community 27 - "Traefik Static Config"
Cohesion: 0.05
Nodes (36): accessLog, bufferingSize, fields, filePath, format, api, dashboard, address (+28 more)

### Community 28 - "manage.py CLI"
Cohesion: 0.14
Nodes (25): AuditLog, ProjectAllowedModel, _apply_profile(), _audit_change(), build_parser(), cmd_allow_models(), cmd_apply_profile(), cmd_clear_ov_cache() (+17 more)

### Community 29 - "Metrics & Runtime Health"
Cohesion: 0.15
Nodes (6): health_ready(), metrics(), on_event(), refresh(), render(), RuntimeState

### Community 30 - "OpenAI Provider"
Cohesion: 0.10
Nodes (11): drop_none(), _json_body(), OpenAIProvider, parse_usage(), _score(), _upstream_message(), _cfg(), _registry() (+3 more)

### Community 31 - "LocalRuntimeProvider"
Cohesion: 0.14
Nodes (3): _json(), LocalRuntimeProvider, parse_runtime_meta()

### Community 32 - "Console Env Status"
Cohesion: 0.10
Nodes (27): ConfigError, load_settings(), env_vars(), provider_key_states(), _secret(), secret_state(), _var(), test_budgets_and_body_bytes() (+19 more)

### Community 33 - "OpenVINO Common Loading"
Cohesion: 0.10
Nodes (15): ModelLoadFailed, LoadResult, cache_dir(), cache_entries(), cancel_bridge(), device_kind(), genai(), model_path() (+7 more)

### Community 34 - "manage_models.py"
Cohesion: 0.15
Nodes (16): build_model_create(), ArtifactInfo, slug(), Audit (`app/services/audit_service.py`), Endpoint & aturan bisnis, Konvensi respons, Spesifikasi, build_convert_target() (+8 more)

### Community 35 - "image_controller.py"
Cohesion: 0.07
Nodes (21): public_base(), create_image(), edit_image(), get_image_file(), _payload_meta(), _run(), image_file(), images_edits() (+13 more)

### Community 36 - "Provider Billing"
Cohesion: 0.21
Nodes (9): BillingError, _error_message(), _failed(), fetch_anthropic(), fetch_openai(), _get_pages(), provider_billing(), _range() (+1 more)

### Community 37 - "OpenRouter Free Models"
Cohesion: 0.16
Nodes (31): OpenRouter Dots Studio Free Model Guide, Dots Studio: Dots3-Note Preview (free) (dots-studio/dots-3-note-preview), OpenRouter Google Gemma Free Models Guide, Google: Gemma 4 26B A4B (free) (google/gemma-4-26b-a4b-it), Google: Gemma 4 31B (free) (google/gemma-4-31b-it), OpenRouter LiquidAI Free Model Guide, LiquidAI: LFM2.5-2.6B (free) (liquid/lfm-2.5-2.6b), OpenRouter Cohere North Mini Code Free Model Guide (+23 more)

### Community 38 - "Hardware E2E Tests"
Cohesion: 0.13
Nodes (12): active(), call_model(), call_retry_busy(), gw(), png_data_url(), require(), test_gpu_npu_contention(), timed() (+4 more)

### Community 39 - "Admin Console JS"
Cohesion: 0.15
Nodes (29): actualSection(), archiveProject(), boot(), catalogItems(), createKey(), createProject(), editKeyModels(), editModels() (+21 more)

### Community 40 - "error_handler.py"
Cohesion: 0.05
Nodes (32): BodySizeLimitMiddleware, limited_receive(), _drain_receive(), gateway_error_response(), _handle_gateway_error(), _handle_http_exception(), _handle_unexpected(), _handle_validation_error() (+24 more)

### Community 41 - "API Key Service"
Cohesion: 0.15
Nodes (4): ApiKey, _CachedKey, KeyService, ProjectSuspended

### Community 42 - "test_ov_embed.py"
Cohesion: 0.10
Nodes (22): InputTooLong, OVEmbedBackend, embed_spec(), fake(), _loaded(), test_batches_limited_by_padded_tokens_keep_order(), test_cpu_device_rejected_without_fallback(), test_device_manager_pins_embed_model_and_rejects_cpu() (+14 more)

### Community 43 - "OV LLM Tests"
Cohesion: 0.18
Nodes (25): ContextLengthExceeded, UnsupportedParameter, _chat(), _collect(), _data_url(), fake(), _last_call(), make() (+17 more)

### Community 44 - "Device Manager Tests"
Cohesion: 0.14
Nodes (23): ModelBusy, spec(), Clock, Events, _manager(), test_backend_unavailable_records_load_failed(), no_backend(), test_busy_model_not_evicted_waits_then_model_busy() (+15 more)

### Community 45 - "OpenVINO Model Conversion"
Cohesion: 0.19
Nodes (12): download_file(), download_repo(), file_url(), _headers(), no_sleep(), _range_handler(), test_full_download_and_skip_when_complete(), test_resume_from_part_file_with_range() (+4 more)

### Community 46 - "InvalidRequestError"
Cohesion: 0.15
Nodes (15): create_embeddings(), embedding_vector(), apply_instruction(), EmbeddingService, call(), input_type_of(), normalize_input(), options_for() (+7 more)

### Community 47 - "test_api_v1.py"
Cohesion: 0.08
Nodes (28): drain_finishers(), _project_key(), _request_rows(), test_chat_non_stream_shape_headers_and_log(), test_chat_stream_done_and_include_usage(), test_embeddings_base64_decodable_by_sdk(), test_fallback_recorded_and_all_failed_502(), test_fim_completion_autocomplete() (+20 more)

### Community 48 - "test_llm.py"
Cohesion: 0.09
Nodes (20): backend_class(), catalog_spec(), spec_for(), gpu(), _call(), managers(), test_backend_classes_registered(), test_cancel_mid_stream_then_serves_next() (+12 more)

### Community 49 - "model_inspect.py"
Cohesion: 0.15
Nodes (21): _base_fields(), _chat_template(), _format(), _from_repo_id(), _front_matter(), _inside(), _inspect_folder(), _inspect_gguf() (+13 more)

### Community 50 - "Profile: full"
Cohesion: 0.07
Nodes (29): is_enabled, is_pinned, is_enabled, is_pinned, is_enabled, is_pinned, is_enabled, is_pinned (+21 more)

### Community 51 - "project_service.py"
Cohesion: 0.20
Nodes (25): ApiKeyCreatedOut, ApiKeyOut, _Out, Page, ProjectOut, QuotaOut, snapshot(), archive_project() (+17 more)

### Community 52 - "Seed Models: Models"
Cohesion: 0.08
Nodes (26): models, alias, artifact_path, artifact_sha256, context_window, convert, device, embedding_dimensions (+18 more)

### Community 53 - "Error Handling Tests"
Cohesion: 0.15
Nodes (18): _app(), _mnf(), _rl(), _Body, _client(), test_body_over_limit_by_content_length_is_413(), test_body_over_limit_chunked_is_413(), test_body_under_limit_passes() (+10 more)

### Community 54 - "unit/test_provider_discovery.py"
Cohesion: 0.10
Nodes (16): DiscoveredModel, guess_model_type(), parse_openai_model(), _per_mtok(), gemini_discovered(), Provider, _args(), _openai() (+8 more)

### Community 56 - "Profile: ram16"
Cohesion: 0.08
Nodes (23): is_enabled, is_enabled, is_pinned, is_enabled, is_enabled, is_pinned, is_enabled, models (+15 more)

### Community 57 - "tests/conftest.py"
Cohesion: 0.11
Nodes (10): configure_db(), create_engine(), get_engine(), check_db(), db(), _db_reachable(), _dispose_engine(), migrated_db() (+2 more)

### Community 58 - "OV Diffusion Tests"
Cohesion: 0.12
Nodes (21): sha256_artifact(), sha256_file(), _Events, fake(), _loaded(), _png(), sd_spec(), make() (+13 more)

### Community 59 - "python_openai_sdk.py"
Cohesion: 0.22
Nodes (4): images(), json_mode(), stream(), vision()

### Community 60 - "Profile: remote-only"
Cohesion: 0.08
Nodes (23): is_enabled, is_enabled, is_enabled, is_enabled, is_enabled, is_enabled, models, local/qwen2.5-7b (+15 more)

### Community 61 - "UnifiedChunk"
Cohesion: 0.15
Nodes (6): RerankResult, UnifiedChunk, UnifiedImage, Usage, StreamTranslator, FakeProvider

### Community 62 - "Admin Integration Tests"
Cohesion: 0.13
Nodes (11): admin(), _audit_count(), _audits(), _project_id(), test_catalog_pricing_and_provider_auto_route(), test_key_allowed_models_override_project(), test_model_route_changes_apply_without_restart(), test_pin_over_budget_rejected_atomically() (+3 more)

### Community 63 - "Auth Integration Tests"
Cohesion: 0.19
Nodes (20): _app(), _bearer(), _chat(), client(), _key(), _project(), test_admin_routes_require_admin_role(), test_auth_context_carries_allowed_model_patterns() (+12 more)

### Community 64 - "local_model_service.py"
Cohesion: 0.24
Nodes (16): _abs(), allowed_roots(), candidates(), _check_registrable(), display_path(), estimate_vram_mb(), _extra_warnings(), hf_hub_dirs() (+8 more)

### Community 65 - "spike_embed.py"
Cohesion: 0.12
Nodes (19): eval_set(), _long_text(), _long_texts(), query_set(), categories(), _dir_mb(), GenAIEmbedder, l2() (+11 more)

### Community 66 - "test_ov_rerank.py"
Cohesion: 0.15
Nodes (12): OVRerankBackend, fake(), _loaded(), spec(), test_factory_creates_rerank_backend(), test_invalid_input_rejected(), test_load_on_gpu_with_batch_top_n(), test_other_capabilities_not_supported() (+4 more)

### Community 67 - "Seed Models: Local Params"
Cohesion: 0.08
Nodes (26): allowed_sizes, cache_dir, cached_input_cost_per_mtok, default_steps, default_strength, device, drop_params, fim_max_prompt_tokens (+18 more)

### Community 68 - "SessionLocal"
Cohesion: 0.07
Nodes (30): get_session(), SessionLocal(), test_env_status_admin_only_and_redacted(), admin(), test_add_custom_provider_model_route_and_call_it(), test_secret_exfiltration_and_bad_config_rejected(), _count(), _load_manage() (+22 more)

### Community 70 - "test_anthropic.py"
Cohesion: 0.15
Nodes (23): AnthropicPayload, build_payload(), model_cfg(), provider_cfg(), sse_body(), multi_turn_request(), _collect_tool_calls(), _provider() (+15 more)

### Community 71 - "Model Memory Measurement"
Cohesion: 0.20
Nodes (8): put(), worker(), PeakSampler, main(), _png(), run(), generate(), _to_tensor()

### Community 72 - "pricing.py"
Cohesion: 0.16
Nodes (9): model_pricing(), _num(), price_kind(), _Priced, route_pricing(), M, test_model_pricing_only_exposes_numbers_for_paid_models(), test_route_pricing_is_range_over_paid_candidates() (+1 more)

### Community 73 - "json_response"
Cohesion: 0.17
Nodes (12): json_response(), mock_http(), make(), Recorder, settings(), _bucket(), test_anthropic_converts_cents_and_counts_cache_tokens(), handler() (+4 more)

### Community 74 - "pytest"
Cohesion: 0.23
Nodes (17): test_stream_error_event_raises_retryable(), _provider(), _req(), _status(), test_bad_request_forwards_upstream_message(), test_chat_payload_has_no_none_fields_and_maps_response(), test_drop_params_removes_sampling_fields_unsupported_by_model(), test_embeddings() (+9 more)

### Community 75 - "Settings"
Cohesion: 0.12
Nodes (5): Settings, device_budgets(), runtime_bind_host(), main(), serve()

### Community 76 - "helper.py"
Cohesion: 0.14
Nodes (7): live(), metrics(), _privileged(), ready(), live(), metrics(), ready()

### Community 77 - "UnifiedChatRequest"
Cohesion: 0.13
Nodes (7): UnifiedChatRequest, AnthropicProvider, Acceptance Criteria, Deliverables, Spesifikasi, TASK-07 — Provider Adapter: OpenAI, Tujuan

### Community 78 - "test_model_inspect.py"
Cohesion: 0.24
Nodes (18): inspect_artifact(), _gguf(), _ov_llm(), test_coder_model_gets_fim(), test_diffusion_folder(), test_embedding_detected_from_name_and_pooling(), test_folder_with_single_gguf_points_to_file(), test_gguf_file_read_from_header() (+10 more)

### Community 79 - "CapabilityNotSupported"
Cohesion: 0.09
Nodes (5): CapabilityNotSupported, embedding_response(), EmbedPlan, LocalBackend, OVVLMBackend

### Community 80 - "crypto.py"
Cohesion: 0.16
Nodes (11): generate_api_key(), hash_api_key(), parse_key_prefix(), _pepper(), verify(), require_runtime_token(), test_generate_format_and_hash(), test_hash_depends_on_pepper() (+3 more)

### Community 81 - "DeviceMemory"
Cohesion: 0.27
Nodes (5): DeviceMemory, measure_llm(), pipeline_properties(), _prompt_of(), test_npu_pipeline_properties()

### Community 82 - "EventService"
Cohesion: 0.10
Nodes (8): check_devices(), lifespan(), RuntimeStartError, live(), _as_uuid(), EventService, _BrokenSession, test_record_falls_back_to_jsonl_when_db_down()

### Community 83 - "time"
Cohesion: 0.07
Nodes (31): 8.2 Chat completion (stream), 4. ORM (`app/models/`), _conn(), _counts(), main(), _run(), main(), _token_from_env() (+23 more)

### Community 84 - "migrations/env.py"
Cohesion: 0.11
Nodes (14): downgrade(), _in(), upgrade(), downgrade(), _in(), upgrade(), upgrade(), downgrade() (+6 more)

### Community 85 - "redact_processor"
Cohesion: 0.20
Nodes (10): redact_processor(), Acceptance Criteria, `app/middlewares/request_context.py` (pure ASGI middleware, bukan `BaseHTTPMiddleware`, agar streaming tidak terganggu), `app/utils/helper.py`, `app/utils/logger.py`, Deliverables, Redaksi (`redact_processor`), Spesifikasi (+2 more)

### Community 86 - "test_runtime_embed.py"
Cohesion: 0.11
Nodes (24): 1. Kerangka runtime (`runtime/`), detect(), DeviceInfo, DeviceProbe, _probe_openvino(), _probe_system(), main(), recommendations() (+16 more)

### Community 87 - "Admin Usage Verification"
Cohesion: 0.24
Nodes (5): verify_usage(), provider_billing(), usage(), usage_by_tag(), usage_verify()

### Community 88 - "integration/conftest.py"
Cohesion: 0.12
Nodes (15): api(), Api, build_fake_gateway(), factory(), default_project_keys(), _manage(), _profile(), routes_of() (+7 more)

### Community 89 - "bench_embed.py"
Cohesion: 0.14
Nodes (11): catalog_spec(), kb_chunks(), latency(), main(), make_chunks(), PeakMemory, quality(), recall() (+3 more)

### Community 90 - "models"
Cohesion: 0.08
Nodes (25): is_enabled, is_enabled, is_enabled, is_enabled, is_enabled, is_pinned, is_enabled, models (+17 more)

### Community 91 - "llm_gateway (OpenAI-compatible LLM gateway)"
Cohesion: 0.06
Nodes (44): Konsol LLM Gateway page (index.html), Admin Console (/console), GET /admin/env-status, API key lgw_<prefix>_<secret> (HMAC + pepper), Release 0.1.0 (2026-10-28), X-Caller-Task / X-Caller-Agent headers, Error format {error: message,type,code,param} + retry table, X-Gateway-Model / Provider / Device response headers (+36 more)

### Community 92 - "NPU & FIM Model Notes"
Cohesion: 0.13
Nodes (16): Coding assistant integration (Continue, Cline, Aider, Open WebUI, Cursor), Continue Qwen FIM prompt template, --behind-proxy (proxy_headers, TRUST_PROXY), Deployment Mode B (Traefik :8080, admin ipAllowList, rate limit), Optional self-signed TLS (websecure entrypoint), Default virtual routes (fast, smart, local, code, autocomplete, vision, image, embed-default), local/qwen2.5-7b, local/qwen2.5-coder-1.5b (NPU, FIM) (+8 more)

### Community 93 - "converters.py"
Cohesion: 0.12
Nodes (25): _allowed(), get_model(), list_models(), _objects(), _capabilities(), chat_chunk(), chat_response(), chat_to_unified() (+17 more)

### Community 94 - "Local Smoke Script"
Cohesion: 0.45
Nodes (10): _chat_prompt(), code_chat(), _config(), _device(), fim(), _generate(), main(), _pipe() (+2 more)

### Community 95 - "test_priority.py"
Cohesion: 0.16
Nodes (10): RequestCancelled, PrioritySemaphore, _body(), service(), make(), test_bulk_concurrency_limited(), test_cancelled_waiter_does_not_leak_slot(), test_interactive_overtakes_running_bulk() (+2 more)

### Community 96 - "Seed Models: Providers"
Cohesion: 0.17
Nodes (12): adapter, headers, X-Title, providers, api_key_env, base_url, code, config (+4 more)

### Community 97 - "asyncio"
Cohesion: 0.06
Nodes (16): dispose_db(), init_db(), ping_db(), _cleanup_ratelimit_forever(), lifespan(), _sweep_orphans_forever(), retention_forever(), seconds_until_daily_run() (+8 more)

### Community 98 - "TASK-11 — Runtime Backend OpenVINO GenAI: Qwen Teks, Kode (FIM), Vision"
Cohesion: 0.18
Nodes (10): Acceptance Criteria, Catatan implementasi (hasil uji hardware), Chat & streaming, Completion & FIM (`qwen2.5-coder-1.5b`, NPU), Load, Spesifikasi — `runtime/backends/ov_llm_backend.py` (`kind="openvino_llm"`), Spesifikasi — `runtime/backends/ov_vlm_backend.py` (`kind="openvino_vlm"`), TASK-11 — Runtime Backend OpenVINO GenAI: Qwen Teks, Kode (FIM), Vision (+2 more)

### Community 99 - "PRD — LLM Gateway"
Cohesion: 0.10
Nodes (19): 11. Keamanan, 12. Logging & Observability, 13. Kebutuhan Non-Fungsional, 14. Konfigurasi (`.env`), 17. Risiko & Mitigasi, 18. Milestone, 1. Ringkasan, 20. Glosarium (+11 more)

### Community 100 - "migrations/env.py"
Cohesion: 0.36
Nodes (5): _configure(), _database_url(), do_run_migrations(), run_async_migrations(), run_migrations_offline()

### Community 101 - "observe.py"
Cohesion: 0.08
Nodes (34): audit_logs(), cache_reload(), get_request(), list_requests(), provider_billing(), runtime_events(), runtime_load(), runtime_status() (+26 more)

### Community 102 - "tasks/README.md"
Cohesion: 0.11
Nodes (15): Alur dependensi, Daftar Task — LLM Gateway (PRD v2.0), Definition of Done (berlaku untuk setiap task), Perubahan dari versi task sebelumnya, Acceptance Criteria, Deliverables, TASK-17 — Admin API & Audit Log, Tujuan (+7 more)

### Community 103 - "Console Route"
Cohesion: 0.44
Nodes (5): console_asset(), console_page(), _forbidden(), _hostname(), is_local_request()

### Community 104 - "test_openai_sdk_http.py"
Cohesion: 0.47
Nodes (3): _client(), test_chat_stream_completions_models_images(), test_errors_map_to_sdk_exceptions()

### Community 105 - "JS SDK Example"
Cohesion: 0.25
Nodes (7): client, dependencies, openai@^6.0.0, name, private, type, openai

### Community 106 - "Langkah"
Cohesion: 0.12
Nodes (15): 0. Prasyarat Python, 1. Identifikasi hardware — `scripts/probe_devices.py`, 2. Instal stack OpenVINO, 3. Unduh IR siap pakai — `scripts/download_models.py`, 4. Konversi — `scripts/convert_openvino.py` (wrapper `optimum-cli`), 5. Uji SD — `scripts/test_sd.py` (OpenVINO GenAI), 6. Ukur memori & performa LLM — `scripts/measure_models.py`, 7. Smoke test kualitas — `scripts/smoke_local.py` (+7 more)

### Community 109 - "controllers/admin/local_models.py"
Cohesion: 0.21
Nodes (8): inspect(), register(), scan(), inspect_local_model(), register_local_model(), scan_local_models(), LocalModelInspect, LocalModelRegister

### Community 110 - "tool_prompt.py"
Cohesion: 0.48
Nodes (3): _call_block(), render_hermes_messages(), tools_system_block()

### Community 111 - "Seed Models: Routes"
Cohesion: 0.29
Nodes (6): routes, alias, description, targets, model, priority

### Community 112 - "strip_images"
Cohesion: 0.50
Nodes (3): _looks_base64(), strip_images(), test_strip_images_only_large_base64()

### Community 113 - "B. Gemini — `gemini_provider.py`, `code="gemini"`"
Cohesion: 0.13
Nodes (14): A. Anthropic — `anthropic_provider.py`, `code="anthropic"`, Acceptance Criteria, B. Gemini — `gemini_provider.py`, `code="gemini"`, Deliverables, Embeddings, Error mapping, Error mapping, Request mapping (+6 more)

### Community 114 - "openai_compat.py"
Cohesion: 0.12
Nodes (8): chat_completions(), ChatCompletionRequest, CompletionRequest, EmbeddingRequest, OpenAIRequest, RerankDocument, RerankRequest, Schema (`app/schemas/openai_compat.py`)

### Community 116 - "Image2ImagePipeline"
Cohesion: 0.23
Nodes (4): _ImagePipeline, Tensor, Text2ImagePipeline, Tokenizer

### Community 117 - "convert_openvino.py"
Cohesion: 0.46
Nodes (4): fetch_source(), _isolated_deps(), main(), repo_files()

### Community 118 - "SD1.5 img2img Smoke"
Cohesion: 0.50
Nodes (5): SD1.5 Image-to-Image Smoke Test Output, Image-to-Image (img2img) Generation, Image Generation Smoke Test, Stable Diffusion 1.5, Surreal Painted Scene (hooded figure with ornate ring, starry blue landscape, moon)

### Community 119 - "Request"
Cohesion: 0.25
Nodes (13): _body(), chat_completions(), completions(), embeddings(), _generate(), image_edits(), image_generations(), _images() (+5 more)

### Community 120 - "SD1.5 txt2img Smoke"
Cohesion: 0.67
Nodes (4): SD1.5 Text-to-Image Smoke Test Output, Image Generation Smoke Test, Stable Diffusion 1.5, Text-to-Image Generation

### Community 121 - "Vision Smoke Input"
Cohesion: 0.67
Nodes (4): Text 'GATEWAY 42' (OCR target), Vision Smoke Test Input Image, Red Rectangle (color recognition target), Vision Model Smoke Test

### Community 122 - "SD Component Devices"
Cohesion: 0.50
Nodes (4): text_encoder, unet, vae, component_devices

### Community 123 - ".generate"
Cohesion: 0.18
Nodes (5): _encode_ids(), GenerationConfig, LLMPipeline, LLMTokenizer, VLMPipeline

### Community 124 - "TASKS — LLM Gateway"
Cohesion: 0.67
Nodes (3): Rencana migrasi, Status, TASKS — LLM Gateway

### Community 133 - "gguf.py"
Cohesion: 0.33
Nodes (5): GGUFError, _read(), read_metadata(), _skip_array(), _string()

### Community 148 - "Langkah"
Cohesion: 0.15
Nodes (12): 1. Inisialisasi repo (Git portable), 2. Install dependency (Conda Prompt), 3. Buat struktur folder, 4. `scripts/env.bat`, 5. `app/main.py` minimal, 6. `scripts/start-gateway.bat` (versi awal), 7. File pendukung, Acceptance Criteria (+4 more)

### Community 149 - "Task v1.0.0 — LLM Gateway (Embedding Lokal OpenVINO GPU & Dukungan Market Intelligence)"
Cohesion: 0.14
Nodes (11): Daftar Task, LGW-V1-01 — Spike ekspor & kesetaraan, LGW-V1-02 — Backend runtime `openvino_embed`, LGW-V1-04 — Embedding volume besar, LGW-V1-05 — Benchmark di GPU target, LGW-V1-06 — Route `creative`/`extract`, structured output, tag usage, budget, LGW-V1-07 — Testing, dokumentasi, rilis v1.0.0, Ringkasan (+3 more)

### Community 150 - "TASK-12 — Runtime Backend OpenVINO: Stable Diffusion v1.5 (Text-to-Image & Image-to-Image) di NPU"
Cohesion: 0.18
Nodes (10): Acceptance Criteria, Deliverables, Generate (text-to-image, `/v1/images/generations`), Integrasi, Load, `runtime/backends/ov_diffusion_backend.py` (`kind="openvino_diffusion"`), TASK-12 — Runtime Backend OpenVINO: Stable Diffusion v1.5 (Text-to-Image & Image-to-Image) di NPU, Tujuan (+2 more)

### Community 151 - "Spesifikasi"
Cohesion: 0.15
Nodes (12): Acceptance Criteria, Benchmark lokal (NF11), Daftar test wajib, Deliverables, Fixture DB, Kualitas kode, Load test, Spesifikasi (+4 more)

### Community 152 - "test_live_providers.py"
Cohesion: 0.36
Nodes (4): client(), _require(), test_chat_non_stream_and_stream(), test_embeddings()

### Community 153 - "env_status"
Cohesion: 0.08
Nodes (22): env_status(), Request mapping, Acceptance Criteria, `app/services/chat_service.py`, Fallback untuk model lokal, Spesifikasi, TASK-13 — Service: Router, Fallback & Eksekusi Chat, Tujuan (+14 more)

### Community 155 - "adr/README.md"
Cohesion: 0.10
Nodes (10): Architecture Decision Records, Framework integration (LangChain, LlamaIndex, CrewAI, AutoGen), OpenAI-compatible client integration (base URL /v1, lgw_ key, route as model), Database ERD (PostgreSQL llm_gateway), MVC dan batas modul, Titik ekstensi, Backup & restore (backup-db.bat, pg_dump/pg_restore), Dokumentasi LLM Gateway (+2 more)

### Community 156 - ".mcp.json"
Cohesion: 0.40
Nodes (4): D:\Data.Fahrul\Documents\PortableDev\bin\graphify-mcp.exe, npx, chrome-devtools, graphify

### Community 157 - "Script"
Cohesion: 0.15
Nodes (12): Acceptance Criteria, Akses LAN (opsional), Autostart (tanpa admin), Deliverables, Script, `scripts/run_server.py`, `scripts/start-all.bat`, `scripts/start-gateway.bat` (versi produksi) (+4 more)

### Community 159 - "Langkah"
Cohesion: 0.15
Nodes (12): 1. Unduh Traefik, 2. `deploy/traefik/traefik.yml` (static), 3. `deploy/traefik/dynamic.yml` (dynamic), 4. Gateway di belakang proxy, 5. Script, 6. TLS opsional (self-signed, tanpa admin), Acceptance Criteria, Deliverables (+4 more)

### Community 160 - "embedding_instructions"
Cohesion: 0.67
Nodes (3): embedding_instructions, document, query

### Community 161 - "Isi Dokumentasi"
Cohesion: 0.14
Nodes (13): Acceptance Criteria, `CHANGELOG.md`, Deliverables, `docs/admin-api.http`, `docs/client-integration.md`, `docs/database.md`, `docs/hardware.md` & `docs/perf-report.md`, `docs/model-catalog.md` (+5 more)

### Community 162 - "Spesifikasi"
Cohesion: 0.17
Nodes (11): Acceptance Criteria, `app/services/key_service.py`, `app/utils/auth.py` (FastAPI dependencies), `app/utils/crypto.py`, `AuthContext` (dataclass, `app/schemas/common.py`), CLI bootstrap (`scripts/manage.py`), Deliverables, Format key (+3 more)

### Community 163 - "Spesifikasi"
Cohesion: 0.18
Nodes (10): Acceptance Criteria, `app/core/config.py`, `app/core/lifespan.py`, `app/main.py`, `app/middlewares/error_handler.py`, `app/utils/errors.py`, Deliverables, Spesifikasi (+2 more)

### Community 164 - "Langkah"
Cohesion: 0.18
Nodes (10): 1. Siapkan database (sekali), 2. `scripts/start-postgres.bat` (wrapper), 3. `app/core/database.py`, 5. Alembic, 6. Seed (`scripts/manage.py seed`), Acceptance Criteria, Deliverables, Langkah (+2 more)

### Community 166 - "7. Arsitektur"
Cohesion: 0.20
Nodes (10): 7.1 Diagram Komponen, 7.2 Pola MVC (Layering), 7.3 Struktur Folder, 7.4 Katalog Model Lokal, 7.5 Alokasi Perangkat & Device Manager, 7. Arsitektur, A. Model wajib, B. Model tambahan llama.cpp (GGUF, GPU) (+2 more)

### Community 167 - "InferenceService"
Cohesion: 0.13
Nodes (15): 2. Kontrak backend (`runtime/backends/base.py`), 4. Eksekusi non-blocking, 5. Endpoint runtime, 6. Adapter gateway (`app/services/providers/local_runtime_provider.py`), 7. Supervisor sederhana, Acceptance Criteria, Deliverables, Spesifikasi (+7 more)

### Community 169 - "test_swap_n_times_without_oom_within_budget"
Cohesion: 0.43
Nodes (6): metric_sum(), metrics(), test_no_local_request_on_cpu(), test_swap_n_times_without_oom_within_budget(), sample_memory(), worker()

### Community 172 - "parse_request_tags"
Cohesion: 0.33
Nodes (5): parse_request_tags(), test_empty_header(), test_invalid_pair_ignored_with_warning(), test_more_than_five_pairs_truncated(), test_valid_tags_parsed()

### Community 178 - "9. Desain Database"
Cohesion: 0.40
Nodes (5): 9.1 ERD (ringkas), 9.2 DDL, 9.3 Aturan data, 9.4 Isi `models.config` untuk model lokal, 9. Desain Database

### Community 179 - "autocomplete"
Cohesion: 0.15
Nodes (13): 16. Integrasi Klien, 19. Acceptance Criteria Rilis v1, 3. Tujuan, 4. Pengguna & Use Case, 9.5 Seed awal, Non-goal (v1), Acceptance Criteria, Deliverables (+5 more)

### Community 180 - "MIG-01–03 — Gateway mandiri & adapter dinamis"
Cohesion: 0.15
Nodes (10): Kapabilitas, Keputusan (7 Des 2026), MIG-01–03 — Gateway mandiri & adapter dinamis, Model lokal, Opsi adapter, Rancangan MIG-02, Tindak lanjut, Tujuan (+2 more)

### Community 182 - "10. Spesifikasi API"
Cohesion: 0.33
Nodes (6): 10.1 Konvensi, 10.2 Endpoint publik (client key), 10.3 Endpoint admin (admin key, prefix `/admin`), 10.4 Ops, 10.5 API internal Local Runtime (127.0.0.1:8100, header `X-Runtime-Token`), 10. Spesifikasi API

### Community 184 - "ADR-017 — Konfigurasi env dan rahasia"
Cohesion: 0.40
Nodes (4): ADR-017 — Konfigurasi env dan rahasia, Keputusan, Konsekuensi, Konteks

### Community 185 - "ADR-018 — Pengujian dan kontrak rilis"
Cohesion: 0.40
Nodes (4): ADR-018 — Pengujian dan kontrak rilis, Keputusan, Konsekuensi, Konteks

### Community 186 - "8. Alur Request"
Cohesion: 0.40
Nodes (5): 8.1 Chat completion (non-stream), 8.3 Completion FIM (autocomplete), 8.4 Image generation, 8.5 Pemetaan format per provider, 8. Alur Request

### Community 187 - "PRD — LLM Gateway"
Cohesion: 0.40
Nodes (5): Batas produk, Kriteria keberhasilan, Pengguna dan kebutuhan, PRD — LLM Gateway, Tujuan

### Community 188 - "ADR-001 — Layering HTTP, service, dan data"
Cohesion: 0.50
Nodes (4): ADR-001 — Layering HTTP, service, dan data, Keputusan, Konsekuensi, Konteks

### Community 189 - "ADR-002 — API OpenAI-compatible"
Cohesion: 0.50
Nodes (4): ADR-002 — API OpenAI-compatible, Keputusan, Konsekuensi, Konteks

### Community 190 - "ADR-003 — Alias, kapabilitas, dan fallback"
Cohesion: 0.50
Nodes (4): ADR-003 — Alias, kapabilitas, dan fallback, Keputusan, Konsekuensi, Konteks

### Community 191 - "ADR-004 — Project, scope, dan key"
Cohesion: 0.50
Nodes (4): ADR-004 — Project, scope, dan key, Keputusan, Konsekuensi, Konteks

### Community 192 - "ADR-005 — Kontrak dan registry adapter"
Cohesion: 0.50
Nodes (4): ADR-005 — Kontrak dan registry adapter, Keputusan, Konsekuensi, Konteks

### Community 193 - "ADR-006 — Proses inferensi lokal"
Cohesion: 0.50
Nodes (4): ADR-006 — Proses inferensi lokal, Keputusan, Konsekuensi, Konteks

### Community 194 - "ADR-007 — Budget perangkat dan profil"
Cohesion: 0.50
Nodes (4): ADR-007 — Budget perangkat dan profil, Keputusan, Konsekuensi, Konteks

### Community 195 - "ADR-008 — Backend teks, FIM, vision, dan gambar"
Cohesion: 0.50
Nodes (4): ADR-008 — Backend teks, FIM, vision, dan gambar, Keputusan, Konsekuensi, Konteks

### Community 196 - "ADR-009 — Embedding lokal dan batch"
Cohesion: 0.50
Nodes (4): ADR-009 — Embedding lokal dan batch, Keputusan, Konsekuensi, Konteks

### Community 197 - "ADR-010 — PostgreSQL, migrasi, dan katalog"
Cohesion: 0.50
Nodes (4): ADR-010 — PostgreSQL, migrasi, dan katalog, Keputusan, Konsekuensi, Konteks

### Community 198 - "ADR-011 — Pencatatan request, attempt, dan biaya"
Cohesion: 0.50
Nodes (4): ADR-011 — Pencatatan request, attempt, dan biaya, Keputusan, Konsekuensi, Konteks

### Community 199 - "ADR-012 — Rate limit dan kuota project"
Cohesion: 0.50
Nodes (4): ADR-012 — Rate limit dan kuota project, Keputusan, Konsekuensi, Konteks

### Community 200 - "ADR-013 — Admin API, konsol, dan audit"
Cohesion: 0.50
Nodes (4): ADR-013 — Admin API, konsol, dan audit, Keputusan, Konsekuensi, Konteks

### Community 201 - "ADR-014 — Status, metrics, dan log"
Cohesion: 0.50
Nodes (4): ADR-014 — Status, metrics, dan log, Keputusan, Konsekuensi, Konteks

### Community 202 - "ADR-015 — Retensi, backup, dan restore"
Cohesion: 0.50
Nodes (4): ADR-015 — Retensi, backup, dan restore, Keputusan, Konsekuensi, Konteks

### Community 203 - "ADR-016 — Deployment portable dan proxy opsional"
Cohesion: 0.50
Nodes (4): ADR-016 — Deployment portable dan proxy opsional, Keputusan, Konsekuensi, Konteks

### Community 204 - "ADR-019 — Kepemilikan dan rilis tiap repo"
Cohesion: 0.50
Nodes (4): ADR-019 — Kepemilikan dan rilis tiap repo, Keputusan, Konsekuensi, Konteks

### Community 205 - "ADR-020 — Integrasi agent lokal dan berbasis API"
Cohesion: 0.50
Nodes (4): ADR-020 — Integrasi agent lokal dan berbasis API, Keputusan, Konsekuensi, Konteks

### Community 206 - "15. Deployment"
Cohesion: 0.50
Nodes (4): 15.1 Mode A — Tanpa Traefik, 15.2 Mode B — Dengan Traefik (portable `traefik.exe`), 15.3 Autostart (opsional, tanpa admin), 15. Deployment

## Knowledge Gaps
- **31 isolated node(s):** `llm_gateway`, `D:\Data.Fahrul\Documents\PortableDev\bin\graphify-mcp.exe`, `npx`, `Image Generation Smoke Test`, `Surreal Painted Scene (hooded figure with ornate ring, starry blue landscape, moon)` (+26 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1302 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SessionLocal()` connect `SessionLocal` to `Rate Limit & Quota`, `Admin Catalog CRUD`, `errors.py`, `Usage Accounting`, `manage_models.py`, `usage_service.py`, `ORM Models Base`, `actor`, `utcnow`, `ProviderRegistry`, `manage.py CLI`, `image_controller.py`, `API Key Service`, `test_api_v1.py`, `tests/conftest.py`, `Admin Integration Tests`, `Auth Integration Tests`, `integration/conftest.py`, `asyncio`, `observe.py`, `controllers/admin/local_models.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `ModelConfig` (e.g. with `ModelCatalog` and `ProviderRegistry`) actually correct?**
  _`ModelConfig` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `llm_gateway`, `D:\Data.Fahrul\Documents\PortableDev\bin\graphify-mcp.exe`, `npx` to the rest of the system?**
  _31 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `model_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09420289855072464 - nodes in this community are weakly interconnected._
- **Why does `AuthContext` connect `AuthContext` to `model_service.py`, `Chat/Image Service Context`, `Rate Limit & Quota`, `Admin Catalog CRUD`, `Router Service & Fallback`, `Usage Accounting`, `manage_models.py`, `usage_service.py`, `ORM Models Base`, `actor`, `utcnow`, `Spesifikasi`, `image_controller.py`, `API Key Service`, `InvalidRequestError`, `Auth Integration Tests`, `converters.py`, `observe.py`, `retention`, `controllers/admin/local_models.py`, `openai_compat.py`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 71 inferred relationships involving `AuthContext` (e.g. with `create_model()` and `create_provider()`) actually correct?**
  _`AuthContext` has 71 INFERRED edges - model-reasoned connections that need verification._
- **Should `Chat/Image Service Context` be split into smaller, more focused modules?**
  _Cohesion score 0.07484909456740442 - nodes in this community are weakly interconnected._