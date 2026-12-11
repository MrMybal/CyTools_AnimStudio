# Native communication — CyToolsCore 0.15.1

CyMCPSDK 0.8.0 owns MCP, the structured CLI, JSONL, HTTP and the native communication
SDK. The Python Tool runtime retains handlers, manifests, JSON Schema 2020-12,
jobs, reservations, downloads and task files. Tool engines, model catalogues,
standalone interfaces and generation settings are not replaced.

## Components

- `Native/`: C++20 integration linked to `CyMCP::Core`, `CyMCP::MCP` and `CyMCP::Http`.
- `CyTools::Communication`: embeddable native host and SDK adapter.
- `cytools-native`: native CLI client of an existing service. It needs no Python
  to communicate; a Python Tool service still needs its Python engine/runtime.
- `cytools_communication.dll` / `libcytools_communication.so` / `.dylib`: C ABI 1.
- `transports/cli.py`, `http.py`, `mcp.py`: compatibility bindings only, loaded lazily.
  There is no fallback to the previous Python transport implementation.
- `transports/api.py`: internal dispatch to the existing authenticated runtime
  Principal, not another public network or MCP implementation.

The Python `mcp` package is a conformance-test client only, never a runtime dependency.
Importing the Core does not load the native library, an interface or an AI provider.

## Build and distribute

Use CMake 3.24+, C++20, CyMCPSDK 0.8.0 and libcurl development files. Set
`CURL_ROOT` to a compatible install prefix if CMake cannot locate libcurl.
For a self-contained Windows wheel, use a static x64 libcurl build with Windows
Schannel for TLS and retain the libcurl notice.

```powershell
python scripts/build_native.py --cymcp-source ../CyMCPSDK
python -m build --no-isolation
```

An installed CyMCPSDK can be selected with `--prefix PATH_TO_INSTALL` instead.
The build uses a committed snapshot of the local CyMCPSDK checkout. If that folder
is unavailable, it can fetch the exact pinned source from the SDK GitHub repository. The platform wheel includes the library,
native executable and full licences; a wheel without the native library is refused.
Compile separately per OS/architecture. Windows requires the matching Microsoft
Visual C++ runtime. Linux/macOS validation must run separately.

For a native application, install the CMake build and link:

```cmake
find_package(CyToolsCommunication 0.15 CONFIG REQUIRED)
target_link_libraries(my_tool PRIVATE CyTools::Communication)
```

Include `<cytools/communication.hpp>` and provide a trusted `HostCallback`, or use
CyMCPSDK's Registry directly for a fully native application's operations. Native
C++ consumers require a compatible compiler ABI; the C ABI serves Python bindings.
The private host callback is never exposed as an AI-callable endpoint.

## Existing Tools and clients

Install the **platform wheel** in the Tool's private environment. Existing
`run_cli(create_runtime)` entry points, operation names, request envelopes and
`--connect URL mcp` remain available. Both local and shared-service communication
run through CyMCPSDK. No Tool runtime is copied or replaced.

`cytools new` remains an authoring command, not an AI communication transport.
New scaffolds require Core 0.15.1. Their standalone interface and engines retain
their own Python dependencies. This change does not claim a full C++ Tool runtime.

CLI `invoke` now owns a **temporary task**, like AI/MCP sessions. Returned JSON
preserves the business value snapshot; `artifactsDeleted` describes its internal
files after cleanup. To retain generated files, export before the task finishes:

```powershell
cytool-test invoke generate_file --params-file params.json --export-dir C:/Exports
```

`--export-dir` requires an absolute destination outside the runtime and returns the
ExportJob bundle (`jobId`, `directory`, durable `outputs`) on stdout. Without it,
temporary paths must not be consumed after the process exits. In SDK/MCP workflows,
use ExportJob / `cy_export_job` before FinishTask / `cy_finish_task`. Standalone
UI sessions remain explicitly `temporary=False`. Mutations are never auto-retried.

MCP retains the full `$ref`/`pattern` schemas, asynchronous job envelope and controls.
Direct catalogue mode preserves the legacy tool names and result presentation.
`cy_share_job` additionally exposes the existing sharing operation. Authenticated
HTTP keeps `POST /v1`; native SDK `describe`/`invoke` requests expose the same
registered operation catalogue. MCP stdio and native MCP HTTP (`/mcp`) are provided. The shared HTTP host applies
the selected access profile; see [LocalAccess.md](LocalAccess.md).

The HTTP server exposes `GET /.well-known/cymcp` through CyMCPSDK's
`LocalMcpEndpoint`. Its name comes from the Tool descriptor and its version is
the version reported by MCP initialization. The announcement reports the token
policy of `/mcp` and is readable without credentials. CyMCPHub enumerates ports
and uses `probe_local_mcp` to identify the announced servers.

## On-demand MCP

