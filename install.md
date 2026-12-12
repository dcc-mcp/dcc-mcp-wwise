# Installing dcc-mcp-wwise

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/dcc-buddy-wwise-icon-dark.svg">
  <img align="right" src="docs/assets/dcc-buddy-wwise-icon.svg" width="32" height="32" alt="">
</picture>

This is the canonical standalone adapter runbook. Agents should read the
[raw file](https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-wwise/main/install.md)
before changing an installation.

> [!IMPORTANT]
> Do not infer publication from a source version or GitHub tag. Require
> `https://pypi.org/pypi/dcc-mcp-wwise/json` to resolve the intended non-yanked
> wheel and sdist before using the PyPI commands below. As of 2026-12-03, the
> [Core catalog](https://github.com/dcc-mcp/dcc-mcp-core/blob/23fd89481706a8cfad3488adf3c13516a1453252/dcc-mcp-catalog.yml#L630-L645)
> lists a digest-pinned 0.1.6 wheel, while PyPI offers 0.1.8. For a
> Core-managed install, check the catalog version and digest for the intended
> release rather than assuming it installs the latest PyPI version.
> PyPI Trusted Publisher configuration is an external repository gate and is
> not established by repository code; repository CI cannot prove that account
> configuration. This release workflow has not been validated against a real
> Wwise Authoring/WAAPI session.

## Requirements

- Audiokinetic Wwise Authoring 2024.1 or newer.
- **Enable Wwise Authoring API** in **Project > User Preferences**.
- Python 3.10 or newer outside Wwise.
- `dcc-mcp-core>=0.22.2,<1.0.0` in the adapter environment.
- The default loopback endpoint `ws://127.0.0.1:8080/waapi`, or an
  operator-secured remote `wss://` endpoint whose hostname is listed in
  `DCC_MCP_WWISE_WAAPI_ALLOWED_HOSTS`.

The adapter uses Audiokinetic's official `waapi-client` and typed WAAPI calls.
It never installs Python or files inside Wwise and does not expose raw WAAPI
scripting or UI automation.

## Supported versions

| Platform | Supported topology | Wwise ownership |
| --- | --- | --- |
| Windows | Adapter and Wwise on the same machine over loopback | Audiokinetic Launcher |
| macOS | Adapter and Wwise on the same machine over loopback | Audiokinetic Launcher |
| Linux | Remote doctor/verify only | Remote Windows/macOS operator |

Wwise Authoring is not provisioned by this adapter. There is no “latest” page
scrape, downloaded host payload, or adapter-managed executable. Consequently,
there is no adapter-managed external binary cache to upgrade or clean.

Linux remote verification is preflight-only. The long-lived adapter service is
bound to a local Wwise Authoring PID, so run that service beside Wwise on
Windows or macOS rather than inventing a remote PID or weakening host lifetime
tracking.

## Standard CLI path

Install the official `dccmcp` CLI first. It is the standard installation,
discovery, and enablement path for adapters and skills. The `dcc-mcp-cli`
executable remains the compatibility name for existing setups. Review the
installer before running it:

```bash
curl -fL https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.sh -o install-cli.sh
cat install-cli.sh
sh ./install-cli.sh
dccmcp --version
```

```powershell
Invoke-WebRequest https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.ps1 -OutFile .\install-cli.ps1
Get-Content -Raw .\install-cli.ps1
& .\install-cli.ps1
dccmcp --version
```

Package manager routes are `winget install --id DccMcp.DccMcpCli --exact` on
Windows and `brew tap dcc-mcp/tap && brew install dccmcp` on macOS.

## Agent quick path

### Direct PyPI install

Confirm the PyPI project JSON resolves the intended non-yanked wheel and sdist.
For a direct install of the latest PyPI release, run:

```text
python -m pip install --upgrade dcc-mcp-wwise
```

This command is unpinned and is not the Core-managed installation path.

### Core-managed install

Check the active Core catalog entry and confirm its version, wheel URL and
SHA-256 match the release you intend to install. First review the plan, then
execute it with the same catalog version and interpreter:

```text
dccmcp install --dcc-type wwise --version <catalog-version> --python <python-path> --json
dccmcp install --dcc-type wwise --version <catalog-version> --python <python-path> --execute --json
```

Replace the placeholders with the selected catalog version and target Python
interpreter. Core resolves the catalog again at execution and verifies the
pinned wheel digest. If the intended release is not the catalog entry, do not
run the unpinned PyPI command as a Core-managed install; wait for the matching
catalog entry or choose the direct PyPI path explicitly.

Enable WAAPI in the intended Wwise project. A probe without a PID is deliberately
preflight-only:

```text
dcc-mcp-wwise doctor --json
```

On Windows, independently bind verification and the service to the intended
Wwise process rather than choosing among multiple projects:

```powershell
$wwisePid = (Get-Process Wwise | Where-Object MainWindowTitle -Like '*your-project*').Id
dcc-mcp-wwise verify --json --host-pid $wwisePid --timeout-ms 5000
dcc-mcp-wwise --host-pid $wwisePid
```

On macOS, use the exact Authoring process PID:

```text
wwise_pid="$(pgrep -x Wwise)"
dcc-mcp-wwise verify --json --host-pid "$wwise_pid" --timeout-ms 5000
dcc-mcp-wwise --host-pid "$wwise_pid"
```

## Manual path

1. Install Wwise 2024.1+ with Audiokinetic Launcher on Windows or macOS.
2. Open the intended project and enable **Wwise Authoring API**.
3. Keep the default loopback endpoint when the adapter is local.
4. For a deliberately remote topology, terminate TLS outside Wwise, set
   `DCC_MCP_WWISE_WAAPI_URL` to the resulting `wss://HOST:PORT/waapi` endpoint,
   and add only that hostname to `DCC_MCP_WWISE_WAAPI_ALLOWED_HOSTS`.
5. Run doctor and verify. They make only the typed
   `ak.wwise.core.getInfo` call through the official client; they do not start
   the DCC Buddy server or register the session menu.
6. Resolve the exact Wwise PID and start `dcc-mcp-wwise --host-pid PID`.

Step 6 runs on the Windows or macOS Wwise machine. A Linux verifier stops after
step 5 and must not substitute an unrelated local process for the Wwise PID.

Do not broaden the remote allowlist to unrelated hosts. Plaintext remote
`ws://` is rejected even when a hostname appears in the allowlist.

## Verify

```text
dcc-mcp-wwise doctor --json --host-pid PID --timeout-ms 5000
dcc-mcp-wwise verify --json --host-pid PID --timeout-ms 5000
```

Both verbs validate endpoint syntax and port, loopback/remote allowlist policy,
Python/tool and `waapi-client` SDK floors, Core version, WAAPI enablement, the
live typed runtime response, and the actual Wwise version. The JSON report keeps
these checks separate under `checks.config`, `checks.tool`, `checks.sdk`,
`checks.endpoint`, `checks.host`, and `checks.runtime`; every report includes
`verify.directly_usable` and machine-executable `next_steps` remediation. Their stable exits are:

- `0`: the local loopback typed WAAPI probe passed and `directly_usable` is true;
- `10`: endpoint, allowlist, enablement, Core, Wwise-version, or host-binding
  preflight failed;
- `40`: a WAAPI session connected but the typed runtime call failed or returned
  an unusable response.

Remote WSS success returns exit `10` with `failure_stage: host_binding` and
`directly_usable: false`. Its machine-executable next step starts the PID-bound
adapter over loopback on the Windows or macOS Wwise host; a remote verifier must
not claim adapter readiness from `getInfo` alone.

Loopback success without `--host-pid` also returns exit `10`, with
`failure_type: identity_unavailable`. Exit `0` requires independently observing
the exact PID, executable name, and process start identity both before and after
the bounded typed probe. The WAAPI protocol does not currently attest its own
server PID, so this adapter does not claim that `getInfo` alone proves that
binding; the ecosystem-level contract remains tracked in
`dcc-mcp/dcc-mcp-core#2252`.

Failures contain `failure_stage`, `failure_type`, `failure_reason`, and one machine-executable
`next_steps[].command`. Connection success proves WAAPI is enabled and permits
the configured client; it does not modify the Wwise project.

After starting the adapter, the existing DCC Buddy discovery smoke is:

```text
dccmcp list
dccmcp search --query "Wwise WAAPI ping" --dcc-type wwise
dccmcp load-skill wwise-project --dcc-type wwise
dccmcp describe <returned-tool-slug>
dccmcp call <returned-tool-slug> --json '{}' --wait
```

## Upgrade

Stop the adapter before upgrading. For a direct PyPI install, confirm the
intended wheel and sdist are non-yanked in PyPI project JSON, then upgrade and
re-run doctor:

```text
python -m pip install --upgrade dcc-mcp-wwise
dcc-mcp-wwise doctor --json --host-pid PID
```

For a Core-managed install, review and execute the Core-managed plan above with
the intended catalog version and the same target interpreter, then re-run
doctor. Do not use the unpinned PyPI upgrade command for that path.

Upgrade Wwise separately with Audiokinetic Launcher. The adapter never replaces
or downloads Wwise. Reconfirm the configured endpoint and exact process after a
Wwise upgrade.

## Uninstall

Stop the adapter first with Ctrl+C or SIGTERM. `stop_server()` attempts to
unregister the session-scoped **DCC Buddy** menu and disconnect its WAAPI client.
Cleanup errors are logged and may leave menu commands behind; see troubleshooting.
Then remove the installed wheel:

```text
python -m pip uninstall dcc-mcp-wwise
```

There is no Wwise plug-in, daemon registration, receipt, host payload, or adapter
binary cache to remove. Wwise projects and Audiokinetic Launcher remain owned by
the operator.

## Troubleshooting

- `failure_stage: configuration`: correct the absolute `ws://`/`wss://` URL and
  numeric port, then run the emitted command.
- `failure_stage: endpoint_allowlist`: use loopback, or use remote `wss://` and
  add only the intended hostname to `DCC_MCP_WWISE_WAAPI_ALLOWED_HOSTS`.
- `failure_stage: waapi_enablement`: open the intended Wwise project, enable
  **Wwise Authoring API**, confirm its port/allowed clients, and retry.
- `failure_stage: core`: upgrade Core in the same Python environment after its
  distribution is available.
- `failure_stage: wwise_version`: upgrade Wwise through Audiokinetic Launcher;
  the adapter requires 2024.1+.
- `failure_stage: runtime`: WAAPI connected but rejected or malformed the typed
  `ak.wwise.core.getInfo` call. Inspect Wwise logs and retry without switching
  to raw scripting or UI automation.
- Multiple Wwise processes: pass the PID for the intended project explicitly.
- Session menu remains after an abnormal adapter termination: restart the
  adapter against the same project and stop it normally; startup attempts to
  unregister stale adapter-owned command IDs before registering the current
  session. Check the adapter logs if registration or cleanup fails.
