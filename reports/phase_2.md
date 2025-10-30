# Phase 2: Chat MVP (Text) with Citations — completed
**Tests:** 7 passed, 0 failed
**Artifacts:** apps/api/routes_ingest.py, apps/api/ingest_utils.py, apps/streamlit/Home.py
**Key Features:** /ingest endpoint, Page PNG rendering, Text chunking, Embeddings adapter, Pinecone mock adapter
**Pending:** —
**Next:** 3
**Notes:** Phase 2 ingest complete (offline embeddings + mock Pinecone in tests; real Pinecone ready).

```
.......                                                                  [100%]
==================================== PASSES ====================================
________________________ test_streamlit_module_imports _________________________
----------------------------- Captured stderr call -----------------------------
2025-10-29 21:53:35.472 WARNING streamlit.runtime.scriptrunner_utils.script_run_context: Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.472 WARNING streamlit.runtime.scriptrunner_utils.script_run_context: Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 
  [33m[1mWarning:[0m to view this Streamlit app on a browser, run it with the following
  command:

    streamlit run /multiModalRag/venv/bin/pytest [ARGUMENTS]
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.504 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Session state does not function when running a script without `streamlit run`
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
2025-10-29 21:53:35.515 Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
=========================== short test summary info ============================
PASSED apps/api/tests/test_config_summary.py::test_config_summary_has_booleans
PASSED apps/api/tests/test_healthz.py::test_healthz_ok
PASSED apps/api/tests/test_ingest_pdf_flow.py::test_ingest_and_page_image
PASSED apps/streamlit/tests/test_app_starts.py::test_streamlit_module_imports
PASSED tests/test_chunker_offline.py::test_simple_chunk_overlap
PASSED tests/test_env_load.py::test_env_variables_exist
PASSED tests/test_report_hook.py::test_reports_folder_exists
7 passed, 5 warnings in 0.54s

<sys>:0: DeprecationWarning: builtin type swigvarlink has no __module__ attribute

```