Local stdio and HTTP MCP expose five discovery tools and `cy_tools_execute` when
Code Mode is available and enabled. Call
`cy_tools_search({view:"categories"})` for names and counts, or use
`{category:"operations",query:"echo"}` for summaries. Load the complete schema
with `cy_tools_describe({name:"operations.echo"})`. Follow `nextCursor`
with the original filters. Registered business operations use `operations.`.
Controls use `tool.`, `jobs.`, `tasks.`, `artifacts.`, `runtime.` and
`models.`. Long IDs have bounded aliases whose descriptions retain the full
portable ID. Portable `/v1` methods are unchanged.

For legacy MCP clients that call `op_*` or `cy_get_job` directly, pass
`--mcp-catalog direct` to `serve` or `mcp`, or set
`gateway={"mode":"direct"}` on the Python host. Native SDK `describe` and
`invoke` retain the direct catalogue by default. To use the compact native SDK
catalogue over `/v1`, set `"catalogue":"gateway"` on its request.

```json
{"method":"invoke","catalogue":"gateway","name":"cy_tools_call","arguments":{"name":"tool.describe","grep":{"text":"schema","ignore_case":true,"limit":5,"context_lines":1}}}
```

Grep runs inside CyMCPSDK. Follow `resource.uri` and `nextCursor` with
`cy_resources_grep` and the same filter. The full result belongs to the calling
principal and expires under bounded SDK retention. A result filter error can
occur after the operation has completed. Consult the job state before deciding
whether to issue another call.

### Optional Code Mode

Source builds include `CYMCP_BUILD_CODE_MODE=ON` by default. Pass
`--without-code-mode` to `scripts/build_native.py` to omit the interpreter.
The deferred catalogue enables `cy_tools_execute` automatically when the host
includes the interpreter. Use `--no-code-mode` or `gateway={"codeMode": False}`
to disable it. `--code-mode` explicitly requires the module. JavaScript runs in
the application process under the host's policies and schema validation, with
asynchronous jobs owned by the caller.

```js
const tool = await tools.call("tool.describe");
const job = await tools.call("operations.echo", {parameters: {text: input}});
return {toolId: tool.result.id, jobId: job.result.jobId};
```

For an external CLI, connect its native MCP client to the application's `/mcp`
endpoint or launch the Tool via stdio `mcp`.
`--connect URL mcp` retains the legacy stdio bridge for a remote portable
`/v1` service. Dynamic tool attachment is outside this CLI.

### Optional documentation and tracing

The deferred catalogue ships with the public Core agent guide and documentation
index links. Find them with `cy_tools_search({view:"documentation"})`. Supply an
application-specific JSON array with `--documentation-index FILE`, or pass it as
`gateway={"documentation": links}`. An empty array disables the index. A link requires `id`, `title`
and `uri`. Optional fields include `kind` (`ai` or `app`), `format`,
`mimeType`, `description`, `language` and `version`. Preserve the route in
a CyDoc `file:` URI or supply an HTTPS, Markdown, HTML, PDF or OpenAPI link.
Filter the index using `cy_tools_search({view:"documentation", kind:"ai"})`.

Register text explicitly using `documentation_resources={"app://docs/ai": absolute_guide_path}`
on the Python host and the same URI in the index. It records the file size at
registration and takes a bounded UTF-8 snapshot on first read. Clients use
`cy_resources_read` for entries marked `readable:true`. A link gives metadata
only. Native hosts can pass `cymcp::Resource` callbacks to
`Communication::configure_gateway`.

Build with `--insight` or `-DCYMCP_ENABLE_INSIGHT=ON` to link shared
CyInsightLib 0.1.1. Set `CYTOOLS_TRACE_FILE` for a CLI capture or hold a
`TraceSession` from `cytools_core.communication` around programmatic hosts.
A native application can manage the same session through CyInsightLib or
`cytools_trace_start` / `cytools_trace_stop`. Close all hosts before stopping
the session. Scopes have static names. Arguments, scripts, document links and
result content stay out of captures.

On Android, use the CMake target `CyTools::Gateway` and
`<cytools/gateway.hpp>` with NDK 26+. `CYTOOLS_BUILD_GATEWAY_TESTS` builds the
portable integration test. The desktop Python runtime, transport host and
ModelHub client require separate Android integration.

## Identity and ownership

The token-requiring profiles derive identity from the Bearer credential. Free and
Local controlled use the trusted loopback transport principal. Its
trusted callback maps to a runtime Principal; business `clientId` or `principal`
fields cannot choose the identity. Stdio connections and legacy HTTP sessions own
separate task sets. Stateless HTTP calls share a task scope for their transport
principal; finish tasks explicitly as described in [LocalAccess.md](LocalAccess.md).
Stdio disconnect requests cleanup through the existing runtime; files and
reservations remain owned until handlers/workers actually stop.

CyMCPSDK's default schema profile stays fail-closed. This integration explicitly
supplies a checked Draft 2020-12 validator, preserving full Tool schemas without
stripping constraints. Only local schema references are allowed. HTTP is loopback
only, defaults to Free, rejects browser Origins and bounds request bodies to 1 MiB. stdout is reserved
for structured results and protocols; diagnostics use stderr.

