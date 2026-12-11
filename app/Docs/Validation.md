# Validation

Run from the repository root with Python 3.11 or newer:

```powershell
.\.venv\Scripts\python scripts/build_native.py --cymcp-source ../CyMCPSDK --build-dir build/native
.\.venv\Scripts\python -m pip install --keyring-provider disabled -e ".[dev]"
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m build --no-isolation
```

Create `.venv` first if needed. On Linux/macOS, replace `.venv\Scripts\` with
`.venv/bin/`. Build the pinned native dependency before running transport tests;
libcurl development files must be available. See [Native communication](NativeCommunication.md).

The automated suite covers schemas, authentication and ownership, concurrent scheduling,
worker cancellation, resource reservations, HTTP/MCP, automatic input staging,
temporary task cleanup, export, shared downloads, configuration and desktop scaffolding.
Inspect wheel and source archive contents; schemas, templates and guides are required.

Optional .NET interoperability: `dotnet build Examples/DotNetClient`, followed by
`python scripts/validate_dotnet.py`. The GitHub workflow defines Windows/Linux/macOS
and Python 3.11/3.12 jobs. A local Windows pass does not certify the other platforms.
Resource-capacity tests use fixtures; they do not establish model inference quality
or GPU capacity for third-party Tools. Those need their own delivery evidence.

## Gateway conformance in Core 0.15.1

Run the Gateway tests against the native library produced with CyMCPSDK 0.8.0
(`721df76c33e49d7d7b05bb55dc388e2b2207184b`):

```text
python -m pytest -q Tests/test_native_gateway.py Tests/test_native_communication.py Tests/test_local_access_profiles.py Tests/test_transports.py
```

Build into a separate directory with `--without-code-mode`, then set
`CYTOOLS_NATIVE_LIBRARY` to that build's packaged library and run the same tests.
The suite exercises the compact catalogue on HTTP MCP, the legacy direct catalogue
on stdio, concurrent requests, one-operation result pagination, document reads on
demand and result ownership. In a Code Mode build it runs parallel JavaScript
chains. With Code Mode compiled out it verifies that the application rejects an
explicit request to enable it. Build with `--insight` to also verify that traces
contain static operation names and omit payloads.

For Android, configure `Native/` with the NDK toolchain, `ANDROID_ABI=arm64-v8a`
and `CYTOOLS_BUILD_GATEWAY_TESTS=ON`. Run `cytools_gateway_test` on the device.
This covers the portable C++ Gateway; desktop transports and the Python runtime
have their own platform requirements.

## Core 0.14.2 — Windows x64, 2026-11-28

The native library and CLI were rebuilt from the pinned CyMCPSDK 0.7.5 commit
`35d2d4fd85982d3d0ba278594e85fa37f325b4f2`, with static libcurl 8.23.0 and
Windows Schannel. `cytools_native_info` reports Core 0.14.2 and communication ABI 1.

The full suite passed: **191 passed in 30.81 seconds**. The optional integration
tests were enabled with `CYTOOLS_TEST_MODELHUB_SERVICE` pointing to the local
CyModelHubService build and `CYTOOLS_TEST_MODELHUB_CPP_CLIENT` pointing to the
built `Examples/ModelHubClient` consumer. Hub tests use isolated temporary data and
synthetic models, including the C++ lookup with Python absent from PATH.

Discovery and MCP execution cover all four access profiles, token rejection,
permission enforcement and fallback to the Tool ID for unadvertisable names.
This run does not establish Linux/macOS validation or third-party model inference.
