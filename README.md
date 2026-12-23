<div align="center">

<img src="brand/keratin_social_preview.png" alt="Keratin Social Preview Banner" width="100%" />

# Keratin

### Model Context Protocol bridge connecting Claude and MCP clients to Rhinoceros 3D 7.

By **Aarik Wells · [Form & Noise](https://github.com/FormAndNoise)**

[![Version](https://img.shields.io/badge/version-0.1.4-2E7D32?style=flat-square)](pyproject.toml)
[![Rhino 7](https://img.shields.io/badge/Rhino-7%20(IronPython%202.7)-0B0B0B?style=flat-square)](rhino_script.py)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-D45500.svg?style=flat-square)](LICENSE)

</div>

---

## What It Does

Keratin is a [Model Context Protocol](https://modelcontextprotocol.io) bridge for **Rhino 7**. It lets an MCP client inspect documents, create and edit geometry, manage layers, build jewelry blanks, drive Grasshopper, capture viewports, and execute RhinoScript inside a live Rhino session.

<div align="center">
  <img src="brand/keratin_lockup_dark.png" alt="Keratin Lockup" width="80%" />
</div>

## What Works Today

- **195 registered MCP tools** in `v0.1.4` ([`rhino_mcp/rhino_tools.py`](rhino_mcp/rhino_tools.py)): 43 dedicated scene/geometry/jewelry/Grasshopper/code tools, 126 standalone `rs_*` tools, and 26 category catch-all dispatch tools (`rhinoscript_*`).
- **899 indexed RhinoScriptSyntax functions** across 26 categories in [`rhino_mcp/resources/rhino_script_categories.py`](rhino_mcp/resources/rhino_script_categories.py).
- **Two transport modes**: Stdio MCP server (`keratin`) for desktop/CLI clients and an optional local FastAPI HTTP/WebSocket server (`keratin-web`).
- **Packaged distribution**: Configured for PyPI (`pyproject.toml`) and Rhino's Yak package manager (`yak-package/`).

## How It Was Tested

- **Automated CI checks**: GitHub Actions ([CI workflow](https://github.com/FormAndNoise/Keratin/actions)) runs [`tests/test_keratin_protocol.py`](tests/test_keratin_protocol.py) (`python -m unittest discover -s tests -v`), verifying exact `v0.1.4` tool registration counts (195 MCP tools, 899 indexed RhinoScriptSyntax functions), loopback NDJSON framing, malformed JSON handling, server error propagation, and disconnect/refusal handling. CI also runs `python -m build` and confirms `LICENSE`, `THIRD_PARTY_NOTICES.md`, and `third_party/*/LICENSE` are bundled in both the sdist and wheel.
- **Live Rhino 7 sessions**: Tested interactively against Rhino 7 on Windows using `StartKeratin` over `localhost:9876`, plus connection and error diagnostics via `tools/ops/diagnose_rhino_connection.py` and `tools/ops/log_manager.py`. Rhino IronPython execution itself requires a live Rhino 7 instance and is manually verified rather than run in headless CI.

---

## How it works

keratin has two components that communicate over a local TCP socket:

```
Claude ──MCP──▶ keratin (Python 3.10+)  ──TCP:9876──▶  rhino_script.py (Rhino 7, IronPython 2.7)
```

| Component | Runtime | Role |
|-----------|---------|------|
| `rhino_script.py` | IronPython 2.7 inside Rhino | Listens on `localhost:9876`, executes commands on Rhino's UI thread |
| `keratin` (MCP server) | Python 3.10+ on the host | Exposes tools to Claude via the Model Context Protocol |

---

## Installation

### 1. Rhino-side script (Rhino Package Manager)

In Rhino: **Tools > Package Manager** > search **keratin** > Install > Restart Rhino.

### 2. MCP server (pip)

```bash
pip install keratin
```

### 3. Configure your MCP client

**Claude Desktop** — add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "rhino": {
      "command": "keratin"
    }
  }
}
```

**Claude Code:**

```bash
claude mcp add rhino -- keratin
```

**LM Studio / other MCP clients** — add to your `mcp.json`:

```json
{
  "mcpServers": {
    "rhino": {
      "command": "keratin",
      "args": []
    }
  }
}
```

### 4. Start the listener in Rhino

Type `StartKeratin` in the Rhino command line. To stop: `StopKeratin`.

---

## Tools (`v0.1.4`)

Keratin registers **195 MCP tools** in [`rhino_mcp/rhino_tools.py`](rhino_mcp/rhino_tools.py), backed by an **899-function** Rhino 7 RhinoScriptSyntax index in [`rhino_mcp/resources/rhino_script_categories.py`](rhino_mcp/resources/rhino_script_categories.py). High-frequency functions are registered as standalone tools for direct discovery; the rest are callable through 26 category-level dispatch tools.

### Dedicated tools (43)

| Category | Tools |
|----------|-------|
| **Scene** | `get_document_summary` `get_rhino_scene_info` `get_rhino_layers` `capture_rhino_viewport` |
| **Objects** | `get_objects` `get_object_info` `create_object` `modify_object` `delete_object` `select_objects` `add_rhino_object_metadata` `get_rhino_objects_with_metadata` `get_rhino_selected_objects` `get_selected_objects_info` |
| **Layers** | `create_layer` `delete_layer` `get_or_set_current_layer` |
| **Geometry** | `boolean_union` `boolean_difference` `boolean_intersection` `loft` `extrude_curve` `sweep1` `offset_curve` `pipe` |
| **Curves** | `trim_curve` `join_curves` `curve_domain` `trim_curve_by_fraction` |
| **Jewelry** | `ring_blank` `head_blank` `section_profile` `place_head_on_band` `edge_selector_presets` `safe_boolean_union` `safe_boolean_difference` `loft_sections` |
| **Grasshopper** | `grasshopper_add_components` `grasshopper_get_definition_info` `grasshopper_run_solver` `grasshopper_clear_canvas` `grasshopper_list_available_components` |
| **Code** | `execute_rhino_code` `execute_rhinoscript_python_code` |
| **Discovery** | `list_rhino_commands` `list_rhinoscript_functions` `look_up_RhinoScriptSyntax` |

### Individual RhinoScript tools (126)

High-frequency `rs.*` functions exposed as standalone tools for zero-friction use:

| Area | Examples |
|------|----------|
| **Curve creation** | `rs_AddLine` `rs_AddCircle` `rs_AddArc3Pt` `rs_AddEllipse` `rs_AddInterpCurve` `rs_AddNurbsCurve` `rs_AddRectangle` `rs_AddSpiral` `rs_AddPolyline` `rs_AddBlendCurve` `rs_AddFilletCurve` |
| **Curve query** | `rs_CurveLength` `rs_CurveStartPoint` `rs_CurveEndPoint` `rs_CurveMidPoint` `rs_CurveClosestPoint` `rs_CurveDomain` `rs_CurveArea` `rs_CurveTangent` `rs_IsCurve` `rs_IsCurveClosed` |
| **Curve ops** | `rs_DivideCurve` `rs_EvaluateCurve` `rs_OffsetCurve` `rs_JoinCurves` `rs_ExplodeCurves` `rs_SplitCurve` `rs_RebuildCurve` `rs_ReverseCurve` `rs_CloseCurve` |
| **Surface creation** | `rs_AddSphere` `rs_AddCylinder` `rs_AddCone` `rs_AddBox` `rs_AddTorus` `rs_AddPipe` `rs_AddPlanarSrf` `rs_AddLoftSrf` `rs_AddSweep1` `rs_AddSweep2` `rs_AddRevSrf` `rs_AddEdgeSrf` `rs_AddNetworkSrf` `rs_AddPatch` |
| **Surface ops** | `rs_ExtrudeCurveStraight` `rs_CapPlanarHoles` `rs_FilletSurfaces` `rs_OffsetSurface` `rs_JoinSurfaces` `rs_ExplodePolysurfaces` `rs_DuplicateEdgeCurves` `rs_DuplicateSurfaceBorder` `rs_ExtractIsoCurve` |
| **Surface query** | `rs_SurfaceArea` `rs_SurfaceVolume` `rs_SurfaceNormal` `rs_SurfaceDomain` `rs_EvaluateSurface` `rs_BrepClosestPoint` `rs_IsSurface` `rs_IsPolysurface` `rs_IsPolysurfaceClosed` |
| **Object ops** | `rs_CopyObject` `rs_MoveObject` `rs_RotateObject` `rs_ScaleObject` `rs_MirrorObject` `rs_ObjectLayer` `rs_ObjectName` `rs_ObjectColor` `rs_ObjectType` |
| **Selection** | `rs_AllObjects` `rs_ObjectsByLayer` `rs_ObjectsByType` `rs_ObjectsByName` `rs_SelectedObjects` `rs_UnselectAllObjects` `rs_LastCreatedObjects` |
| **Mesh** | `rs_AddMesh` `rs_MeshBooleanUnion` `rs_MeshBooleanDifference` `rs_JoinMeshes` `rs_MeshToNurb` `rs_IsMesh` |
| **Transform** | `rs_XformScale` `rs_XformTranslation` `rs_TransformObject` |
| **View** | `rs_ZoomExtents` `rs_ZoomSelected` `rs_ViewCamera` `rs_CurrentView` `rs_Redraw` `rs_EnableRedraw` |
| **Misc** | `rs_AddPoint` `rs_AddTextDot` `rs_BoundingBox` `rs_Distance` `rs_Angle` `rs_AddLayer` `rs_SetUserText` `rs_GetUserText` `rs_AddGroup` `rs_PlaneFromNormal` `rs_WorldXYPlane` |

### Category catch-all tools (26)

Any `rs.*` function not listed above is still accessible through its category tool. Call these with a function name and arguments:

`rhinoscript_application` · `rhinoscript_block` · `rhinoscript_curve` · `rhinoscript_dimension` · `rhinoscript_document` · `rhinoscript_geometry` · `rhinoscript_grips` · `rhinoscript_group` · `rhinoscript_hatch` · `rhinoscript_layer` · `rhinoscript_light` · `rhinoscript_line` · `rhinoscript_linetype` · `rhinoscript_material` · `rhinoscript_mesh` · `rhinoscript_object` · `rhinoscript_plane` · `rhinoscript_pointvector` · `rhinoscript_selection` · `rhinoscript_surface` · `rhinoscript_toolbar` · `rhinoscript_transformation` · `rhinoscript_userdata` · `rhinoscript_userinterface` · `rhinoscript_utility` · `rhinoscript_view`

Together with the dedicated and individual `rs_*` tools, these cover all **899 functions** indexed across 26 categories in [`rhino_mcp/resources/rhino_script_categories.py`](rhino_mcp/resources/rhino_script_categories.py) (`v0.1.4`). Arbitrary RhinoScript or RhinoCommon calls outside the index can still be run through `execute_rhino_code` and `execute_rhinoscript_python_code`.

---

## Requirements

- Rhinoceros 3D **7** (IronPython 2.7)
- Python **3.10+** on the host machine
- Claude Desktop or Claude Code as the MCP client

---

## Web server variant

For HTTP / WebSocket access instead of stdio MCP:

```bash
keratin-web --host localhost --port 8000
```

| Endpoint | Description |
|----------|-------------|
| `POST /rhino/command` | Execute a Rhino command (`{"type": "...", "params": {...}}`) |
| `GET /rhino/scene` | Get current scene info |
| `GET /rhino/strategy` | Get the recommended Rhino creation strategy |
| `WS /rhino/ws` | WebSocket for streaming command execution |

CORS is restricted to `localhost` / `127.0.0.1` origins (`http://localhost`, `http://127.0.0.1`, `http://localhost:3000`, `http://localhost:8080`).

---

## Security & Local Access

Keratin executes commands directly inside your running Rhino 7 process with your user account's permissions. Read this before enabling it:

- **What an enabled client can do**: Any client connected to `keratin`, `keratin-web`, or the Rhino TCP listener can modify or delete geometry in the active `.3dm` document and run arbitrary IronPython code inside Rhino via `execute_rhino_code` and `execute_rhinoscript_python_code` (which invoke Python `exec()` in `rhino_script.py`). That includes file I/O and OS operations available to IronPython 2.7.
- **Exposed addresses and ports**:
  - **Rhino TCP listener (`rhino_script.py`)**: Binds to `localhost:9876` with no built-in authentication. Any local process on your machine can send JSON commands to port `9876` while the listener is active.
  - **Optional HTTP/WebSocket server (`keratin-web`)**: Defaults to `localhost:8000` (`--host` / `--port`) with no built-in authentication and localhost-only CORS headers.
- **Recommended precautions**:
  1. **Keep both services loopback-only**: Never bind `keratin-web` to `0.0.0.0` or forward port `9876` / `8000` over a LAN, VPN, or the public internet.
  2. **Enable on demand**: Run `StartKeratin` only when actively using an MCP client, and run `StopKeratin` when finished.
  3. **Work on copies**: Always back up or duplicate important `.3dm` files before letting an AI client edit them.
  4. **Treat untrusted prompts as untrusted code**: Do not paste untrusted prompts, documents, or external instructions into a client connected to Keratin without reviewing tool calls.

---

## Diagnostics

```bash
# Test the Rhino TCP connection
python tools/ops/diagnose_rhino_connection.py

# View recent errors across all logs
python tools/ops/log_manager.py --since-minutes 60 --level ERROR
```

**Log locations:**

| Source | Location |
|--------|----------|
| Rhino listener | `~/AppData/Local/RhinoMCP/logs/` (Windows) or `~/Library/Application Support/RhinoMCP/logs/` (macOS) |
| Server | `./logs/server/` |
| Diagnostics | `./logs/diagnostics/` |

Rhino-side logs auto-rotate at 5 MB.

---

## Building and publishing

**PyPI (MCP server):**

```bash
python -m build
python -m twine upload dist/*
```

**Yak (Rhino Package Manager):**

```bash
cd yak-package
"C:\Program Files\Rhino 7\System\yak.exe" build
"C:\Program Files\Rhino 7\System\yak.exe" push keratin-0.1.4-any-any.yak
```

Requires a McNeel account. Run `yak login` before your first push.

---

## Attribution

keratin builds on:

- [`rhino-mcp`](https://pypi.org/project/reer-rhino-mcp/) by Reer — MIT License
- [`rhinomcp`](https://github.com/jingcheng-chen/rhinomcp) by Jingcheng Chen — Apache License 2.0 at the incorporated revision (incorporated 2026-03-01, matching upstream Apache 2.0 commits `324669f470`–`97386e2fdc`; upstream later relicensed to MIT on 2026-05-16 in commit `c151c7a251`)

See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) and the preserved license texts under `third_party/`.

---

## Role & Development Method

**Aarik Wells · [Form & Noise](https://github.com/FormAndNoise)**

I directed the product design, Rhino 7 workflow requirements, jewelry/CAD tool extensions, packaging, and live Rhino testing for this project. AI systems generated the source code; I do not hand-write the implementation. I test each build inside Rhino 7, log failures, and direct remediation—often using independent cross-model reviews as an extra check, not a guarantee.

## License & Disclaimer

[MIT License](LICENSE) — Copyright (c) 2026 Aarik Wells (Form & Noise). See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) for upstream MIT and Apache-2.0 notices.

Not affiliated with McNeel & Associates. Use at your own risk. Always work on copies of important files.