Keep callbacks and native workers alive until requests finish. Close the native
host before its owned runtime. Do not destroy a host during an active embedding call.

## Validation

```powershell
python -m pytest -q
python -m build --no-isolation
```

Conformance covers a real MCP client, two identities, advanced schemas, cancellation,
disconnect cleanup, UTF-8/BOM inputs, durable exports and the executable with Python
absent from PATH. Provider authentication, inference and model quality are not
established by these transport tests.

## Licences and sources

Retain root `LICENCES/` and the notices packaged with the native library.

- Core (MIT): https://github.com/MrMybal/CyToolsCore
- Communication (MIT): https://github.com/MrMybal/CyMCPSDK

Models, providers and Tool applications retain their own terms. No model is bundled.


## Native host callback (ABI 1)

Each callback accepts a private JSON object and returns `{result: value}` or
`{error: {code, message, ...}}`. The adapter supplies the authenticated identity.
Never expose these envelopes as untrusted business arguments.

| Private method | Host responsibility |
| --- | --- |
| `$bootstrap` | Start/reuse the Tool runtime from `params.dataDir`; return an opaque `principal` and the configured `accessProfile` (default Free). |
| `$authenticate` | Authenticate transport `token`; return an opaque principal. |
| `$request` | Dispatch portable `request` using the separately supplied authenticated `principal`. |
| `$schemas` | Return `requests` (method to parameter schema) and `job` from portable Core schemas. |
| `$check_schema` | Check the full schema declaration and reject nonlocal references. |
| `$validate` | Validate `value` against the complete `schema`; no defaults at this boundary. |
| `$create_client` | CLI bootstrap/admin creation only; return a runtime-issued credential. |
| `$set_access_profile` | Persist the trusted host's explicit profile choice; never callable through the public endpoint. |
| `$http_access` | Activate the chosen access profile for this HTTP host only; leave CLI clients and stored credential permissions unchanged. |
| `$local_access` | Return a host-issued principal for the selected tokenless loopback profile; Free receives the registered-operation scope. |
| `$authorize` | Apply the controlled host's declared operation permissions to the separately supplied transport principal. |
| `$read_document` | Read a resource registered by the host for the indexed URI, on request. |

`cytools_communication_create_owned` accepts a result release callback for hosts
that allocate callback buffers dynamically. The existing constructor keeps its
original buffer lifetime contract.

The standalone native MCP bridge fetches contracts and delegates full validation
to the authenticated service. `cytools.host` management requests allow only schema
discovery and validation of already registered schemas. They cannot bootstrap,
authenticate another identity, or evaluate arbitrary client-supplied schemas.
Generations are never used as validation probes.

[Examples/NativeClient](../Examples/NativeClient/README.md) contains real installed
C++ and plain-C consumers. Install the CMake build and build these examples. Free
accepts the actual service URL alone; use `CYTOOLS_TOKEN` for token-only/protected
services.


## Reproduce the dependency source snapshot

`Native/dependency.json` pins CyMCPSDK commit
`721df76c33e49d7d7b05bb55dc388e2b2207184b`, including the HTTP idle timeout fix
under parallel load.
`scripts/build_native.py` uses the local Git objects to extract a committed source
snapshot without altering concurrent SDK work. `--cymcp-revision` may select a
compatible committed descendant. `cytools_native_info` reports `cymcpRevision`.
The older 0.7.1 host patch remains historical reference and must not be applied
on top of this revision. No GitHub workflow is needed for the local build.


Full portable operation IDs remain accepted. If adding the MCP `op_` prefix would
exceed the native tool-name bound, discovery supplies a stable bounded alias and
the description retains the original ID. `cy_submit_job` always accepts the exact
portable operationId, including 128-character IDs, with the same task envelope.
Existing valid `op_` names are unchanged.


## Effective AI capability discovery (0.11.0)

Before starting the runtime, call `cytools_core.communication.register_operations(runtime)`.
The read-only `ai_communication_status` operation reports the actually loaded native
Core/CyMCPSDK versions, lifecycle rules and, with `includeOperations: true`, the
complete effective operation schemas, permissions and resources. It does not start
a server, call a provider or grant permissions. The scaffold includes this registration.
MCP catalogues are paginated: follow `nextCursor` to inspect every operation.


## Free, controlled and protected access

See [LocalAccess.md](LocalAccess.md). Configure `LocalAccessProfile::free` by default;
only the HTTP host grants its registered-operation scope. CLI and embedded client
permissions are unchanged. Profiles are persisted in the runtime data directory.


## Optional model-hub client (0.13.0)

`cytools::ModelHub` and the `cytools_modelhub_*` C ABI functions use the bundled MIT
CyModelHub client. This does not change the CyMCPSDK transport pin, Free/Protected profiles
or the Tool runtime. The client is compiled into the native library; its GPL service
remains external. Rebuild for the new symbols. See [ModelHub.md](ModelHub.md).
