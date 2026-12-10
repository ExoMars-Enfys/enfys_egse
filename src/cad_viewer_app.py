from __future__ import annotations

import argparse
import json
import logging
import socket
import threading
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from nicegui import app, ui
from nicegui.elements.scene import SceneCamera

from widget_modules.motor_stage_widget import create_motor_stage_indicator, motor_stage_fraction

_RSRC_DIR = Path(__file__).resolve().parents[1] / "rsrc"
_CAD_MODEL = _RSRC_DIR / "cad" / "enfys_ob.glb"
# GLB stage local +Z is world +X. The exported carriage pose is at the outer stop.
_CAD_OUTER_CARRIAGE_X_M = 0.029176
_CAD_FAR_SWITCH_X_M = 0.0568
_CAD_CARRIAGE_HALF_LENGTH_X_M = 0.0075
_CAD_BASE_CARRIAGE_X_M = _CAD_FAR_SWITCH_X_M - _CAD_CARRIAGE_HALF_LENGTH_X_M
_CAD_VIEW_CENTER_X_M = 0.042
_CAD_VIEW_CENTER_Y_M = 0.044
_CAD_VIEW_CENTER_Z_M = 0.04
_CAD_MODEL_CENTER_X_M = 0.0355
_CAD_FILL_LIGHT_Z_M = -0.25
_CAD_FOV_VISUAL_SCALE = 0.08
_CAD_OPTICAL_BLUE_COLOR = 0x4596FF
_CAD_FOV_LIGHT_COLOR = 0xFFF176
_logger = logging.getLogger("cad_viewer")
_snapshot_lock = threading.Lock()
_receiver_stop = threading.Event()
_latest_snapshot: dict[str, Any] | None = None
app.add_static_files("/rsrc", str(_RSRC_DIR))


@app.get("/health")
def health() -> dict[str, str | bool]:
    return {"service": "enfys-cad-viewer", "embedded_view": True}


def _receive_snapshots(receiver: socket.socket) -> None:
    global _latest_snapshot
    receiver.settimeout(0.5)
    while not _receiver_stop.is_set():
        try:
            data, _address = receiver.recvfrom(8192)
        except socket.timeout:
            continue
        except OSError:
            if not _receiver_stop.is_set():
                _logger.exception("CAD preview telemetry receiver stopped unexpectedly")
            return
        try:
            snapshot = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            _logger.warning("Discarded malformed telemetry snapshot for CAD preview")
            continue
        if not isinstance(snapshot, dict):
            _logger.warning("Discarded telemetry snapshot with an invalid shape")
            continue
        with _snapshot_lock:
            if isinstance(snapshot.get("systems"), dict):
                _latest_snapshot = snapshot
            elif "alert_until" in snapshot or "mms_triggered" in snapshot:
                _latest_snapshot = {**(_latest_snapshot or {"systems": {}}), **snapshot}
            else:
                _logger.warning("Discarded telemetry snapshot with an invalid shape")


def _start_snapshot_receiver(port: int) -> None:
    receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    receiver.bind(("127.0.0.1", port))
    _receiver_stop.clear()
    threading.Thread(target=_receive_snapshots, args=(receiver,), daemon=True).start()

    def stop_receiver() -> None:
        _receiver_stop.set()
        receiver.close()

    app.on_shutdown(stop_receiver)


def _read_latest_snapshot() -> dict[str, Any] | None:
    with _snapshot_lock:
        return _latest_snapshot


