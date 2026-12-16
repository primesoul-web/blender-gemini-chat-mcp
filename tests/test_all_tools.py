"""Zero-dependency unit tests covering all 114 MCP tool schemas and budgets."""

import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "blender_chat_mcp"))

import tools  # noqa: E402


# Minimal valid arguments for every one of the 114 MCP tools so static and
# runtime checks verify each tool schema, annotation tuple, and combination rule.
VALID_SAMPLE_ARGS = {
    "capture_viewport": {"width": 640},
    "render_preview": {"width": 800, "height": 600, "samples": 8},
    "render_image": {"width": 1280, "height": 720, "samples": 16, "denoise": False},
    "get_job_result": {"job_id": "0" * 32, "cancel": False},
    "set_viewport_camera": {"target": [0, 0, 0], "view": "PERSP", "shading": "SOLID"},
    "execute_python": {"code": "print('hello')"},
    "set_material_nodes": {"name": "Cube", "color": [0.8, 0.2, 0.1]},
    "assign_texture": {"name": "Cube", "file": "wood.png"},
    "list_assets": {"kind": "files", "offset": 0},
    "create_collection": {"name": "Props"},
    "move_to_collection": {"name": "Cube", "collection": "Props"},
    "set_parent": {"name": "Cube", "parent": "Empty", "keep_world": True},
    "create_curve": {"name": "PathCurve", "points": [[0, 0, 0], [1, 0, 1]], "kind": "BEZIER"},
    "create_text": {"name": "TitleText", "body": "Blender"},
    "join_objects": {"names": ["Cube", "Sphere"]},
    "apply_modifier": {"name": "Cube", "modifier": "Bevel"},
    "set_origin": {"name": "Cube", "mode": "GEOMETRY"},
    "boolean_operation": {"name": "Cube", "operand": "Cutter", "operation": "DIFFERENCE", "apply": False},
    "shade_auto_smooth": {"name": "Cube", "angle": 35},
    "set_world_background": {"mode": "COLOR", "color": [0.05, 0.05, 0.05], "strength": 1.0},
    "set_render_engine": {"engine": "CYCLES", "samples": 32},
    "scene_info": {},
    "list_objects": {"offset": 0, "limit": 25},
    "inspect_object": {"name": "Cube"},
    "create_primitive": {"kind": "cube", "name": "Box"},
    "create_mesh": {
        "name": "Tri",
        "vertices": [[0, 0, 0], [1, 0, 0], [0, 1, 0]],
        "faces": [[0, 1, 2]],
    },
    "set_object_transform": {"name": "Cube", "location": [0, 0, 1]},
    "duplicate_object": {"name": "Cube", "new_name": "CubeCopy"},
    "set_material": {"name": "Cube", "color": [0.2, 0.4, 0.8]},
    "set_smooth_shading": {"name": "Cube", "smooth": True},
    "add_modifier": {"name": "Cube", "kind": "bevel", "amount": 0.05},
    "create_light": {"name": "KeyLight", "kind": "area", "energy": 250},
    "create_camera": {"name": "MainCam", "location": [0, -5, 2], "target": [0, 0, 0]},
    "keyframe_transform": {"name": "Cube", "frame": 1, "location": [0, 0, 0]},
    "set_frame": {"frame": 1},
    "delete_object": {"name": "Cube"},
    "capture_views": {"views": ["ISO"], "width": 512},
    "list_datablocks": {"kind": "meshes", "offset": 0, "limit": 25},
    "inspect_material": {"name": "Cube", "offset": 0, "limit": 25},
    "analyze_mesh": {"name": "Cube"},
    "inspect_animation": {"owner": "OBJECT", "name": "Cube"},
    "apply_transform": {"name": "Cube", "location": False, "rotation": True, "scale": True},
    "rename_object": {"name": "Cube", "new_name": "MainCube"},
    "set_object_visibility": {"name": "Cube", "hide_viewport": False},
    "create_empty": {"name": "Pivot", "display_type": "PLAIN_AXES"},
    "look_at": {"name": "MainCam", "point": [0, 0, 0]},
    "add_constraint": {"name": "MainCam", "kind": "TRACK_TO", "target": "Cube"},
    "update_camera": {"name": "MainCam", "lens_mm": 50},
    "update_light": {"name": "KeyLight", "energy": 300},
    "update_material": {"name": "Cube", "roughness": 0.4},
    "assign_material": {"name": "Cube", "material": "Material"},
    "update_modifier": {"name": "Cube", "modifier": "Bevel", "amount": 0.02},
    "remove_modifier": {"name": "Cube", "modifier": "Bevel"},
    "mesh_edit": {"name": "Cube", "operation": "SUBDIVIDE", "selector": "ALL", "cuts": 1},
    "set_frame_range": {"start": 1, "end": 120, "fps": 24},
    "keyframe_property": {"owner": "OBJECT", "name": "Cube", "path": "location", "frame": 1},
    "set_interpolation": {"owner": "OBJECT", "name": "Cube", "interpolation": "LINEAR"},
    "delete_keyframes": {"owner": "OBJECT", "name": "Cube", "path": "location", "start": 1, "end": 120},
    "save_blend": {"file": "scene.blend", "copy": True, "overwrite": True},
    "export_object": {"file": "cube.glb", "format": "GLB", "names": ["Cube"]},
    "import_file": {"file": "asset.glb"},
    "append_from_blend": {"file": "lib.blend", "kind": "objects", "name": "Prop"},
    "set_render_settings": {"width": 1920, "height": 1080, "samples": 64},
    "set_color_management": {"view_transform": "Filmic", "exposure": 0.0},
    "uv_unwrap": {"name": "Cube", "method": "SMART_PROJECT", "margin": 0.02},
    "scatter_objects": {"name": "Cube", "count": 5, "box_min": [-2, -2, 0], "box_max": [2, 2, 0]},
    "create_array": {"name": "Cube", "kind": "LINEAR", "count": 3, "step": [2, 0, 0]},
    "drop_to_surface": {"names": ["Cube"], "surface": "Floor"},
    "measure_objects": {"names": ["Cube"]},
    "render_animation": {"file": "anim.png", "start": 1, "end": 3},
    "convert_object": {"name": "TitleText", "keep_original": False},
    "purge_unused_data": {"kind": "meshes", "limit": 25},
    "create_node_material": {"name": "CustomMat", "spec": "{}"},
    "create_armature": {"name": "Rig", "bones": [{"name": "Root", "head": [0, 0, 0], "tail": [0, 0, 1]}]},
    "parent_with_weights": {"name": "Mesh", "armature": "Rig", "groups": [{"bone": "Root", "indices": [0], "weight": 1.0}]},
    "pose_bone": {"name": "Rig", "bone": "Root", "rotation_degrees": [10, 0, 0]},
    "add_bone_constraint": {"name": "Rig", "bone": "Root", "kind": "TRACK_TO", "target": "Cube"},
    "batch": {"steps": [{"tool": "scene_info", "arguments_json": "{}"}], "dry_run": True},
    "list_properties": {"owner": "SCENE"},
    "get_property": {"owner": "SCENE", "path": "frame_start"},
    "set_property": {"owner": "SCENE", "path": "render.film_transparent", "value_json": "true"},
    "undo": {"steps": 1, "force": False},
    "redo": {"steps": 1, "force": False},
    "undo_history": {"offset": 0, "limit": 10},
    "get_selection": {"offset": 0, "limit": 25},
    "set_selection": {"names": ["Cube"], "mode": "REPLACE"},
    "scene_tree": {"format": "TEXT"},
    "find_objects": {"types": ["MESH"]},
    "scene_diff": {"offset": 0, "limit": 25},
    "place_relative": {"names": ["Sphere"], "target": "Cube", "relation": "ON_TOP", "gap": 0.1},
    "align_objects": {"names": ["Cube", "Sphere"], "axis": "Z", "mode": "MIN"},
    "distribute_objects": {"names": ["A", "B", "C"], "axis": "X", "mode": "EVEN_GAP"},
    "transform_objects": {"names": ["Cube"], "translate": [1, 0, 0], "pivot": "GROUP_CENTER"},
    "camera_frame_objects": {"names": ["Cube"], "margin": 0.1},
    "objects_in_camera_view": {"names": ["Cube"], "check_occlusion": True},
    "create_material_preset": {"kind": "WOOD", "assign_to": ["Cube"]},
    "create_lighting_rig": {"kind": "THREE_POINT", "target": "Cube"},
    "create_turntable": {"target": "Cube", "frames": 24},
    "validate_scene": {"checks": ["CAMERA", "LIGHTS"]},
    "read_notes": {"offset": 0, "limit": 1000},
    "write_notes": {"body": "Scene note", "mode": "REPLACE"},
    "settle_physics": {"names": ["Cube"], "ground_names": ["Floor"], "frames": 30},
    "add_physics": {"name": "Cube", "kind": "RIGID_ACTIVE", "mass": 1.0},
    "remove_physics": {"name": "Cube", "kind": "RIGID_ACTIVE"},
    "bake_physics": {"kind": "RIGID_BODY", "start_frame": 1, "end_frame": 20},
    "mark_edges": {"name": "Cube", "mark": "SEAM", "selector": "BOUNDARY"},
    "create_shape_key": {"name": "Cube", "key": "Smile"},
    "set_shape_key": {"name": "Cube", "key": "Smile", "value": 0.5},
    "displace_shape_key": {"name": "Cube", "key": "Smile", "selector": "ALL", "offset": [0, 0, 0.2]},
    "remove_shape_key": {"name": "Cube", "key": "Smile"},
    "add_geometry_nodes": {"name": "Cube", "preset": "GRID_ARRAY"},
    "set_geometry_nodes_input": {"name": "Cube", "input": "Count X", "value_json": "3"},
    "set_viewport_overlays": {"shading": "SOLID", "xray": False},
    "setup_studio": {"target": "Cube", "floor": "CYCLORAMA"},
}


