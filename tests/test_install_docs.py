from pathlib import Path


def test_install_runbook_is_wheel_first_platform_complete_and_honest_about_publication():
    root = Path(__file__).parents[1]
    text = (root / "install.md").read_text(encoding="utf-8")
    normalized = " ".join(line.lstrip("> ").strip() for line in text.splitlines())

    for heading in (
        "## Requirements",
        "## Supported versions",
        "## Agent quick path",
        "## Manual path",
        "## Verify",
        "## Upgrade",
        "## Uninstall",
        "## Troubleshooting",
    ):
        assert heading in text
    for platform in ("Windows", "macOS", "Linux"):
        assert platform in text
    for command in (
        "python -m pip install --upgrade dcc-mcp-wwise",
        "dcc-mcp-wwise doctor --json",
        "dcc-mcp-wwise verify --json",
        "python -m pip uninstall dcc-mcp-wwise",
    ):
        assert command in text
    assert "https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-wwise/main/install.md" in text
    assert "DCC_MCP_WWISE_WAAPI_ALLOWED_HOSTS" in text
    assert "https://pypi.org/pypi/dcc-mcp-wwise/json" in text
    assert "PyPI Trusted Publisher" in text
    assert "digest-pinned" in normalized
    assert "latest PyPI version" in normalized
    assert "check the catalog version and digest" in normalized
    assert "not established by repository code" in normalized
    assert "not been validated against a real Wwise Authoring/WAAPI session" in normalized
    assert "no adapter-managed external binary cache" in text
    assert "Linux remote verification is preflight-only" in text
    assert "Remote WSS success returns exit `10` with `failure_stage: host_binding`" in text
    assert "dcc-mcp-core>=0.20.14,<1.0.0" in text
    assert "Loopback success without `--host-pid` also returns exit `10`" in text
    assert "dcc-mcp/dcc-mcp-core#2252" in text
    assert 'pip install -e ".[dev]"' not in text


def test_readme_quick_start_routes_agents_through_live_publication_gates():
    readme = (Path(__file__).parents[1] / "README.md").read_text(encoding="utf-8")
    quick_start = readme.split("## Quick start", 1)[1].split("## Audio showcase", 1)[0]
    normalized = " ".join(quick_start.split())

    assert "https://pypi.org/pypi/dcc-mcp-wwise/json" in quick_start
    assert "digest-pinned" in normalized
    assert "latest PyPI version" in normalized
    assert "check the catalog version and digest" in normalized
    assert "not been validated against a real Wwise Authoring/WAAPI session" in normalized
    assert "dcc-mcp-wwise doctor --json" in quick_start
    assert "dcc-mcp-wwise verify --json" in quick_start
    assert "--host-pid $wwisePid" in quick_start
    assert 'pip install -e ".[dev]"' not in quick_start
    assert "install.md" in quick_start


def test_direct_and_core_managed_install_steps_are_separate():
    root = Path(__file__).parents[1]
    text = (root / "install.md").read_text(encoding="utf-8")
    quick = text.split("## Agent quick path", 1)[1].split("## Manual path", 1)[0]
    direct = quick.split("### Direct PyPI install", 1)[1].split("### Core-managed install", 1)[0]
    managed = quick.split("### Core-managed install", 1)[1].split("Enable WAAPI", 1)[0]

    assert "python -m pip install --upgrade dcc-mcp-wwise" in direct
    assert "python -m pip install --upgrade dcc-mcp-wwise" not in managed
    assert (
        "dccmcp install --dcc-type wwise --version <catalog-version> --python <python-path> --json"
        in managed
    )
    assert "--version <catalog-version> --python <python-path> --execute --json" in managed
    assert "verifies the" in managed and "pinned wheel digest" in managed
    upgrade = text.split("## Upgrade", 1)[1].split("## Uninstall", 1)[0]
    assert "Do not use the unpinned PyPI upgrade command for that path" in " ".join(upgrade.split())


def test_ci_runs_the_public_doctor_contract_smoke():
    workflow = (Path(__file__).parents[1] / ".github" / "workflows" / "ci.yml").read_text(
        encoding="utf-8"
    )

    assert "Doctor contract smoke" in workflow
    assert "pytest tests/test_doctor.py -q" in workflow


def test_ci_smokes_the_built_wheel_entry_point():
    workflow = (Path(__file__).parents[1] / ".github" / "workflows" / "ci.yml").read_text(
        encoding="utf-8"
    )

    assert "Wheel entry-point smoke" in workflow
    assert "wheel-smoke/bin/dcc-mcp-wwise --version" in workflow
