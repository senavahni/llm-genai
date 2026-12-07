# Graph Report - llm-genai  (2026-12-07)

## Corpus Check
- 354 files · ~172,216 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 29 file(s) not represented in the graph (top: .bat 17, (none) 7, .example 1)

## Summary
- 4249 nodes · 12971 edges · 215 communities (180 shown, 35 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1191 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Model & Project Services
- Chat/Image Service Context
- Rate Limit & Quota
- Admin Catalog CRUD
- app/core/lifespan.py
- errors.py
- SSE Streaming
- Router Service & Fallback
- OVLLMBackend
- Usage Accounting
- Public API Controllers
- Device Manager
- keys.py
- Runtime App State
- controllers/common.py
- fake_genai.py
- unified.py
- test_gemini.py
- Traefik Dynamic Config
- ORM Models Base
- Tool Call Parsers
- gemini_map.py
- actor
- utcnow
- registry.py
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
- Image Input Handling
- API Key Service
- test_ov_embed.py
- OV LLM Tests
- Device Manager Tests
- OpenVINO Model Conversion
- embedding_controller.py
- SessionLocal
- sys
- model_inspect.py
- Profile: full
- quota_service.py
- Seed Models: Models
- Error Handling Tests
- unit/test_provider_discovery.py
- Backend Threading Helpers
- Profile: ram16
- config.py
- OV Diffusion Tests
- OpenAI SDK Examples
- Profile: remote-only
- Load Tests & Port Wait
- Admin Integration Tests
- Auth Integration Tests
- local_model_service.py
- spike_embed.py
- test_ov_rerank.py
- Seed Models: Local Params
- DB Model Tests
- UnifiedChatRequest
- test_anthropic.py
- Model Memory Measurement
- pricing.py
- pytest
- Admin Query Pagination
- Settings
- helper.py
- model_controller.py
- test_model_inspect.py
- manager.py
- runtime_controller.py
- Client Integration Docs
- EventService
- Local Benchmarks
- migrations/env.py
- Error Handler Middleware
- test_runtime_embed.py
- Admin Usage Verification
- Profile Integration Tests
- time
- models
- llm_gateway (OpenAI-compatible LLM gateway)
- NPU & FIM Model Notes
- converters.py
- Local Smoke Script
- test_priority.py
- Seed Models: Providers
- health_service.py
- OV VLM Backend
- PRD — LLM Gateway
- Secret Scan Script
- observe.py
- tasks/README.md
- Console Route
- load_settings
- JS SDK Example
- Langkah
- Usage Endpoint
- test_health_ready.py
- controllers/admin/local_models.py
- Hermes Tool Prompt
- Seed Models: Routes
- get_settings
- B. Gemini — `gemini_provider.py`, `code="gemini"`
- openai_compat.py
- .cfg
- Image2ImagePipeline
- convert_openvino.py
- SD1.5 img2img Smoke
- Request
- SD1.5 txt2img Smoke
- Vision Smoke Input
- SD Component Devices
- .generate
- test_runtime_rerank.py
- Console Kit
- Usage Charts
- Test Layers & Quality Gate
- BodySizeLimitMiddleware
- gguf.py
- Stub: llm_gateway
- Langkah
- Task v1.0.0 — LLM Gateway (Embedding Lokal OpenVINO GPU & Dukungan Market Intelligence)
- TASK-12 — Runtime Backend OpenVINO: Stable Diffusion v1.5 (Text-to-Image & Image-to-Image) di NPU
- Spesifikasi
- test_live_providers.py
- Attempt
- TextEmbeddingPipeline
- adr/README.md
- .mcp.json
- Script
- _PerfMetrics
- Langkah
- embedding_instructions
- Isi Dokumentasi
- Spesifikasi
- Spesifikasi
- Langkah
- Spesifikasi
- 7. Arsitektur
- Spesifikasi
- DeviceProbe
- call_model
- create_model
- derive_tasks
- parse_request_tags
- Endpoint & aturan bisnis
- TASK-18 — Health Check & Metrics
- test_local_models.py
- integration/test_provider_discovery.py
- 5. Batasan Lingkungan (Constraints)
- 9. Desain Database
- Spesifikasi
- MIG-01–03 — Gateway mandiri & adapter dinamis
- 0003_route_config_image_edits.py
- 10. Spesifikasi API
- _local_provider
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
1. `SessionLocal()` - 162 edges
2. `ModelConfig` - 129 edges
3. `AuthContext` - 129 edges
4. `Request` - 125 edges
5. `get_settings()` - 102 edges
6. `InvalidRequestError` - 94 edges
7. `LocalModelSpec` - 75 edges
8. `RequestCtx` - 60 edges
9. `OpenAIProvider` - 60 edges
10. `DeviceManager` - 60 edges

## Surprising Connections (you probably didn't know these)
- `Model lokal` --references--> `ArtifactInfo`  [INFERRED]
  docs/migration/MIG_TASKS.md → app/services/model_inspect.py
- `Tujuan` --references--> `LocalRuntimeProvider`  [INFERRED]
  docs/archive/prd-v2/tasks/TASK-07-provider-openai.md → app/services/providers/local_runtime_provider.py
- `5. Endpoint runtime` --references--> `x_runtime()`  [INFERRED]
  docs/archive/prd-v2/tasks/TASK-10-local-runtime-device-manager.md → runtime/services/inference_service.py
- `Daftar test wajib` --references--> `x_runtime()`  [INFERRED]
  docs/archive/prd-v2/tasks/TASK-20-testing-qa.md → runtime/services/inference_service.py
- `6. Ukur memori & performa LLM — `scripts/measure_models.py`` --references--> `LLMPipeline`  [INFERRED]
  docs/archive/prd-v2/tasks/TASK-09-hardware-model-acquisition.md → tests/fakes/fake_genai.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **NVIDIA Nemotron free model family on OpenRouter** — docs_openrouter_nvidia_free_nemotron_3_ultra_550b_a55b, docs_openrouter_nvidia_free_nemotron_3_5_super_vl, docs_openrouter_nvidia_free_nemotron_3_5_lightning, docs_openrouter_nvidia_free_nemotron_3_nano_omni_30b_a3b_reasoning, docs_openrouter_nvidia_free_nemotron_3_5_content_safety [EXTRACTED 1.00]
- **Free OpenRouter models with no public standard endpoint or listed price** — docs_openrouter_dots_studio_free_dots_3_note_preview, docs_openrouter_north_mini_code_free_north_mini_code, docs_openrouter_nvidia_free_nemotron_3_nano_omni_30b_a3b_reasoning, docs_openrouter_recursive_free_flint_v1_0, docs_openrouter_xingchen_free_xing4_0_29b_a4b [EXTRACTED 1.00]
- **Mode B network exposure security controls** — docs_deployment_mode_b_traefik, docs_deployment_behind_proxy, docs_deployment_tls_self_signed, docs_client_integration_coding_assistants [INFERRED 0.75]
- **Local models constrained by shared UMA GPU/NPU memory** — docs_hardware_uma_memory_budget, docs_model_catalog_qwen2_5_7b, docs_model_catalog_qwen2_5_coder_7b, docs_model_catalog_qwen2_5_coder_1_5b, docs_model_catalog_qwen2_vl_2b, docs_model_catalog_sd_1_5, docs_model_catalog_operational_profiles [INFERRED 0.85]
- **OpenRouter request lifecycle: auth, chat completions, streaming, errors** — openrouter_bearer_api_key_auth, openrouter_chat_completions_api, openrouter_sse_streaming, openrouter_error_codes [INFERRED 0.85]
- **Request recording & usage accounting pipeline** — docs_database_requests, docs_database_request_attempts, docs_database_usage_daily, docs_operations_usage_fallback_replay, docs_operations_orphan_sweeper, docs_database_usage_consistency_check [INFERRED 0.85]

## Communities (215 total, 35 thin omitted)

### Community 0 - "Model & Project Services"
Cohesion: 0.07
Nodes (77): ModelRoute, ApiKeyCreatedOut, ApiKeyOut, ModelOut, _Out, Page, ProjectOut, ProviderOut (+69 more)

### Community 1 - "Chat/Image Service Context"
Cohesion: 0.06
Nodes (26): ModelConfig, absorb_chunk(), stream_with_fallback(), _clamp(), CompletionService, RequestCtx, apply_instruction(), EmbeddingService (+18 more)

### Community 2 - "Rate Limit & Quota"
Cohesion: 0.06
Nodes (25): period_start(), seconds_to_reset(), _Bucket, Decision, InMemoryRateLimiter, _KeyState, RateLimiterBackend, RateLimitService (+17 more)

### Community 3 - "Admin Catalog CRUD"
Cohesion: 0.08
Nodes (41): create_model(), create_provider(), create_route(), delete_model(), delete_provider(), delete_route(), get_catalog(), list_models() (+33 more)

### Community 4 - "app/core/lifespan.py"
Cohesion: 0.11
Nodes (8): _cleanup_ratelimit_forever(), lifespan(), _sweep_orphans_forever(), create_app(), _header(), _incoming_request_id(), RequestContextMiddleware, retention_forever()

### Community 5 - "errors.py"
Cohesion: 0.09
Nodes (17): AnthropicProvider, _message(), AuthenticationError, DeviceOOM, DeviceUnavailable, GatewayError, ImageNotFound, ProviderUnavailable (+9 more)

### Community 6 - "SSE Streaming"
Cohesion: 0.08
Nodes (32): aiter_sse(), _DisconnectAware, drain_finishers(), guarded_stream(), parse_sse_lines(), _run_on_finish(), sse_event(), SSEEvent (+24 more)

### Community 7 - "Router Service & Fallback"
Cohesion: 0.13
Nodes (34): RouteConfig, RouteTarget, CircuitBreaker, Router, ModelNotAllowed, _all_providers(), _auth(), AuthContextNoPatterns() (+26 more)

### Community 8 - "OVLLMBackend"
Cohesion: 0.13
Nodes (9): OVLLMBackend, chunk(), events_to_chunks(), on_text(), put(), work(), write(), Prepared (+1 more)

### Community 9 - "Usage Accounting"
Cohesion: 0.08
Nodes (29): Outcome, _clip(), cost_usd(), _looks_base64(), strip_images(), _upsert_daily(), UsageService, _on_finish() (+21 more)

### Community 10 - "Public API Controllers"
Cohesion: 0.11
Nodes (12): create_route(), delete_route(), list_routes(), update_route(), completions(), embeddings(), image_file(), images_edits() (+4 more)

### Community 11 - "Device Manager"
Cohesion: 0.10
Nodes (7): ModelBusy, LocalModelSpec, DeviceManager, LoadedModel, sd(), test_manager_records_compile_event_with_cache_hit(), test_device_manager_pins_embed_model_and_rejects_cpu()

### Community 12 - "keys.py"
Cohesion: 0.19
Nodes (8): create_key(), list_keys(), revoke_key(), rotate_key(), set_key_allowed_models(), clean_patterns(), KeyCreate, KeyRevoke

### Community 13 - "Runtime App State"
Cohesion: 0.12
Nodes (21): 1. Kerangka runtime (`runtime/`), RuntimeCatalog, build_state(), DeviceInfo, create_runtime_app(), _client(), _Events, _probe() (+13 more)

### Community 14 - "controllers/common.py"
Cohesion: 0.12
Nodes (13): estimate_request_tokens(), finish_error(), _has_payload(), open_sse(), body(), event(), create_completion(), completion_capabilities() (+5 more)

### Community 15 - "fake_genai.py"
Cohesion: 0.10
Nodes (10): ChatHistory, CppStdGenerator, _EmbedConfig, FinishReason, module(), _PoolingType, _RerankConfig, StreamerBase (+2 more)

### Community 16 - "unified.py"
Cohesion: 0.09
Nodes (20): DiscoveredModel, FunctionDef, _Model, ProviderHealth, RerankResult, RuntimeMeta, UnifiedChatResponse, UnifiedChunk (+12 more)

### Community 17 - "test_gemini.py"
Cohesion: 0.16
Nodes (17): build_request(), multi_turn_request(), _provider(), _req(), test_base64_image_inline_data(), test_finish_mapping(), test_json_mode_and_schema(), test_multi_turn_parallel_tools_and_schema_cleaning() (+9 more)

### Community 18 - "Traefik Dynamic Config"
Cohesion: 0.04
Nodes (46): ipAllowList, buffering, maxRequestBodyBytes, memRequestBodyBytes, Server, entryPoints, rule, service (+38 more)

### Community 19 - "ORM Models Base"
Cohesion: 0.14
Nodes (20): ApiKey, AuditLog, Base, check_in(), CreatedAtMixin, TimestampMixin, uuid_pk(), GeneratedImage (+12 more)

### Community 20 - "Tool Call Parsers"
Cohesion: 0.08
Nodes (33): Acceptance Criteria, Catatan implementasi (hasil uji hardware), Completion & FIM (`qwen2.5-coder-1.5b`, NPU), Deliverables, Load, Spesifikasi — `runtime/backends/ov_llm_backend.py` (`kind="openvino_llm"`), Spesifikasi — `runtime/backends/ov_vlm_backend.py` (`kind="openvino_vlm"`), TASK-11 — Runtime Backend OpenVINO GenAI: Qwen Teks, Kode (FIM), Vision (+25 more)

### Community 21 - "gemini_map.py"
Cohesion: 0.09
Nodes (34): FunctionCall, ImagePart, ImageURL, TextPart, ToolCall, ToolCallDelta, UnifiedMessage, build_messages() (+26 more)

### Community 22 - "actor"
Cohesion: 0.12
Nodes (26): actor(), archive_project(), create_key(), create_project(), get_project(), list_keys(), list_projects(), list_quotas() (+18 more)

### Community 23 - "utcnow"
Cohesion: 0.08
Nodes (17): verify_usage(), MaintenanceService, _allowed(), calc_cost(), _dec(), glob_match(), new_request_id(), utcnow() (+9 more)

### Community 24 - "registry.py"
Cohesion: 0.08
Nodes (24): valid_provider_key_env(), adapter_of(), keyless(), load_registry(), ModelCatalog, ProviderRegistry, ProviderConfig, ModelNotFound (+16 more)

### Community 25 - "Logger & Redaction"
Cohesion: 0.08
Nodes (26): _attach(), _console_formatter(), _file_handler(), get_logger(), _InProcessQueueHandler, _is_sensitive_key(), _json_formatter(), _LoggingState (+18 more)

### Community 26 - "Model Download & Measure Scripts"
Cohesion: 0.10
Nodes (19): set_env_value(), main(), pipeline_properties(), _prompt_of(), round_vram(), validate_budget(), local_models(), patch_model_value() (+11 more)

### Community 27 - "Traefik Static Config"
Cohesion: 0.05
Nodes (36): accessLog, bufferingSize, fields, filePath, format, api, dashboard, address (+28 more)

### Community 28 - "manage.py CLI"
Cohesion: 0.13
Nodes (25): ProjectAllowedModel, clear_ov_cache(), _apply_profile(), _audit_change(), build_parser(), cmd_allow_models(), cmd_apply_profile(), cmd_clear_ov_cache() (+17 more)

### Community 29 - "Metrics & Runtime Health"
Cohesion: 0.18
Nodes (5): health_ready(), on_event(), refresh(), render(), RuntimeState

### Community 30 - "OpenAI Provider"
Cohesion: 0.12
Nodes (6): drop_none(), _json_body(), OpenAIProvider, parse_usage(), _score(), _upstream_message()

### Community 31 - "LocalRuntimeProvider"
Cohesion: 0.13
Nodes (3): _json(), LocalRuntimeProvider, parse_runtime_meta()

### Community 32 - "Console Env Status"
Cohesion: 0.13
Nodes (15): env_status(), env_vars(), provider_key_states(), _secret(), secret_state(), _var(), _client(), test_console_accepts_local_host_names() (+7 more)

### Community 33 - "OpenVINO Common Loading"
Cohesion: 0.14
Nodes (10): ModelLoadFailed, cache_dir(), cache_entries(), cancel_bridge(), device_kind(), genai(), model_path(), resolve_path() (+2 more)

### Community 34 - "manage_models.py"
Cohesion: 0.15
Nodes (21): ArtifactInfo, slug(), build_convert_target(), cmd_add_local(), cmd_add_provider(), cmd_discover_models(), cmd_import_models(), cmd_scan_local() (+13 more)

### Community 35 - "image_controller.py"
Cohesion: 0.12
Nodes (12): public_base(), create_image(), edit_image(), get_image_file(), _payload_meta(), _run(), images_generations(), image_to_unified() (+4 more)

### Community 36 - "Provider Billing"
Cohesion: 0.21
Nodes (9): BillingError, _error_message(), _failed(), fetch_anthropic(), fetch_openai(), _get_pages(), provider_billing(), _range() (+1 more)

### Community 37 - "OpenRouter Free Models"
Cohesion: 0.16
Nodes (31): OpenRouter Dots Studio Free Model Guide, Dots Studio: Dots3-Note Preview (free) (dots-studio/dots-3-note-preview), OpenRouter Google Gemma Free Models Guide, Google: Gemma 4 26B A4B (free) (google/gemma-4-26b-a4b-it), Google: Gemma 4 31B (free) (google/gemma-4-31b-it), OpenRouter LiquidAI Free Model Guide, LiquidAI: LFM2.5-2.6B (free) (liquid/lfm-2.5-2.6b), OpenRouter Cohere North Mini Code Free Model Guide (+23 more)

### Community 38 - "Hardware E2E Tests"
Cohesion: 0.16
Nodes (12): active(), gw(), metric_sum(), metrics(), require(), test_no_local_request_on_cpu(), test_smoke_each_local_model(), test_swap_n_times_without_oom_within_budget() (+4 more)

### Community 39 - "Admin Console JS"
Cohesion: 0.15
Nodes (29): actualSection(), archiveProject(), boot(), catalogItems(), createKey(), createProject(), editKeyModels(), editModels() (+21 more)

### Community 40 - "Image Input Handling"
Cohesion: 0.09
Nodes (24): validate_image_params(), InvalidRequestError, PayloadTooLarge, RequestCancelled, UnsupportedSize, ImageResult, LoadResult, _check_host() (+16 more)

### Community 41 - "API Key Service"
Cohesion: 0.09
Nodes (13): _CachedKey, KeyService, generate_api_key(), hash_api_key(), parse_key_prefix(), _pepper(), verify(), ProjectSuspended (+5 more)

### Community 42 - "test_ov_embed.py"
Cohesion: 0.08
Nodes (22): InputTooLong, EmbedPlan, OVEmbedBackend, embed_spec(), fake(), _loaded(), test_batches_limited_by_padded_tokens_keep_order(), test_cpu_device_rejected_without_fallback() (+14 more)

### Community 43 - "OV LLM Tests"
Cohesion: 0.17
Nodes (25): UnsupportedParameter, _chat(), _collect(), _data_url(), fake(), _last_call(), make(), _make() (+17 more)

### Community 44 - "Device Manager Tests"
Cohesion: 0.12
Nodes (23): iterate_in_thread(), put(), worker(), spec(), Clock, Events, _manager(), test_backend_unavailable_records_load_failed() (+15 more)

### Community 45 - "OpenVINO Model Conversion"
Cohesion: 0.14
Nodes (15): main(), plan(), download_file(), download_repo(), file_url(), _headers(), repo_files(), no_sleep() (+7 more)

### Community 46 - "embedding_controller.py"
Cohesion: 0.11
Nodes (13): admit_and_start(), get_router(), payload_body(), create_embeddings(), create_rerank(), rerank(), embedding_vector(), RerankRequest (+5 more)

### Community 47 - "SessionLocal"
Cohesion: 0.07
Nodes (35): get_session(), SessionLocal(), seconds_until_daily_run(), _project_key(), test_env_status_admin_only_and_redacted(), _request_rows(), test_chat_non_stream_shape_headers_and_log(), test_chat_stream_done_and_include_usage() (+27 more)

### Community 48 - "sys"
Cohesion: 0.18
Nodes (8): main(), _token_from_env(), main(), recommendations(), main(), port_open(), main(), wait_port()

### Community 49 - "model_inspect.py"
Cohesion: 0.17
Nodes (20): _base_fields(), _chat_template(), _format(), _from_repo_id(), _front_matter(), _inside(), _inspect_folder(), _inspect_gguf() (+12 more)

### Community 50 - "Profile: full"
Cohesion: 0.07
Nodes (29): is_enabled, is_pinned, is_enabled, is_pinned, is_enabled, is_pinned, is_enabled, is_pinned (+21 more)

### Community 51 - "quota_service.py"
Cohesion: 0.18
Nodes (11): QuotaRule, QuotaService, Totals, _UsageEntry, QuotaExceeded, _project(), test_cost_quota_blocks_until_next_utc_day(), test_image_quota_counts_requested_n() (+3 more)

### Community 52 - "Seed Models: Models"
Cohesion: 0.08
Nodes (26): models, alias, artifact_path, artifact_sha256, context_window, convert, device, embedding_dimensions (+18 more)

### Community 53 - "Error Handling Tests"
Cohesion: 0.16
Nodes (17): _app(), _rl(), _Body, _client(), test_body_over_limit_by_content_length_is_413(), test_body_over_limit_chunked_is_413(), gen(), test_body_under_limit_passes() (+9 more)

### Community 54 - "unit/test_provider_discovery.py"
Cohesion: 0.10
Nodes (15): alias_for(), guess_model_type(), parse_openai_model(), _per_mtok(), get_preset(), ProviderPreset, _args(), test_alias_for_normalizes_upstream_id() (+7 more)

### Community 56 - "Profile: ram16"
Cohesion: 0.08
Nodes (23): is_enabled, is_enabled, is_pinned, is_enabled, is_enabled, is_pinned, is_enabled, models (+15 more)

### Community 57 - "config.py"
Cohesion: 0.05
Nodes (21): _dotenv(), configure_db(), create_engine(), dispose_db(), get_engine(), ping_db(), db(), _db_reachable() (+13 more)

### Community 58 - "OV Diffusion Tests"
Cohesion: 0.09
Nodes (24): sha256_artifact(), sha256_file(), _Events, _generate(), test_cancel_within_one_step(), test_image_to_image(), test_text_to_image_deterministic_25_steps(), _Events (+16 more)

### Community 59 - "OpenAI SDK Examples"
Cohesion: 0.09
Nodes (14): Request mapping, Acceptance Criteria, images(), json_mode(), stream(), tools(), vision(), _client() (+6 more)

### Community 60 - "Profile: remote-only"
Cohesion: 0.08
Nodes (23): is_enabled, is_enabled, is_enabled, is_enabled, is_enabled, is_enabled, models, local/qwen2.5-7b (+15 more)

### Community 61 - "Load Tests & Port Wait"
Cohesion: 0.22
Nodes (8): _duration(), fake_gateway(), _free_port(), _open_loop(), _pct(), _save(), test_scenario_a_50_concurrent_streams(), test_scenario_b_non_stream_steps()

### Community 62 - "Admin Integration Tests"
Cohesion: 0.13
Nodes (11): admin(), _audit_count(), _audits(), _project_id(), test_catalog_pricing_and_provider_auto_route(), test_key_allowed_models_override_project(), test_model_route_changes_apply_without_restart(), test_pin_over_budget_rejected_atomically() (+3 more)

### Community 63 - "Auth Integration Tests"
Cohesion: 0.20
Nodes (20): _app(), _bearer(), _chat(), client(), _key(), _project(), test_admin_routes_require_admin_role(), test_auth_context_carries_allowed_model_patterns() (+12 more)

### Community 64 - "local_model_service.py"
Cohesion: 0.20
Nodes (17): _abs(), allowed_roots(), build_model_create(), candidates(), _check_registrable(), display_path(), estimate_vram_mb(), _extra_warnings() (+9 more)

### Community 65 - "spike_embed.py"
Cohesion: 0.06
Nodes (36): Alur dependensi, Daftar Task — LLM Gateway (PRD v2.0), Definition of Done (berlaku untuk setiap task), Perubahan dari versi task sebelumnya, eval_set(), _long_text(), _long_texts(), query_set() (+28 more)

### Community 66 - "test_ov_rerank.py"
Cohesion: 0.15
Nodes (12): OVRerankBackend, fake(), _loaded(), spec(), test_factory_creates_rerank_backend(), test_invalid_input_rejected(), test_load_on_gpu_with_batch_top_n(), test_other_capabilities_not_supported() (+4 more)

### Community 67 - "Seed Models: Local Params"
Cohesion: 0.08
Nodes (26): allowed_sizes, cache_dir, cached_input_cost_per_mtok, default_steps, default_strength, device, drop_params, fim_max_prompt_tokens (+18 more)

### Community 68 - "DB Model Tests"
Cohesion: 0.22
Nodes (15): inspect(), _count(), _load_manage(), _make_chain(), _seed_data(), test_check_constraints(), test_client_key_requires_project(), test_delete_project_cascades_keys_and_nulls_requests() (+7 more)

### Community 69 - "UnifiedChatRequest"
Cohesion: 0.16
Nodes (7): UnifiedChatRequest, ChatService, clamp_max_tokens(), gemini_discovered(), GeminiProvider, Spesifikasi, test_gemini_discovered_maps_supported_actions()

### Community 70 - "test_anthropic.py"
Cohesion: 0.17
Nodes (18): AnthropicPayload, build_payload(), _collect_tool_calls(), _provider(), _req(), test_base64_and_url_images(), test_embeddings_not_supported(), test_json_object_without_schema_adds_system_instruction() (+10 more)

### Community 71 - "Model Memory Measurement"
Cohesion: 0.18
Nodes (8): DeviceMemory, measure_llm(), PeakSampler, main(), _png(), run(), generate(), _to_tensor()

### Community 72 - "pricing.py"
Cohesion: 0.16
Nodes (9): model_pricing(), _num(), price_kind(), _Priced, route_pricing(), M, test_model_pricing_only_exposes_numbers_for_paid_models(), test_route_pricing_is_range_over_paid_candidates() (+1 more)

### Community 73 - "pytest"
Cohesion: 0.10
Nodes (34): ToolDef, json_response(), mock_http(), make(), model_cfg(), provider_cfg(), Recorder, settings() (+26 more)

### Community 74 - "Admin Query Pagination"
Cohesion: 0.23
Nodes (13): UsageQuery, decode_cursor(), encode_cursor(), get_request(), _jsonable(), _limit(), list_audit(), list_requests() (+5 more)

### Community 75 - "Settings"
Cohesion: 0.15
Nodes (6): Settings, init_db(), check_devices(), lifespan(), RuntimeStartError, device_budgets()

### Community 76 - "helper.py"
Cohesion: 0.14
Nodes (10): live(), metrics(), _privileged(), ready(), live(), metrics(), ready(), _dependency() (+2 more)

### Community 77 - "model_controller.py"
Cohesion: 0.31
Nodes (6): _allowed(), get_model(), list_models(), _objects(), get_model(), list_models()

### Community 78 - "test_model_inspect.py"
Cohesion: 0.22
Nodes (19): inspect_artifact(), _gguf(), _ov_llm(), test_coder_model_gets_fim(), test_diffusion_folder(), test_embedding_detected_from_name_and_pooling(), test_folder_with_single_gguf_points_to_file(), test_gguf_file_read_from_header() (+11 more)

### Community 79 - "manager.py"
Cohesion: 0.06
Nodes (7): ModelNotWhitelisted, LocalBackend, backend_class(), create_backend(), DeviceStatus, EventRecorder, _NullRecorder

### Community 80 - "runtime_controller.py"
Cohesion: 0.14
Nodes (9): load_model(), metrics(), reload_catalog(), shutdown(), _state(), status(), unload_model(), require_runtime_token() (+1 more)

### Community 81 - "Client Integration Docs"
Cohesion: 0.10
Nodes (22): Konsol LLM Gateway page (index.html), Admin Console (/console), GET /admin/env-status, API key lgw_<prefix>_<secret> (HMAC + pepper), X-Caller-Task / X-Caller-Agent headers, Error format {error: message,type,code,param} + retry table, X-Gateway-Model / Provider / Device response headers, api_keys table (+14 more)

### Community 82 - "EventService"
Cohesion: 0.18
Nodes (4): _as_uuid(), EventService, _BrokenSession, test_record_falls_back_to_jsonl_when_db_down()

### Community 83 - "Local Benchmarks"
Cohesion: 0.22
Nodes (12): 8.2 Chat completion (stream), 4. ORM (`app/models/`), bench_chat(), bench_fim(), bench_image(), load_ms(), main(), pct() (+4 more)

### Community 84 - "migrations/env.py"
Cohesion: 0.11
Nodes (15): _configure(), _database_url(), do_run_migrations(), run_async_migrations(), run_migrations_offline(), downgrade(), _in(), upgrade() (+7 more)

### Community 85 - "Error Handler Middleware"
Cohesion: 0.23
Nodes (8): gateway_error_response(), _handle_gateway_error(), _handle_http_exception(), _handle_unexpected(), _handle_validation_error(), _loc_to_param(), register_error_handlers(), _request_id()

### Community 86 - "test_runtime_embed.py"
Cohesion: 0.18
Nodes (17): _app(), _client(), _close(), _Events, _factory(), _provider(), specs(), test_embeddings_on_chat_model_is_capability_error() (+9 more)

### Community 87 - "Admin Usage Verification"
Cohesion: 0.36
Nodes (4): provider_billing(), usage(), usage_by_tag(), usage_verify()

### Community 88 - "Profile Integration Tests"
Cohesion: 0.42
Nodes (11): load_seed(), _manage(), _profile(), routes_of(), _state(), test_apply_ram16_then_full_roundtrip(), test_full_profile_matches_seed_routes(), test_invalid_profile_rejected_without_changes() (+3 more)

### Community 89 - "time"
Cohesion: 0.09
Nodes (17): embedding_response(), observe_generation(), Lease, InferenceService, _with_warnings(), x_runtime(), catalog_spec(), kb_chunks() (+9 more)

### Community 90 - "models"
Cohesion: 0.08
Nodes (25): is_enabled, is_enabled, is_enabled, is_enabled, is_enabled, is_pinned, is_enabled, models (+17 more)

### Community 91 - "llm_gateway (OpenAI-compatible LLM gateway)"
Cohesion: 0.11
Nodes (22): Release 0.1.0 (2026-10-28), audit_logs table, models table (runtime catalog source of truth), providers table, runtime_events table, Deployment Mode A (no Traefik), Runtime supervisor (start-runtime.bat, max 5 restarts), cpu_ratio metric (no CPU inference proof) (+14 more)

### Community 92 - "NPU & FIM Model Notes"
Cohesion: 0.13
Nodes (16): Coding assistant integration (Continue, Cline, Aider, Open WebUI, Cursor), Continue Qwen FIM prompt template, --behind-proxy (proxy_headers, TRUST_PROXY), Deployment Mode B (Traefik :8080, admin ipAllowList, rate limit), Optional self-signed TLS (websecure entrypoint), Default virtual routes (fast, smart, local, code, autocomplete, vision, image, embed-default), local/qwen2.5-7b, local/qwen2.5-coder-1.5b (NPU, FIM) (+8 more)

### Community 93 - "converters.py"
Cohesion: 0.19
Nodes (13): create_chat_completion(), _capabilities(), chat_capabilities(), chat_chunk(), chat_response(), chat_to_unified(), image_meta(), image_response() (+5 more)

### Community 94 - "Local Smoke Script"
Cohesion: 0.45
Nodes (10): _chat_prompt(), code_chat(), _config(), _device(), fim(), _generate(), main(), _pipe() (+2 more)

### Community 95 - "test_priority.py"
Cohesion: 0.15
Nodes (8): PrioritySemaphore, _body(), service(), test_bulk_concurrency_limited(), test_cancelled_waiter_does_not_leak_slot(), test_interactive_overtakes_running_bulk(), test_invalid_priority_and_cancel(), test_release_goes_to_highest_priority_then_fifo()

### Community 96 - "Seed Models: Providers"
Cohesion: 0.17
Nodes (12): adapter, headers, X-Title, providers, api_key_env, base_url, code, config (+4 more)

### Community 97 - "health_service.py"
Cohesion: 0.13
Nodes (5): check_db(), HealthService, observe_request(), render(), request_started()

### Community 99 - "PRD — LLM Gateway"
Cohesion: 0.12
Nodes (18): 11. Keamanan, 12. Logging & Observability, 13. Kebutuhan Non-Fungsional, 14. Konfigurasi (`.env`), 16. Integrasi Klien, 17. Risiko & Mitigasi, 18. Milestone, 19. Acceptance Criteria Rilis v1 (+10 more)

### Community 100 - "Secret Scan Script"
Cohesion: 0.29
Nodes (9): Generate (image-to-image, `/v1/images/edits`), Caller tracing, _is_log(), main(), mask(), scan_db(), scan_logs(), scan_text() (+1 more)

### Community 101 - "observe.py"
Cohesion: 0.09
Nodes (21): audit_logs(), get_request(), list_requests(), provider_billing(), runtime_events(), runtime_load(), runtime_status(), runtime_unload() (+13 more)

### Community 102 - "tasks/README.md"
Cohesion: 0.11
Nodes (15): Acceptance Criteria, Deliverables, TASK-03 — Utils: Logger, Request Context, Helper, Tujuan, Acceptance Criteria, Deliverables, TASK-07 — Provider Adapter: OpenAI, Tujuan (+7 more)

### Community 103 - "Console Route"
Cohesion: 0.44
Nodes (5): console_asset(), console_page(), _forbidden(), _hostname(), is_local_request()

### Community 104 - "load_settings"
Cohesion: 0.25
Nodes (12): ConfigError, load_settings(), test_budgets_and_body_bytes(), test_cors_origins_comma_separated(), test_cpu_fallback_in_prod_warns(), test_database_url_must_be_async_and_not_placeholder(), test_missing_database_url(), test_provider_secret() (+4 more)

### Community 105 - "JS SDK Example"
Cohesion: 0.25
Nodes (7): client, dependencies, openai@^6.0.0, name, private, type, openai

### Community 106 - "Langkah"
Cohesion: 0.12
Nodes (15): 0. Prasyarat Python, 1. Identifikasi hardware — `scripts/probe_devices.py`, 2. Instal stack OpenVINO, 3. Unduh IR siap pakai — `scripts/download_models.py`, 4. Konversi — `scripts/convert_openvino.py` (wrapper `optimum-cli`), 5. Uji SD — `scripts/test_sd.py` (OpenVINO GenAI), 6. Ukur memori & performa LLM — `scripts/measure_models.py`, 7. Smoke test kualitas — `scripts/smoke_local.py` (+7 more)

### Community 108 - "test_health_ready.py"
Cohesion: 0.28
Nodes (11): _admin_key(), _app(), _client(), _runtime_handler(), test_degraded_when_runtime_down_or_pinned_missing(), test_details_hidden_for_remote_clients(), test_live_fast(), test_metrics_merges_runtime_metrics() (+3 more)

### Community 109 - "controllers/admin/local_models.py"
Cohesion: 0.20
Nodes (7): register(), scan(), inspect_local_model(), register_local_model(), scan_local_models(), LocalModelInspect, LocalModelRegister

### Community 110 - "Hermes Tool Prompt"
Cohesion: 0.22
Nodes (4): tool_names(), _call_block(), render_hermes_messages(), tools_system_block()

### Community 111 - "Seed Models: Routes"
Cohesion: 0.29
Nodes (6): routes, alias, description, targets, model, priority

### Community 112 - "get_settings"
Cohesion: 0.21
Nodes (7): get_settings(), _client_ip(), runtime_bind_host(), main(), main(), test_provider_health_degraded_when_runtime_down(), test_settings_parse_runtime_allowed_models_csv()

### Community 113 - "B. Gemini — `gemini_provider.py`, `code="gemini"`"
Cohesion: 0.13
Nodes (14): A. Anthropic — `anthropic_provider.py`, `code="anthropic"`, Acceptance Criteria, B. Gemini — `gemini_provider.py`, `code="gemini"`, Deliverables, Embeddings, Error mapping, Error mapping, Request mapping (+6 more)

### Community 114 - "openai_compat.py"
Cohesion: 0.22
Nodes (5): ChatCompletionRequest, EmbeddingRequest, OpenAIRequest, RerankDocument, Schema (`app/schemas/openai_compat.py`)

### Community 116 - "Image2ImagePipeline"
Cohesion: 0.23
Nodes (4): _ImagePipeline, Tensor, Text2ImagePipeline, Tokenizer

### Community 117 - "convert_openvino.py"
Cohesion: 0.26
Nodes (7): _conn(), _counts(), main(), _run(), fetch_source(), _isolated_deps(), main()

### Community 118 - "SD1.5 img2img Smoke"
Cohesion: 0.50
Nodes (5): SD1.5 Image-to-Image Smoke Test Output, Image-to-Image (img2img) Generation, Image Generation Smoke Test, Stable Diffusion 1.5, Surreal Painted Scene (hooded figure with ornate ring, starry blue landscape, moon)

### Community 119 - "Request"
Cohesion: 0.15
Nodes (20): cache_reload(), Request, cache_reload(), retention(), chat_completions(), get_auth(), _raw_key(), _body() (+12 more)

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
Cohesion: 0.17
Nodes (6): Chat & streaming, _encode_ids(), GenerationConfig, LLMPipeline, LLMTokenizer, VLMPipeline

### Community 124 - "test_runtime_rerank.py"
Cohesion: 0.19
Nodes (6): _Events, _provider(), test_gateway_local_provider_maps_runtime_errors(), test_gateway_local_provider_rerank(), test_remote_openai_compatible_rerank(), test_remote_rerank_http_errors()

### Community 132 - "BodySizeLimitMiddleware"
Cohesion: 0.22
Nodes (3): BodySizeLimitMiddleware, limited_receive(), _drain_receive()

### Community 133 - "gguf.py"
Cohesion: 0.33
Nodes (5): GGUFError, _read(), read_metadata(), _skip_array(), _string()

### Community 148 - "Langkah"
Cohesion: 0.15
Nodes (12): 1. Inisialisasi repo (Git portable), 2. Install dependency (Conda Prompt), 3. Buat struktur folder, 4. `scripts/env.bat`, 5. `app/main.py` minimal, 6. `scripts/start-gateway.bat` (versi awal), 7. File pendukung, Acceptance Criteria (+4 more)

### Community 149 - "Task v1.0.0 — LLM Gateway (Embedding Lokal OpenVINO GPU & Dukungan Market Intelligence)"
Cohesion: 0.22
Nodes (9): Daftar Task, LGW-V1-02 — Backend runtime `openvino_embed`, LGW-V1-04 — Embedding volume besar, LGW-V1-05 — Benchmark di GPU target, LGW-V1-06 — Route `creative`/`extract`, structured output, tag usage, budget, LGW-V1-07 — Testing, dokumentasi, rilis v1.0.0, Ringkasan, Task v1.0.0 — LLM Gateway (Embedding Lokal OpenVINO GPU & Dukungan Market Intelligence) (+1 more)

### Community 150 - "TASK-12 — Runtime Backend OpenVINO: Stable Diffusion v1.5 (Text-to-Image & Image-to-Image) di NPU"
Cohesion: 0.18
Nodes (10): Acceptance Criteria, Deliverables, Generate (text-to-image, `/v1/images/generations`), Integrasi, Load, `runtime/backends/ov_diffusion_backend.py` (`kind="openvino_diffusion"`), TASK-12 — Runtime Backend OpenVINO: Stable Diffusion v1.5 (Text-to-Image & Image-to-Image) di NPU, Tujuan (+2 more)

### Community 151 - "Spesifikasi"
Cohesion: 0.15
Nodes (12): Acceptance Criteria, Benchmark lokal (NF11), Daftar test wajib, Deliverables, Fixture DB, Kualitas kode, Load test, Spesifikasi (+4 more)

### Community 152 - "test_live_providers.py"
Cohesion: 0.36
Nodes (4): client(), _require(), test_chat_non_stream_and_stream(), test_embeddings()

### Community 153 - "Attempt"
Cohesion: 0.13
Nodes (9): Attempt, `app/services/chat_service.py`, `app/services/router_service.py`, Deliverables, Fallback untuk model lokal, Spesifikasi, TASK-13 — Service: Router, Fallback & Eksekusi Chat, Tujuan (+1 more)

### Community 155 - "adr/README.md"
Cohesion: 0.09
Nodes (13): Architecture Decision Records, Framework integration (LangChain, LlamaIndex, CrewAI, AutoGen), OpenAI-compatible client integration (base URL /v1, lgw_ key, route as model), Database ERD (PostgreSQL llm_gateway), MVC dan batas modul, Titik ekstensi, Backup & restore (backup-db.bat, pg_dump/pg_restore), Dokumentasi LLM Gateway (+5 more)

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
Cohesion: 0.15
Nodes (12): Acceptance Criteria, `CHANGELOG.md`, Deliverables, `docs/admin-api.http`, `docs/database.md`, `docs/hardware.md` & `docs/perf-report.md`, `docs/model-catalog.md`, `docs/operations.md` (lanjutan TASK-19) (+4 more)

### Community 162 - "Spesifikasi"
Cohesion: 0.17
Nodes (11): Acceptance Criteria, `app/services/key_service.py`, `app/utils/auth.py` (FastAPI dependencies), `app/utils/crypto.py`, `AuthContext` (dataclass, `app/schemas/common.py`), CLI bootstrap (`scripts/manage.py`), Deliverables, Format key (+3 more)

### Community 163 - "Spesifikasi"
Cohesion: 0.18
Nodes (10): Acceptance Criteria, `app/core/config.py`, `app/core/lifespan.py`, `app/main.py`, `app/middlewares/error_handler.py`, `app/utils/errors.py`, Deliverables, Spesifikasi (+2 more)

### Community 164 - "Langkah"
Cohesion: 0.18
Nodes (10): 1. Siapkan database (sekali), 2. `scripts/start-postgres.bat` (wrapper), 3. `app/core/database.py`, 5. Alembic, 6. Seed (`scripts/manage.py seed`), Acceptance Criteria, Deliverables, Langkah (+2 more)

### Community 165 - "Spesifikasi"
Cohesion: 0.18
Nodes (10): Acceptance Criteria, Akuntabilitas device (model lokal), `app/services/usage_service.py`, Deliverables, Gambar, Konsistensi, Spesifikasi, Sweeper orphan (+2 more)

### Community 166 - "7. Arsitektur"
Cohesion: 0.20
Nodes (10): 7.1 Diagram Komponen, 7.2 Pola MVC (Layering), 7.3 Struktur Folder, 7.4 Katalog Model Lokal, 7.5 Alokasi Perangkat & Device Manager, 7. Arsitektur, A. Model wajib, B. Model tambahan llama.cpp (GGUF, GPU) (+2 more)

### Community 167 - "Spesifikasi"
Cohesion: 0.20
Nodes (9): 2. Kontrak backend (`runtime/backends/base.py`), 4. Eksekusi non-blocking, 5. Endpoint runtime, 7. Supervisor sederhana, Acceptance Criteria, Deliverables, Spesifikasi, TASK-10 — Local Runtime: Proses Terpisah, Device Manager & Adapter Gateway (+1 more)

### Community 168 - "DeviceProbe"
Cohesion: 0.33
Nodes (4): detect(), DeviceProbe, _probe_openvino(), _probe_system()

### Community 169 - "call_model"
Cohesion: 0.24
Nodes (6): call_model(), call_retry_busy(), png_data_url(), test_gpu_npu_contention(), timed(), worker()

### Community 170 - "create_model"
Cohesion: 0.25
Nodes (4): create_model(), delete_model(), get_catalog(), list_models()

### Community 171 - "derive_tasks"
Cohesion: 0.22
Nodes (6): derive_tasks(), Kapabilitas, Model lokal, Opsi adapter, Provider, Rancangan MIG-02

### Community 172 - "parse_request_tags"
Cohesion: 0.33
Nodes (5): parse_request_tags(), test_empty_header(), test_invalid_pair_ignored_with_warning(), test_more_than_five_pairs_truncated(), test_valid_tags_parsed()

### Community 173 - "Endpoint & aturan bisnis"
Cohesion: 0.22
Nodes (8): Acceptance Criteria, Audit (`app/services/audit_service.py`), Deliverables, Endpoint & aturan bisnis, Konvensi respons, Spesifikasi, TASK-17 — Admin API & Audit Log, Tujuan

### Community 174 - "TASK-18 — Health Check & Metrics"
Cohesion: 0.22
Nodes (8): Acceptance Criteria, `app/routes/health.py` (tanpa auth), Deliverables, Health Local Runtime (`runtime/routes/health.py`), Metrics — `app/utils/metrics.py` (`prometheus_client`), Spesifikasi, TASK-18 — Health Check & Metrics, Tujuan

### Community 175 - "test_local_models.py"
Cohesion: 0.25
Nodes (3): admin(), _folder(), test_scan_then_register_existing_ir()

### Community 176 - "integration/test_provider_discovery.py"
Cohesion: 0.28
Nodes (4): admin(), _count(), test_discover_then_import_matching_models(), test_import_upstream_failure_writes_nothing()

### Community 177 - "5. Batasan Lingkungan (Constraints)"
Cohesion: 0.21
Nodes (8): 5.1 Software, 5.2 Hardware, 5.3 Implikasi desain, 5. Batasan Lingkungan (Constraints), 6.1 Fungsional (Must Have — v1), 6.2 Should Have (v1.1), 6.3 Could Have (v2), 6. Ruang Lingkup Fitur

### Community 178 - "9. Desain Database"
Cohesion: 0.25
Nodes (8): 9.1 ERD (ringkas), 9.2 DDL, 9.3 Aturan data, 9.4 Isi `models.config` untuk model lokal, 9.5 Seed awal, 9. Desain Database, LGW-V1-03 — Profil `remote-embed-gpu`, whitelist, route, key, local()

### Community 179 - "Spesifikasi"
Cohesion: 0.25
Nodes (7): Acceptance Criteria, Controllers, Deliverables, Routes (`app/routes/v1/*.py`), Spesifikasi, TASK-14 — Public API v1: Schema, Controller, Route, Tujuan

### Community 180 - "MIG-01–03 — Gateway mandiri & adapter dinamis"
Cohesion: 0.25
Nodes (5): Keputusan (7 Des 2026), MIG-01–03 — Gateway mandiri & adapter dinamis, Tujuan, Urutan kerja, TextRerankPipeline

### Community 181 - "0003_route_config_image_edits.py"
Cohesion: 0.32
Nodes (4): downgrade(), _in(), upgrade(), upgrade()

### Community 182 - "10. Spesifikasi API"
Cohesion: 0.33
Nodes (6): 10.1 Konvensi, 10.2 Endpoint publik (client key), 10.3 Endpoint admin (admin key, prefix `/admin`), 10.4 Ops, 10.5 API internal Local Runtime (127.0.0.1:8100, header `X-Runtime-Token`), 10. Spesifikasi API

### Community 183 - "_local_provider"
Cohesion: 0.53
Nodes (6): _local_provider(), _model(), test_provider_capability_and_images(), test_provider_chat_runtime_meta(), test_provider_model_busy_is_retryable_for_fallback(), test_provider_stream_runtime_meta_last()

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
- **31 isolated node(s):** `llm_gateway`, `D:\Data.Fahrul\Documents\PortableDev\bin\graphify-mcp.exe`, `npx`, `Konsol LLM Gateway page (index.html)`, `GET /admin/env-status` (+26 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1279 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **35 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AuthContext` connect `Public API Controllers` to `Model & Project Services`, `Chat/Image Service Context`, `Rate Limit & Quota`, `Admin Catalog CRUD`, `Router Service & Fallback`, `Usage Accounting`, `keys.py`, `controllers/common.py`, `ORM Models Base`, `actor`, `Spesifikasi`, `image_controller.py`, `API Key Service`, `create_model`, `embedding_controller.py`, `config.py`, `Auth Integration Tests`, `model_controller.py`, `converters.py`, `observe.py`, `Usage Endpoint`, `controllers/admin/local_models.py`, `Request`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 34 inferred relationships involving `ModelConfig` (e.g. with `ModelCatalog` and `ProviderRegistry`) actually correct?**
  _`ModelConfig` has 34 INFERRED edges - model-reasoned connections that need verification._
- **What connects `llm_gateway`, `D:\Data.Fahrul\Documents\PortableDev\bin\graphify-mcp.exe`, `npx` to the rest of the system?**
  _31 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Model & Project Services` be split into smaller, more focused modules?**
  _Cohesion score 0.06982670744138635 - nodes in this community are weakly interconnected._
- **Why does `get_settings()` connect `get_settings` to `Model & Project Services`, `Chat/Image Service Context`, `app/core/lifespan.py`, `SSE Streaming`, `Router Service & Fallback`, `Usage Accounting`, `Public API Controllers`, `Runtime App State`, `controllers/common.py`, `ORM Models Base`, `actor`, `utcnow`, `registry.py`, `Model Download & Measure Scripts`, `manage.py CLI`, `OpenVINO Common Loading`, `manage_models.py`, `image_controller.py`, `API Key Service`, `test_local_models.py`, `SessionLocal`, `unit/test_provider_discovery.py`, `_local_provider`, `config.py`, `DB Model Tests`, `pytest`, `Settings`, `helper.py`, `migrations/env.py`, `Error Handler Middleware`, `test_runtime_embed.py`, `Local Smoke Script`, `load_settings`, `controllers/admin/local_models.py`, `convert_openvino.py`, `test_runtime_rerank.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 71 inferred relationships involving `AuthContext` (e.g. with `create_model()` and `create_provider()`) actually correct?**
  _`AuthContext` has 71 INFERRED edges - model-reasoned connections that need verification._
- **Should `Chat/Image Service Context` be split into smaller, more focused modules?**
  _Cohesion score 0.06491228070175438 - nodes in this community are weakly interconnected._