class AllToolsCatalogTests(unittest.TestCase):
    """Validate all 114 tool definitions, annotations, wire budgets, and schemas."""

    def test_exact_114_tools_covered(self):
        self.assertEqual(len(tools.TOOLS), 114)
        self.assertEqual(set(tools.TOOLS), set(VALID_SAMPLE_ARGS))

    def test_all_four_mcp_annotation_hints_present_and_consistent(self):
        expected_keys = {"readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"}
        for name, spec in tools.TOOLS.items():
            with self.subTest(tool=name):
                ann = spec["annotations"]
                self.assertEqual(set(ann), expected_keys)
                for key in expected_keys:
                    self.assertIs(type(ann[key]), bool)
                if ann["readOnlyHint"]:
                    self.assertFalse(ann["destructiveHint"])
                    self.assertTrue(ann["idempotentHint"])
                self.assertEqual(ann["openWorldHint"], name == "execute_python")

    def test_sample_arguments_pass_check_arguments(self):
        for name, args in VALID_SAMPLE_ARGS.items():
            with self.subTest(tool=name):
                tools.check_arguments(name, args)

    def test_profile_wire_sizes_and_read_only_hints(self):
        sizes = {}
        for profile in tools.PROFILES:
            entries = tools.tools_for_profile(profile)
            names = {entry["name"] for entry in entries}
            self.assertTrue(tools.ALWAYS.issubset(names))
            wire = json.dumps(
                {"jsonrpc": "2.0", "id": 1, "result": {"tools": entries}},
                ensure_ascii=True,
                separators=(",", ":"),
            ).encode("utf-8")
            sizes[profile] = len(wire)
            for entry in entries:
                if tools.TOOLS[entry["name"]]["annotations"]["readOnlyHint"]:
                    self.assertEqual(entry.get("annotations"), {"readOnlyHint": True})
        self.assertLessEqual(sizes["CORE"], 22000)
        self.assertLessEqual(sizes["ALL"], 60000)

    def test_validation_rejects_invalid_inputs_and_combinations(self):
        invalid_cases = [
            ("unknown_tool", {}),
            ("scene_info", {"unexpected": 1}),
            ("inspect_object", {"name": ""}),
            ("set_frame", {"frame": True}),
            ("set_object_transform", {"name": "Cube"}),
            ("keyframe_transform", {"name": "Cube", "frame": 1}),
            ("assign_texture", {"name": "Cube"}),
            ("assign_texture", {"name": "Cube", "image": "Tex", "file": "tex.png"}),
            (
                "create_mesh",
                {
                    "name": "BadTri",
                    "vertices": [[0, 0, 0], [1, 0, 0], [0, 1, 0]],
                    "faces": [[0, 0, 1]],
                },
            ),
        ]
        for name, args in invalid_cases:
            with self.subTest(tool=name, args=args):
                with self.assertRaises(ValueError):
                    tools.check_arguments(name, args)


if __name__ == "__main__":
    unittest.main()