def _cad_scene_setup_script(
    scene_id: str, model_id: str, status_label_ids: dict[str, str], alert_icon_id: str
) -> str:
    scene_id_json = json.dumps(scene_id)
    model_id_json = json.dumps(model_id)
    status_label_ids_json = json.dumps(status_label_ids)
    alert_icon_id_json = json.dumps(alert_icon_id)
    base_carriage_x_json = json.dumps(_CAD_BASE_CARRIAGE_X_M)
    outer_carriage_x_json = json.dumps(_CAD_OUTER_CARRIAGE_X_M)
    view_center_x_json = json.dumps(_CAD_VIEW_CENTER_X_M)
    view_center_y_json = json.dumps(_CAD_VIEW_CENTER_Y_M)
    view_center_z_json = json.dumps(_CAD_VIEW_CENTER_Z_M)
    fill_light_z_json = json.dumps(_CAD_FILL_LIGHT_Z_M)
    fov_visual_scale_json = json.dumps(_CAD_FOV_VISUAL_SCALE)
    optical_blue_color_json = json.dumps(_CAD_OPTICAL_BLUE_COLOR)
    fov_light_color_json = json.dumps(_CAD_FOV_LIGHT_COLOR)
    return f"""
(() => {{
  const initializeScene = async (attempt = 0) => {{
    const scene = window["scene_" + {scene_id_json}];
    const statusLabelIds = {status_label_ids_json};
    const alertIcon = document.getElementById({alert_icon_id_json});
    if (!scene) {{
      if (attempt < 300) setTimeout(() => initializeScene(attempt + 1), 100);
      else console.error("Timed out waiting for the Enfys CAD scene to initialize");
      return;
    }}

    const {{ THREE }} = (await import("nicegui-scene")).default;
    let latestSnapshot = null;
    let modelComponents = null;
    let statusLabels = null;
    let alertTimeout = null;

    const updateAlertIcon = () => {{
      if (alertTimeout !== null) clearTimeout(alertTimeout);
      alertTimeout = null;
      if (!alertIcon) return;
      const now = Date.now() / 1000;
      const alertUntil = Number(latestSnapshot && latestSnapshot.alert_until);
      const flashActive = Number.isFinite(alertUntil) && alertUntil > now;
      const mmsActive = Boolean(latestSnapshot && latestSnapshot.mms_triggered === true);
      alertIcon.style.display = flashActive || mmsActive ? "block" : "none";
      if (flashActive && !mmsActive) {{
        alertTimeout = setTimeout(updateAlertIcon, Math.max(50, (alertUntil - now) * 1000 + 25));
      }}
    }};

    const stateColors = {{
      normal: 0x2ecc71,
      warning: 0xfb8c00,
      alarm: 0xe53935,
      unknown: 0x9e9e9e,
    }};
    const baseCarriageX = {base_carriage_x_json};
    const outerCarriageX = {outer_carriage_x_json};
    const opticalBlueColor = {optical_blue_color_json};
    const fovLightColor = {fov_light_color_json};
    const hiddenOpticalPattern = /^125620_3D/i;
    const componentFor = (mesh) => {{
      const names = [];
      for (let node = mesh; node; node = node.parent) names.push(node.name || "");
      const name = names.join(" ");
      if (/ENFYS[_ ]FOV/i.test(name)) return "fov";
      if (/ENFYS_DIGITAL_BOARD_V(?:11|12)/i.test(name)) return "digital";
      if (/Detector_Board_V17|Detector_Satellite_Board_V8/i.test(name)) return "detector";
      if (/Mechanism_Board_Microswitch_Version_V13/i.test(name)) return "mechanism";
      if (/Stepper[-_]Motor[-_]Faulhaber|CARRIAGE[_ ]TO[_ ]LEAD[_ ]NUT_V4/i.test(name)) return "motor";
      return null;
    }};

  const setStatusLabel = (key, state) => {{
    const label = statusLabels[key];
    if (!label) return;
    label.element.textContent = Number.isFinite(state.temperature_c)
      ? `${{state.temperature_c.toFixed(1)}} °C`
      : "-- °C";
  }};

  const componentLabelPosition = (key, meshes) => {{
    const min = [Infinity, Infinity, Infinity];
    const max = [-Infinity, -Infinity, -Infinity];
    const labelOffsets = {{
      digital: [-0.028, -0.02],
      detector: [0, -0.011],
      mechanism: [0.028, -0.02],
      motor: [-0.028, 0.02],
    }};
    const isDetectorMainBoard = (mesh) => {{
      for (let node = mesh; node; node = node.parent) {{
        if (/Detector_Board_V17/i.test(node.name || "")) return true;
      }}
      return false;
    }};
    for (const mesh of key === "detector" ? meshes.filter(isDetectorMainBoard) : meshes) {{
      const geometry = mesh.geometry;
      if (!geometry.boundingBox) geometry.computeBoundingBox();
      const bounds = geometry.boundingBox;
      const matrix = mesh.matrixWorld.elements;
      for (let corner = 0; corner < 8; corner++) {{
        const x = corner & 1 ? bounds.max.x : bounds.min.x;
        const y = corner & 2 ? bounds.max.y : bounds.min.y;
        const z = corner & 4 ? bounds.max.z : bounds.min.z;
        const point = [
          matrix[0] * x + matrix[4] * y + matrix[8] * z + matrix[12],
          matrix[1] * x + matrix[5] * y + matrix[9] * z + matrix[13],
          matrix[2] * x + matrix[6] * y + matrix[10] * z + matrix[14],
        ];
        for (let axis = 0; axis < 3; axis++) {{
          min[axis] = Math.min(min[axis], point[axis]);
          max[axis] = Math.max(max[axis], point[axis]);
        }}
      }}
    }}
    const offset = labelOffsets[key];
    return [
      (min[0] + max[0]) / 2 + offset[0],
      (min[1] + max[1]) / 2 + offset[1],
      min[2] - 0.001,
    ];
  }};

  const createBoardOutline = (mesh, key) => {{
    const geometry = new THREE.EdgesGeometry(mesh.geometry);
    const positions = geometry.getAttribute("position");
    const vertices = new Map();
    const edges = [];
    const vertexKey = (point) => point.toArray().map((value) => Math.round(value * 1e6)).join(",");
    for (let index = 0; index < positions.count; index += 2) {{
      const start = new THREE.Vector3().fromBufferAttribute(positions, index);
      const end = new THREE.Vector3().fromBufferAttribute(positions, index + 1);
      const edge = {{ start, end }};
      edges.push(edge);
      for (const point of [start, end]) {{
        const vertex = vertexKey(point);
        if (!vertices.has(vertex)) vertices.set(vertex, []);
        vertices.get(vertex).push(edge);
      }}
    }}
    geometry.dispose();

    const visited = new Set();
    let outerEdges = [];
    let largestArea = 0;
    for (const edge of edges) {{
      if (visited.has(edge)) continue;
      const pending = [edge];
      const connected = [];
      const bounds = new THREE.Box3();
      visited.add(edge);
      while (pending.length) {{
        const current = pending.pop();
        connected.push(current);
        for (const point of [current.start, current.end]) {{
          bounds.expandByPoint(point);
          for (const next of vertices.get(vertexKey(point))) {{
            if (!visited.has(next)) {{
              visited.add(next);
              pending.push(next);
            }}
          }}
        }}
      }}
      const area = (bounds.max.x - bounds.min.x) * (bounds.max.y - bounds.min.y);
      if (area > largestArea) {{
        largestArea = area;
        outerEdges = connected;
      }}
    }}
    if (!outerEdges.length) {{
      console.error("Could not find PCB perimeter for Enfys CAD board", key, mesh.name);
      return null;
    }}

    const material = new THREE.MeshBasicMaterial({{
      color: stateColors.normal,
      depthTest: false,
      depthWrite: false,
      toneMapped: false,
    }});
    const outline = new THREE.Group();
    const cylinder = new THREE.CylinderGeometry(0.0003, 0.0003, 1, 6);
    const yAxis = new THREE.Vector3(0, 1, 0);
    const bounds = mesh.geometry.boundingBox;
    const center = bounds.getCenter(new THREE.Vector3());
    // The digital and mechanism boards overlap in this view; separate their outlines.
    const margin = key === "digital" ? 0.0007 : key === "mechanism" ? -0.0007 : 0;
    const scaleX = 1 + (2 * margin) / (bounds.max.x - bounds.min.x);
    const scaleY = 1 + (2 * margin) / (bounds.max.y - bounds.min.y);
    for (const edge of outerEdges) {{
      const start = edge.start.clone();
      const end = edge.end.clone();
      for (const point of [start, end]) {{
        point.x = center.x + (point.x - center.x) * scaleX;
        point.y = center.y + (point.y - center.y) * scaleY;
      }}
      const direction = new THREE.Vector3().subVectors(end, start);
      const segment = new THREE.Mesh(cylinder, material);
      segment.position.copy(start).add(end).multiplyScalar(0.5);
      segment.quaternion.setFromUnitVectors(yAxis, direction.clone().normalize());
      segment.scale.y = direction.length();
      segment.renderOrder = 100;
      outline.add(segment);
    }}
    outline.visible = false;
    mesh.add(outline);
    return {{ outline, material }};
  }};

  const updateModel = () => {{
    if (!modelComponents) return;
    const systems = (latestSnapshot && latestSnapshot.systems) || {{}};
    for (const key of ["digital", "detector", "mechanism", "motor"]) {{
      const state = systems[key] || {{}};
      setStatusLabel(key, state);
      const fdir = stateColors[state.fdir_state] === undefined ? "unknown" : state.fdir_state;
      const powered = state.powered === true;
      const color = powered && (fdir === "unknown" || fdir === "normal")
        ? stateColors.normal
        : stateColors[fdir];
      const intensity = powered ? 0.4 : fdir === "alarm" ? 1.15 : fdir === "warning" ? 0.8 : 0;
      if (key !== "motor") {{
        for (const board of modelComponents.boardOutlines[key]) {{
          board.outline.visible = intensity > 0;
          board.material.color.setHex(color);
        }}
        continue;
      }}
      for (const material of modelComponents.materials[key]) {{
        if (!material.emissive) continue;
        material.emissive.copy(material.userData.cadBaseEmissive);
        material.emissiveIntensity = material.userData.cadBaseIntensity;
        if (intensity > 0) {{
          material.emissive.setHex(color);
          material.emissiveIntensity = intensity;
        }}
      }}
    }}
    for (const mesh of modelComponents.fov) {{
      const acquiring = latestSnapshot && latestSnapshot.acquiring === true;
      mesh.visible = Boolean(acquiring);
    }}
    for (const material of modelComponents.materials.fov) {{
      if (material.color && material.userData.cadBaseColor) {{
        material.color.copy(material.userData.cadBaseColor);
      }}
      if (material.emissive) {{
        material.emissive.copy(material.userData.cadBaseEmissive);
        material.emissiveIntensity = material.userData.cadBaseIntensity;
      }}
      if (latestSnapshot && latestSnapshot.acquiring === true) {{
        if (material.color) material.color.setHex(fovLightColor);
        if (material.emissive) {{
          material.emissive.setHex(fovLightColor);
          material.emissiveIntensity = 2.5;
        }}
      }}
    }}
    const fraction = latestSnapshot && latestSnapshot.motor_fraction;
    const stageFraction = Number.isFinite(fraction) ? Math.min(1, Math.max(0, fraction)) : 0;
    const targetWorldX = outerCarriageX + stageFraction * (baseCarriageX - outerCarriageX);
    const carriageOffsetX = targetWorldX - outerCarriageX;
    for (const part of modelComponents.movingParts) {{
      const axis = part.userData.cadMotionAxis;
      part.position[axis] = part.userData.cadBasePosition + carriageOffsetX;
    }}
    if (statusLabels.motor) {{
      statusLabels.motor.position.x = statusLabels.motor.userData.cadBasePositionX + carriageOffsetX;
    }}
  }};

  window.enfysCadApplySnapshot = (snapshot) => {{
    latestSnapshot = snapshot;
    updateAlertIcon();
    updateModel();
  }};

  const initializeModel = (attempt = 0) => {{
    const model = scene.getObjectByProperty("object_id", {model_id_json});
    if (!model || model.children.length === 0) {{
      if (attempt < 300) setTimeout(() => initializeModel(attempt + 1), 100);
      else console.error("Timed out waiting for the Enfys OB GLB to load");
      return;
    }}

    let fillLight = null;
    scene.traverse((object) => {{
      if (object.isSpotLight) fillLight = object;
    }});
    if (fillLight) {{
      fillLight.position.set({view_center_x_json}, {view_center_y_json}, {fill_light_z_json});
      fillLight.target.position.set(
        {view_center_x_json}, {view_center_y_json}, {view_center_z_json}
      );
      scene.add(fillLight.target);
    }}

    model.scale.set(1, 1, 1);
    model.position.x = {view_center_x_json} - {json.dumps(_CAD_MODEL_CENTER_X_M)};
    const fovGroup = model.getObjectByName("ENFYS_FOV2");
    if (fovGroup) fovGroup.scale.z = {fov_visual_scale_json};
    model.updateMatrixWorld(true, true);
    modelComponents = {{
      digital: [],
      detector: [],
      mechanism: [],
      motor: [],
      fov: [],
      movingParts: [],
      boardFaces: {{ digital: [], detector: [], mechanism: [] }},
      boardOutlines: {{ digital: [], detector: [], mechanism: [] }},
      materials: Object.fromEntries(
        ["digital", "detector", "mechanism", "motor", "fov"].map((key) => [key, new Set()])
      ),
    }};
    statusLabels = Object.fromEntries(
      Object.entries(statusLabelIds).map(([key, id]) => [
        key,
        scene.getObjectByProperty("object_id", id),
      ])
    );
    const materialCache = Object.fromEntries(
      ["digital", "detector", "mechanism", "motor", "fov"].map((key) => [key, new Map()])
    );
    model.updateWorldMatrix(true, true);
    model.traverse((object) => {{
      if (/^ENFYS_TOP_PANEL_IV/i.test(object.name)) object.visible = false;
      if (
        (object.isGroup || object.type === "Object3D") &&
        /^(CARRIAGE[ _]+TO[ _]+LEAD[ _]+NUT[ _]+V4(?:\.?1)?(?:_\d+)?|LEAD[ _]+SCREW[ _]+NUT(?:\.?1)?(?:_\d+)?|SWITCH[ _]+TRICKER[ _]+BASE[ _]+HIGH(?:\.?1)?(?:_\d+)?|ENFYS_OB_LVF_ASSY\d*)$/i
          .test(object.name)
      ) {{
        object.userData.cadMotionAxis = /^ENFYS_OB_LVF_ASSY/i.test(object.name) ? "x" : "z";
        object.userData.cadBasePosition = object.position[object.userData.cadMotionAxis];
        modelComponents.movingParts.push(object);
      }}
      if (hiddenOpticalPattern.test(object.name)) {{
        object.visible = false;
        return;
      }}
      if (!object.isMesh) return;
      const originalMaterials = Array.isArray(object.material) ? object.material : [object.material];
      if (originalMaterials.some((material) => (
        material.color && material.color.getHex() === opticalBlueColor
      ))) {{
        object.visible = false;
        return;
      }}
      const component = componentFor(object);
      if (!component) return;
      object.object_id = component;
      if (
        (component === "digital" && /^ENFYS_DIGITAL_BOARD_V12/i.test(object.name)) ||
        (component === "detector" && /^Detector_Board_V17/i.test(object.name)) ||
        (component === "mechanism" && /^Mechanism_Board_Microswitch_Version_V13/i.test(object.name))
      ) {{
        if (originalMaterials.some((material) => material.name === "mat_26")) {{
          if (!object.geometry.boundingBox) object.geometry.computeBoundingBox();
          const bounds = object.geometry.boundingBox;
          const area = (bounds.max.x - bounds.min.x) * (bounds.max.y - bounds.min.y);
          if (area > 0.002 && bounds.max.z - bounds.min.z < 1e-6) {{
            if (component === "detector" || bounds.max.z > 0.001) {{
              modelComponents.boardFaces[component].push(object);
            }}
          }}
        }}
      }}
      const materials = originalMaterials.map((original) => {{
        let material = materialCache[component].get(original);
        if (!material) {{
          material = original.clone();
          material.userData.cadBaseColor = material.color ? material.color.clone() : null;
          material.userData.cadBaseEmissive = material.emissive ? material.emissive.clone() : null;
          material.userData.cadBaseIntensity = material.emissiveIntensity;
          materialCache[component].set(original, material);
        }}
        modelComponents.materials[component].add(material);
        return material;
      }});
      object.material = Array.isArray(object.material) ? materials : materials[0];
      modelComponents[component].push(object);
    }});

    for (const [key, faces] of Object.entries(modelComponents.boardFaces)) {{
      for (const face of faces) {{
        const outline = createBoardOutline(face, key);
        if (outline) modelComponents.boardOutlines[key].push(outline);
      }}
      if (!modelComponents.boardOutlines[key].length) {{
        console.error("Could not find a PCB face for Enfys CAD board", key);
      }}
    }}

    model.updateWorldMatrix(true, true);
    for (const [key, label] of Object.entries(statusLabels)) {{
      if (!label) {{
        console.error("Could not find Enfys CAD status label", key);
        continue;
      }}
      const position = componentLabelPosition(key, modelComponents[key]);
      label.position.set(...position);
      label.userData.cadBasePositionX = position[0];
      label.visible = true;
    }}
    window.enfysCadModelSummary = Object.fromEntries(
      ["digital", "detector", "mechanism", "motor", "fov"]
        .map((key) => [key, modelComponents[key].length])
    );
    if (Object.values(window.enfysCadModelSummary).some((count) => count === 0)) {{
      console.error("One or more Enfys CAD component names were not found", window.enfysCadModelSummary);
    }}
    window.enfysCadMotionPartCount = modelComponents.movingParts.length;
    if (window.enfysCadMotionPartCount !== 7) {{
      console.error(
        "Expected both CAD carriage, nut, switch-trigger, and LVF filter groups",
        window.enfysCadMotionPartCount
      );
    }}
    updateModel();
  }};
    initializeModel();
  }};
  initializeScene();
}})();
"""


