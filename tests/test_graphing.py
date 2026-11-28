"""Tests for the graphify document-graph integration (GraphifyUpdater)."""

from auto_file.core.understander import LlamaServerManager


def test_llama_server_manager_defaults_to_8k_context():
    mgr = LlamaServerManager(binary="/usr/bin/llama-server", model="/tmp/x.gguf")
    assert mgr.ctx == 8192


def test_llama_server_manager_ctx_is_configurable():
    mgr = LlamaServerManager(binary="/usr/bin/llama-server", model="/tmp/x.gguf", ctx=4096)
    assert mgr.ctx == 4096