def _build_viewer_page(*, embedded: bool) -> None:
    ui.add_head_html('<link rel="stylesheet" href="/rsrc/guimasterconfig.css">', shared=True)
    ui.add_head_html(
        """
        <style>
        .cad-viewport { background: radial-gradient(ellipse at center, #424a56, #16191d); position:relative; }
        .cad-alert-indicator {
          display:none; position:absolute; top:14px; right:18px; z-index:20;
          color:#ffb300; font-size:44px; filter:drop-shadow(0 0 8px #f44336);
          animation:cad-alert-flash 0.8s steps(2, start) infinite; pointer-events:none;
        }
        @keyframes cad-alert-flash { to { opacity:0.15; transform:scale(0.88); } }
        </style>
        """,
        shared=True,
    )
    if embedded:
        ui.add_head_html(
            """
            <style>
            html, body, #q-app { width: 100%; height: 100%; margin: 0 !important; overflow: hidden; }
            .q-page-container { padding: 0 !important; }
            </style>
            """
        )
    ui.colors(primary="#2b6d34", secondary="#383f4a", dark="#2b3038")
    ui.run_javascript(
        "document.body.classList.add('theme-dark', 'cad-embedded-page');"
        if embedded
        else "document.body.classList.add('theme-dark')"
    )

    system_labels = {
        "digital": "Digital board",
        "detector": "Detector board",
        "mechanism": "Mechanism board",
        "motor": "Motor and carriage",
    }

    page_column = ui.column().classes(
        "w-full p-0 gap-0" if embedded else "w-full max-w-6xl mx-auto p-5 gap-4"
    )
    if embedded:
        page_column.style("height:100vh; overflow:hidden;")

    with page_column:
        if embedded:
            connection_label = None
        else:
            ui.label("ENFYS MOTOR STAGE — CAD VIEWER").style(
                "color: var(--heading-color); font-size: 1.1rem; font-weight: 650; letter-spacing: 0.06em;"
            )
            connection_label = ui.label("Waiting for read-only telemetry from EGSE").classes(
                "text-caption text-grey-6"
            )

        scene_container = (
            ui.element("div")
            .classes("cad-embedded-container w-full")
            .style("height:100%; overflow:hidden;")
            if embedded
            else ui.card().classes("w-full p-4 gap-3")
        )
        with scene_container:
            fov_state_label = None
            if not embedded:
                with ui.row().classes("w-full items-center justify-between"):
                    ui.label("OB CAD ASSEMBLY").classes("text-subtitle2")
                    fov_state_label = ui.label("FIELD OF VIEW · STANDBY").classes("text-caption")

            viewport_style = (
                "width:100%; height:100%; overflow:hidden; border-radius:8px; "
                "border:1px solid rgba(255,255,255,.18);"
                if embedded
                else "width:100%; max-width:100%; overflow:hidden; border-radius:8px; "
                "border:1px solid rgba(255,255,255,.18);"
            )
            with ui.element("div").classes("cad-viewport").style(viewport_style):
                cad_scene = ui.scene(
                    width=960 if embedded else 1100,
                    height=500 if embedded else 620,
                    grid=False,
                    background_color="#20252b",
                    camera=SceneCamera(
                        type="perspective",
                        params={"fov": 13 if embedded else 38, "near": 0.001, "far": 5},
                        x=0.042,
                        y=0.02,
                        z=-0.53,
                        look_at_x=0.042,
                        look_at_y=0.02,
                        look_at_z=0.04,
                        up_x=-1 if embedded else 0,
                        up_y=0 if embedded else -1,
                        up_z=0,
                    ),
                ).classes("w-full pointer-events-none")
                if embedded:
                    cad_scene.style("width:100%; height:100%;")
                cad_model = cad_scene.gltf("/rsrc/cad/enfys_ob.glb").with_name("Enfys OB CAD assembly")
                cad_scene.spot_light(
                    intensity=1.2,
                    angle=1.1,
                    penumbra=0.8,
                    decay=1.0,
                )
                alert_icon = ui.icon("warning").classes("cad-alert-indicator")

            status_label_style = (
                "display:inline-block; padding:3px 5px; border:1px solid #9e9e9e; "
                "border-radius:5px; background:rgba(16,21,27,.92); color:#f1f5f9; "
                "font:600 11px/1.2 sans-serif; white-space:pre; text-align:center; "
                "text-shadow:0 1px 2px #000; pointer-events:none;"
            )
            status_labels = {
                key: cad_scene.text(
                    "-- °C",
                    style=status_label_style,
                ).with_name(f"{key.title()} board telemetry").visible(False)
                for key in system_labels
            }

            if not embedded:
                ui.label("Fixed north-up view · Outer is west; Base is east.").classes(
                    "text-caption text-grey-6"
                )

        motor_indicator = None
        position_mode_label = None
        if not embedded:
            with ui.card().classes("w-full p-4 gap-3"):
                motor_indicator = create_motor_stage_indicator()
                motor_indicator.set_no_data()
                position_mode_label = ui.label("MOTOR POSITION · waiting for live HK").classes(
                    "text-caption text-grey-6"
                )

    ui.run_javascript(
        _cad_scene_setup_script(
            cad_scene.html_id,
            cad_model.id,
            {key: label.id for key, label in status_labels.items()},
            str(alert_icon.id),
        )
    )

    def update_live_status() -> None:
        snapshot = _read_latest_snapshot()
        if snapshot is None:
            return
        if connection_label is not None:
            connection_label.set_text(f"Read-only telemetry connected · {snapshot.get('mode', 'unknown')} mode")

        acquiring = snapshot.get("acquiring")
        if fov_state_label is not None:
            fov_state_label.set_text(
                "FIELD OF VIEW · ACQUIRING"
                if acquiring is True
                else "FIELD OF VIEW · STANDBY"
                if acquiring is False
                else "FIELD OF VIEW · NO STATE DATA"
            )

        position = snapshot.get("position")
        if motor_indicator is not None and position_mode_label is not None:
            if position is not None:
                motor_indicator.update_from_packet(SimpleNamespace(MTR_ABS_STEPS=position))
                position_mode_label.set_text("LIVE MOTOR POSITION · read-only")
            else:
                motor_indicator.set_no_data()
                position_mode_label.set_text("MOTOR POSITION · unavailable in current telemetry")

        cad_snapshot = dict(snapshot)
        cad_snapshot["motor_fraction"] = (
            motor_stage_fraction(position) if isinstance(position, int) and not isinstance(position, bool) else None
        )
        ui.run_javascript(
            f"if (window.enfysCadApplySnapshot) "
            f"window.enfysCadApplySnapshot({json.dumps(cad_snapshot, allow_nan=False)});"
        )

    ui.timer(0.5, update_live_status)


@ui.page("/")
def index() -> None:
    _build_viewer_page(embedded=False)


@ui.page("/embedded")
def embedded() -> None:
    _build_viewer_page(embedded=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the isolated Enfys OB CAD viewer.")
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    if not _CAD_MODEL.is_file():
        raise FileNotFoundError(f"Supplied Enfys OB CAD model is missing: {_CAD_MODEL}")
    _start_snapshot_receiver(args.port)
    ui.run(host="127.0.0.1", port=args.port, show=False, reload=False)


if __name__ == "__main__":
    main()
