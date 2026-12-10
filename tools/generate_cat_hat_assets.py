import argparse
import base64
import json
import struct
from pathlib import Path

MOD_ID = "christmas_leaves"
FACES = ("north", "east", "south", "west", "up", "down")
FACE_ENUMS = {
    "north": "NORTH",
    "east": "EAST",
    "south": "SOUTH",
    "west": "WEST",
    "up": "UP",
    "down": "DOWN",
}
JAVA_PACKAGE = "com.den919191.christmasleaves"

PUNCHY_FIRST_PERSON_DISPLAY = {
    "firstperson_righthand": {
        "rotation": [0, 200, 10],
        "translation": [18.08, 51.2, 18.08],
        "scale": [0.85, 0.85, 0.85],
    },
    "firstperson_lefthand": {
        "rotation": [0, 200, 10],
        "translation": [18.08, 51.2, 18.08],
        "scale": [0.85, 0.85, 0.85],
    },
}


def fail(message):
    raise SystemExit(message)


def png_dimensions(data, label):
    if len(data) < 24 or data[:8] != bytes.fromhex("89504e470d0a1a0a") or data[12:16] != b"IHDR":
        fail(f"{label} is not a valid PNG")
    return struct.unpack(">II", data[16:24])


def java_float(value):
    value = float(value)
    if abs(value) < 0.0000005:
        value = 0.0
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    if "." not in text:
        text += ".0"
    return text + "F"


def rotation_values(value, label):
    if value is None:
        return (0.0, 0.0, 0.0)
    if isinstance(value, list) and len(value) == 3:
        x, y, z = (float(part) for part in value)
        return (-x, y, -z)
    if isinstance(value, dict):
        angle = float(value.get("angle", 0.0))
        axis = value.get("axis")
        if axis not in ("x", "y", "z"):
            fail(f"{label} has an unsupported Blockbench rotation axis: {axis}")
        values = {"x": 0.0, "y": 0.0, "z": 0.0}
        values[axis] = angle
        return (-values["x"], values["y"], -values["z"])
    fail(f"{label} has an unsupported Blockbench rotation value")


def java_rotation(value, label):
    x, y, z = rotation_values(value, label)
    return ", ".join(java_float(part) for part in (x, y, z))


def map_children(entries):
    if not entries:
        return "Map.of()"
    args = []
    for name, expression in entries:
        args.append(json.dumps(name, ensure_ascii=False))
        args.append(expression)
    return "children(" + ", ".join(args) + ")"


def build_java_source(model, baby_model=None):
    groups = {entry["uuid"]: entry for entry in model.get("groups", [])}
    elements = {entry["uuid"]: entry for entry in model.get("elements", [])}

    def group_name(node):
        try:
            return groups[node["uuid"]]["name"]
        except (KeyError, TypeError):
            return None

    def find_group(nodes, wanted, expected_parent=None, parent_name=None):
        for node in nodes:
            if isinstance(node, dict):
                name = group_name(node)
                if name == wanted and (expected_parent is None or parent_name == expected_parent):
                    return node
                found = find_group(node.get("children", []), wanted, expected_parent, name)
                if found is not None:
                    return found
        return None

    head_node = find_group(model.get("outliner", []), "head")
    if head_node is None:
        fail("Blockbench model has no outliner group named 'head'")
    hat_node = find_group(head_node.get("children", []), "hat")
    if hat_node is None:
        fail("Blockbench model has no 'hat' group nested under 'head'")

    texture_entries = model.get("textures", [])
    texture_index = next(
        (index for index, entry in enumerate(texture_entries) if entry.get("name") == "ChristmasHat"),
        None,
    )
    if texture_index is None:
        fail("Blockbench model has no embedded texture named 'ChristmasHat'")
    uv_width = float(texture_entries[texture_index].get("uv_width", 0))
    uv_height = float(texture_entries[texture_index].get("uv_height", 0))
    if uv_width <= 0 or uv_height <= 0:
        fail("Blockbench ChristmasHat texture has invalid logical UV dimensions")

    def expression_for_element(element_id, parent_origin):
        element = elements.get(element_id)
        if element is None or element.get("type") != "cube":
            fail(f"Hat outliner references a missing or unsupported cube: {element_id}")
        origin = element.get("origin", parent_origin)
        start = element.get("from")
        end = element.get("to")
        if not (isinstance(start, list) and isinstance(end, list) and len(start) == 3 and len(end) == 3):
            fail(f"Hat cube {element_id} has invalid geometry")
        face_map = element.get("faces", {})
        if set(face_map) != set(FACES):
            fail(f"Hat cube {element_id} must define all six faces")
        face_args = []
        for face in FACES:
            info = face_map[face]
            if info.get("texture") != texture_index:
                fail(f"Hat cube {element_id} face {face} does not use the ChristmasHat texture")
            if int(info.get("rotation", 0) or 0) != 0:
                fail(f"Hat cube {element_id} face {face} uses unsupported UV rotation")
            uv = info.get("uv")
            if not isinstance(uv, list) or len(uv) != 4:
                fail(f"Hat cube {element_id} face {face} has invalid UV coordinates")
            values = [float(part) for part in uv]
            if min(values[0], values[2]) < 0 or max(values[0], values[2]) > uv_width:
                fail(f"Hat cube {element_id} face {face} has U coordinates outside the texture UV canvas")
            if min(values[1], values[3]) < 0 or max(values[1], values[3]) > uv_height:
                fail(f"Hat cube {element_id} face {face} has V coordinates outside the texture UV canvas")
            face_args.append("Direction." + FACE_ENUMS[face])
            face_args.extend(java_float(part) for part in values)

        rotation = element.get("rotation")
        local_rotation = java_rotation(rotation, f"Hat cube {element_id}")
        position = (
            float(origin[0]) - float(parent_origin[0]),
            float(parent_origin[1]) - float(origin[1]),
            float(origin[2]) - float(parent_origin[2]),
        )
        cube = (
            f"cube({', '.join(java_float(part) for part in position)}, "
            f"{local_rotation}, "
            f"{java_float(float(start[0]) - float(origin[0]))}, "
            f"{java_float(float(origin[1]) - float(end[1]))}, "
            f"{java_float(float(start[2]) - float(origin[2]))}, "
            f"{java_float(float(end[0]) - float(start[0]))}, "
            f"{java_float(float(end[1]) - float(start[1]))}, "
            f"{java_float(float(end[2]) - float(start[2]))}, "
            f"uv({', '.join(face_args)}))"
        )
        return cube

    cube_count = 0

    def expression_for_group(node, parent_origin, root=False):
        nonlocal cube_count
        group = groups[node["uuid"]]
        origin = group.get("origin", [0.0, 0.0, 0.0])
        if root:
            position = (0.0, 0.0, 0.0)
        else:
            position = (
                float(origin[0]) - float(parent_origin[0]),
                float(parent_origin[1]) - float(origin[1]),
                float(origin[2]) - float(parent_origin[2]),
            )
        rotation = java_rotation(group.get("rotation"), f"Blockbench group {group.get('name')}")
        child_entries = []
        for child in node.get("children", []):
            if isinstance(child, str):
                expression = expression_for_element(child, origin)
                name = f"cube_{cube_count}"
                cube_count += 1
                child_entries.append((name, expression))
            else:
                child_group = groups.get(child.get("uuid"))
                if child_group is None:
                    fail(f"Hat outliner references a missing group: {child.get('uuid')}")
                child_entries.append((
                    child_group["name"],
                    expression_for_group(child, origin),
                ))
        if len({name for name, _ in child_entries}) != len(child_entries):
            fail(f"Blockbench group {group.get('name')} has duplicate child names")
        return (
            f"part({', '.join(java_float(part) for part in position)}, "
            f"{rotation}, {map_children(child_entries)})"
        )

    root_origin = groups[hat_node["uuid"]].get("origin", [0.0, 0.0, 0.0])
    hat_expression = expression_for_group(hat_node, root_origin, root=True)
    if cube_count != 7:
        fail(f"Expected 7 hat cubes in the uploaded Blockbench model, found {cube_count}")

    baby_hat_expression = hat_expression
    if baby_model is not None:
        baby_model_copy = json.loads(json.dumps(baby_model))
        baby_groups = {entry["uuid"]: entry for entry in baby_model_copy.get("groups", [])}

        def baby_group_name(node):
            try:
                return baby_groups[node["uuid"]]["name"]
            except (KeyError, TypeError):
                return None

        def find_baby_group(nodes, wanted):
            for entry in nodes:
                if isinstance(entry, dict):
                    if baby_group_name(entry) == wanted:
                        return entry
                    found = find_baby_group(entry.get("children", []), wanted)
                    if found is not None:
                        return found
            return None

        baby_head_node = find_baby_group(baby_model_copy.get("outliner", []), "head")
        if baby_head_node is None:
            fail("Kitten Blockbench model has no outliner group named 'head'")
        baby_hat_node = find_baby_group(baby_head_node.get("children", []), "hat")
        if baby_hat_node is None:
            fail("Kitten Blockbench model has no 'hat' group nested under 'head'")
        baby_head_origin = baby_groups[baby_head_node["uuid"]].get("origin", [0.0, 0.0, 0.0])
        baby_groups[baby_hat_node["uuid"]]["origin"] = list(baby_head_origin)

        baby_texture = next(
            (entry for entry in baby_model_copy.get("textures", []) if entry.get("name") == "ChristmasHat"),
            None,
        )
        if baby_texture is None:
            fail("Kitten Blockbench model has no embedded texture named 'ChristmasHat'")
        if (
            float(baby_texture.get("uv_width", 0)) != uv_width
            or float(baby_texture.get("uv_height", 0)) != uv_height
        ):
            fail("Adult and kitten hat models must use the same logical UV canvas")

        baby_source = build_java_source(baby_model_copy)
        marker = 'return new ModelPart(List.of(), children("hat", '
        marker_index = baby_source.find(marker)
        if marker_index < 0:
            fail("Could not extract the generated kitten hat model expression")
        expression_start = marker_index + len(marker)
        depth = 1
        expression_end = expression_start
        while expression_end < len(baby_source) and depth:
            character = baby_source[expression_end]
            if character == "(":
                depth += 1
            elif character == ")":
                depth -= 1
            expression_end += 1
        if depth:
            fail("Generated kitten hat model expression has unbalanced parentheses")
        baby_hat_expression = baby_source[expression_start:expression_end - 1]


    template = r'''package com.den919191.christmasleaves;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.core.Direction;
import org.joml.Matrix4f;
import org.joml.Vector3f;

public final class ChristmasCatHatModelData {
    private static final float UV_WIDTH = __UV_WIDTH__;
    private static final float UV_HEIGHT = __UV_HEIGHT__;

    public static ModelPart createRoot() {
        return new ModelPart(List.of(), children("hat", __HAT_EXPRESSION__));
    }

    public static ModelPart createBabyRoot() {
        return new ModelPart(List.of(), children("hat", __BABY_HAT_EXPRESSION__));
    }

    private static ModelPart part(
        float x, float y, float z,
        float xRotDegrees, float yRotDegrees, float zRotDegrees,
        Map<String, ModelPart> children
    ) {
        ModelPart part = new ModelPart(List.of(), children);
        part.setPos(x, y, z);
        part.setRotation(
            (float) Math.toRadians(xRotDegrees),
            (float) Math.toRadians(yRotDegrees),
            (float) Math.toRadians(zRotDegrees)
        );
        part.setInitialPose(part.storePose());
        return part;
    }

    private static ModelPart cube(
        float x, float y, float z,
        float xRotDegrees, float yRotDegrees, float zRotDegrees,
        float minX, float minY, float minZ,
        float width, float height, float depth,
        Map<Direction, float[]> faceUvs
    ) {
        ModelPart part = new ModelPart(customBox(
            minX, minY, minZ, width, height, depth, faceUvs
        ), Map.of());
        part.setPos(x, y, z);
        part.setRotation(
            (float) Math.toRadians(xRotDegrees),
            (float) Math.toRadians(yRotDegrees),
            (float) Math.toRadians(zRotDegrees)
        );
        part.setInitialPose(part.storePose());
        return part;
    }

    private static Map<String, ModelPart> children(Object... entries) {
        Map<String, ModelPart> result = new LinkedHashMap<>();
        for (int index = 0; index < entries.length; index += 2) {
            result.put((String) entries[index], (ModelPart) entries[index + 1]);
        }
        return result;
    }

    private static Map<Direction, float[]> uv(Object... values) {
        Map<Direction, float[]> result = new EnumMap<>(Direction.class);
        for (int index = 0; index < values.length; index += 5) {
            result.put((Direction) values[index], new float[] {
                ((Number) values[index + 1]).floatValue(),
                ((Number) values[index + 2]).floatValue(),
                ((Number) values[index + 3]).floatValue(),
                ((Number) values[index + 4]).floatValue()
            });
        }
        return result;
    }

    private static List<ModelPart.Cube> customBox(
        float x, float y, float z,
        float width, float height, float depth,
        Map<Direction, float[]> faceUvs
    ) {
        float x2 = x + width;
        float y2 = y + height;
        float z2 = z + depth;
        ModelPart.Vertex v0 = vertex(x, y, z);
        ModelPart.Vertex v1 = vertex(x2, y, z);
        ModelPart.Vertex v2 = vertex(x2, y2, z);
        ModelPart.Vertex v3 = vertex(x, y2, z);
        ModelPart.Vertex v4 = vertex(x, y, z2);
        ModelPart.Vertex v5 = vertex(x2, y, z2);
        ModelPart.Vertex v6 = vertex(x2, y2, z2);
        ModelPart.Vertex v7 = vertex(x, y2, z2);

        List<ModelPart.Cube> result = new ArrayList<>();
        for (Map.Entry<Direction, float[]> entry : faceUvs.entrySet()) {
            Direction cemFace = entry.getKey();
            Direction renderFace = renderFace(cemFace);
            ModelPart.Vertex[] vertices = faceVertices(
                cemFace, v0, v1, v2, v3, v4, v5, v6, v7
            );
            float[] faceUv = entry.getValue();
            result.add(new HatFaceCube(
                x, y, z, width, height, depth,
                renderFace, vertices, faceUv
            ));
        }
        return result;
    }

    private static ModelPart.Vertex[] faceVertices(
        Direction face,
        ModelPart.Vertex v0, ModelPart.Vertex v1,
        ModelPart.Vertex v2, ModelPart.Vertex v3,
        ModelPart.Vertex v4, ModelPart.Vertex v5,
        ModelPart.Vertex v6, ModelPart.Vertex v7
    ) {
        return switch (face) {
            case UP -> new ModelPart.Vertex[]{v0, v1, v5, v4};
            case DOWN -> new ModelPart.Vertex[]{v7, v6, v2, v3};
            case WEST -> new ModelPart.Vertex[]{v0, v4, v7, v3};
            case NORTH -> new ModelPart.Vertex[]{v1, v0, v3, v2};
            case EAST -> new ModelPart.Vertex[]{v5, v1, v2, v6};
            case SOUTH -> new ModelPart.Vertex[]{v4, v5, v6, v7};
        };
    }

    private static Direction renderFace(Direction face) {
        return switch (face) {
            case UP -> Direction.DOWN;
            case DOWN -> Direction.UP;
            case WEST -> Direction.EAST;
            case EAST -> Direction.WEST;
            default -> face;
        };
    }

    private static ModelPart.Vertex vertex(float x, float y, float z) {
        return new ModelPart.Vertex(x, y, z, 0.0F, 0.0F);
    }

    private static final class HatFaceCube extends ModelPart.Cube {
        private HatFaceCube(
            float x, float y, float z,
            float width, float height, float depth,
            Direction renderFace,
            ModelPart.Vertex[] vertices,
            float[] faceUv
        ) {
            super(
                0, 0, x, y, z, width, height, depth,
                0.0F, 0.0F, 0.0F, false,
                UV_WIDTH, UV_HEIGHT, Set.of(renderFace)
            );
            this.polygons[0] = new ModelPart.Polygon(
                vertices,
                faceUv[0], faceUv[1], faceUv[2], faceUv[3],
                UV_WIDTH, UV_HEIGHT, false, renderFace
            );
        }

        @Override
        public void compile(
            PoseStack.Pose pose,
            VertexConsumer builder,
            int lightCoords,
            int overlayCoords,
            int color
        ) {
            Matrix4f matrix = pose.pose();
            Vector3f scratch = new Vector3f();
            for (ModelPart.Polygon polygon : this.polygons) {
                Vector3f normal = pose.transformNormal(polygon.normal(), scratch);
                for (ModelPart.Vertex vertex : polygon.vertices()) {
                    Vector3f position = matrix.transformPosition(
                        vertex.worldX(), vertex.worldY(), vertex.worldZ(), scratch
                    );
                    builder.addVertex(
                        position.x(), position.y(), position.z(),
                        color, vertex.u(), vertex.v(),
                        overlayCoords, lightCoords,
                        normal.x(), normal.y(), normal.z()
                    );
                }
            }
        }
    }

    private ChristmasCatHatModelData() {
    }
}
'''
    return (
        template
        .replace("__UV_WIDTH__", java_float(uv_width))
        .replace("__UV_HEIGHT__", java_float(uv_height))
        .replace("__HAT_EXPRESSION__", hat_expression)
        .replace("__BABY_HAT_EXPRESSION__", baby_hat_expression)
    )


def blockbench_rotation_values(value, label):
    if value is None:
        return (0.0, 0.0, 0.0)
    if isinstance(value, list) and len(value) == 3:
        return tuple(float(part) for part in value)
    if isinstance(value, dict):
        angle = float(value.get("angle", 0.0))
        axis = value.get("axis")
        if axis not in ("x", "y", "z"):
            fail(f"{label} has an unsupported Blockbench rotation axis: {axis}")
        values = {"x": 0.0, "y": 0.0, "z": 0.0}
        values[axis] = angle
        return (values["x"], values["y"], values["z"])
    fail(f"{label} has an unsupported Blockbench rotation value")


def build_punchy_geometry(model):
    if model.get("meta", {}).get("model_format") != "optifine_entity":
        fail("Punchy hat source must be a Blockbench OptiFine Entity model")

    groups = {entry["uuid"]: entry for entry in model.get("groups", [])}
    elements = {entry["uuid"]: entry for entry in model.get("elements", [])}

    def group_name(node):
        try:
            return groups[node["uuid"]]["name"]
        except (KeyError, TypeError):
            return None

    def find_group(nodes, wanted):
        for node in nodes:
            if isinstance(node, dict):
                if group_name(node) == wanted:
                    return node
                found = find_group(node.get("children", []), wanted)
                if found is not None:
                    return found
        return None

    head_node = find_group(model.get("outliner", []), "head")
    if head_node is None:
        fail("Blockbench model has no outliner group named 'head'")
    hat_node = find_group(head_node.get("children", []), "hat")
    if hat_node is None:
        fail("Blockbench model has no 'hat' group nested under 'head'")

    texture_entries = model.get("textures", [])
    texture_index = next(
        (index for index, entry in enumerate(texture_entries) if entry.get("name") == "ChristmasHat"),
        None,
    )
    if texture_index is None:
        fail("Blockbench model has no embedded texture named 'ChristmasHat'")
    texture = texture_entries[texture_index]
    uv_width = float(texture.get("uv_width", 0))
    uv_height = float(texture.get("uv_height", 0))
    if uv_width <= 0 or uv_height <= 0:
        fail("Blockbench ChristmasHat texture has invalid logical UV dimensions")

    hat_elements = []
    def collect_elements(node):
        for child in node.get("children", []):
            if isinstance(child, str):
                element = elements.get(child)
                if element is None or element.get("type") != "cube":
                    fail(f"Hat outliner references a missing or unsupported cube: {child}")
                hat_elements.append(element)
            else:
                collect_elements(child)

    collect_elements(hat_node)
    if len(hat_elements) != 7:
        fail(f"Expected 7 hat cubes for Punchy geometry, found {len(hat_elements)}")

    minima = [float("inf"), float("inf"), float("inf")]
    maxima = [float("-inf"), float("-inf"), float("-inf")]
    for element in hat_elements:
        start = element.get("from")
        finish = element.get("to")
        if not (isinstance(start, list) and len(start) == 3 and isinstance(finish, list) and len(finish) == 3):
            fail(f"Hat cube {element.get('uuid')} has invalid geometry")
        for axis in range(3):
            minima[axis] = min(minima[axis], float(start[axis]), float(finish[axis]))
            maxima[axis] = max(maxima[axis], float(start[axis]), float(finish[axis]))
    center = [(minima[axis] + maxima[axis]) / 2.0 for axis in range(3)]

    def bedrock_point(point):
        return [
            round(-float(point[0]) + center[0], 6),
            round(float(point[1]) - center[1], 6),
            round(float(point[2]) - center[2], 6),
        ]

    def bedrock_rotation(value, label):
        x, y, z = blockbench_rotation_values(value, label)
        return (-x, -y, z)

    bones = []
    cube_count = 0

    def build_bone(node, parent_name=None):
        nonlocal cube_count
        group = groups[node["uuid"]]
        name = group["name"]
        bone = {"name": name, "pivot": bedrock_point(group.get("origin", [0.0, 0.0, 0.0]))}
        if parent_name is not None:
            bone["parent"] = parent_name
        rotation = bedrock_rotation(group.get("rotation"), f"Blockbench group {name}")
        if any(abs(value) > 0.0000005 for value in rotation):
            bone["rotation"] = [round(value, 6) for value in rotation]

        cubes = []
        child_groups = []
        child_names = set()
        for child in node.get("children", []):
            if isinstance(child, str):
                element = elements[child]
                start = element.get("from")
                finish = element.get("to")
                origin = element.get("origin", group.get("origin", [0.0, 0.0, 0.0]))
                if not (
                    isinstance(start, list) and len(start) == 3
                    and isinstance(finish, list) and len(finish) == 3
                    and isinstance(origin, list) and len(origin) == 3
                ):
                    fail(f"Hat cube {child} has invalid geometry or pivot")
                face_map = element.get("faces", {})
                if set(face_map) != set(FACES):
                    fail(f"Hat cube {child} must define all six faces")

                uv_faces = {}
                for face in FACES:
                    info = face_map[face]
                    if info.get("texture") != texture_index:
                        fail(f"Hat cube {child} face {face} does not use the ChristmasHat texture")
                    if int(info.get("rotation", 0) or 0) != 0:
                        fail(f"Hat cube {child} face {face} uses unsupported UV rotation")
                    uv = info.get("uv")
                    if not isinstance(uv, list) or len(uv) != 4:
                        fail(f"Hat cube {child} face {face} has invalid UV coordinates")
                    u1, v1, u2, v2 = (float(part) for part in uv)
                    if min(u1, u2) < 0 or max(u1, u2) > uv_width:
                        fail(f"Hat cube {child} face {face} has U coordinates outside the texture UV canvas")
                    if min(v1, v2) < 0 or max(v1, v2) > uv_height:
                        fail(f"Hat cube {child} face {face} has V coordinates outside the texture UV canvas")
                    uv_origin = [u1, v1]
                    uv_size = [u2 - u1, v2 - v1]
                    if face in ("up", "down"):
                        uv_origin = [u1 + uv_size[0], v1 + uv_size[1]]
                        uv_size = [-uv_size[0], -uv_size[1]]
                    uv_faces[face] = {"uv": uv_origin, "uv_size": uv_size}

                cube = {
                    "origin": bedrock_point([finish[0], start[1], start[2]]),
                    "size": [round(float(finish[axis]) - float(start[axis]), 6) for axis in range(3)],
                    "uv": uv_faces,
                }
                cube_rotation = bedrock_rotation(element.get("rotation"), f"Hat cube {child}")
                if any(abs(value) > 0.0000005 for value in cube_rotation):
                    cube["pivot"] = bedrock_point(origin)
                    cube["rotation"] = [round(value, 6) for value in cube_rotation]
                cubes.append(cube)
                cube_count += 1
            else:
                child_group = groups.get(child.get("uuid"))
                if child_group is None:
                    fail(f"Hat outliner references a missing group: {child.get('uuid')}")
                child_name = child_group["name"]
                if child_name in child_names:
                    fail(f"Blockbench group {name} has duplicate child names")
                child_names.add(child_name)
                child_groups.append(child)

        if cubes:
            bone["cubes"] = cubes
        bones.append(bone)
        for child_group_node in child_groups:
            build_bone(child_group_node, name)

    build_bone(hat_node)
    if cube_count != 7:
        fail(f"Expected 7 Punchy hat cubes, found {cube_count}")

    width = int(uv_width) if uv_width.is_integer() else uv_width
    height = int(uv_height) if uv_height.is_integer() else uv_height
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": "geometry.christmas_hat",
                "texture_width": width,
                "texture_height": height,
                "visible_bounds_width": 1.5,
                "visible_bounds_height": 1.5,
                "visible_bounds_offset": [0.0, 0.0, 0.0],
            },
            "bones": bones,
        }],
    }

def extract_entity_texture(model):
    for texture in model.get("textures", []):
        if texture.get("name") != "ChristmasHat":
            continue
        source = texture.get("source", "")
        if not source.startswith("data:image/png;base64,"):
            fail("Embedded ChristmasHat texture is not a base64 PNG")
        try:
            return base64.b64decode(source.split(",", 1)[1], validate=True)
        except ValueError as error:
            fail(f"Could not decode the embedded ChristmasHat texture: {error}")
    fail("Blockbench model has no embedded texture named 'ChristmasHat'")


def align_hat_group_to_head(model):
    """Align the adult wolf hat group to the source head pivot."""
    aligned = json.loads(json.dumps(model))
    groups = {entry["uuid"]: entry for entry in aligned.get("groups", [])}

    def group_name(node):
        try:
            return groups[node["uuid"]]["name"]
        except (KeyError, TypeError):
            return None

    def find_group(nodes, wanted):
        for node in nodes:
            if isinstance(node, dict):
                if group_name(node) == wanted:
                    return node
                found = find_group(node.get("children", []), wanted)
                if found is not None:
                    return found
        return None

    head_node = find_group(aligned.get("outliner", []), "head")
    if head_node is None:
        fail("Wolf Blockbench model has no outliner group named 'head'")
    hat_node = find_group(head_node.get("children", []), "hat")
    if hat_node is None:
        fail("Wolf Blockbench model has no 'hat' group nested under 'head'")
    head_origin = groups[head_node["uuid"]].get("origin")
    if not isinstance(head_origin, list) or len(head_origin) != 3:
        fail("Wolf head group has an invalid pivot")
    groups[hat_node["uuid"]]["origin"] = list(head_origin)
    return aligned


def generate(model_path, entity_texture_path, item_icon_path, assets_path, java_path, baby_model_path, wolf_model_path=None, wolf_baby_model_path=None):
    model_path = Path(model_path)
    baby_model_path = Path(baby_model_path)
    if (wolf_model_path is None) != (wolf_baby_model_path is None):
        fail("Both wolf model paths must be supplied together")
    if wolf_model_path is not None:
        wolf_model_path = Path(wolf_model_path)
        wolf_baby_model_path = Path(wolf_baby_model_path)
    entity_texture_path = Path(entity_texture_path)
    item_icon_path = Path(item_icon_path)
    assets_path = Path(assets_path)
    java_path = Path(java_path)

    model = json.loads(model_path.read_text(encoding="utf-8"))
    baby_model = json.loads(baby_model_path.read_text(encoding="utf-8"))
    wolf_model = json.loads(wolf_model_path.read_text(encoding="utf-8")) if wolf_model_path else None
    wolf_baby_model = json.loads(wolf_baby_model_path.read_text(encoding="utf-8")) if wolf_baby_model_path else None
    if model.get("meta", {}).get("model_format") != "optifine_entity":
        fail("ChristmasCat.bbmodel must remain an OptiFine Entity model project")
    if baby_model.get("meta", {}).get("model_format") != "optifine_entity":
        fail("cat_baby.bbmodel must remain an OptiFine Entity model project")
    if wolf_model is not None and wolf_model.get("meta", {}).get("model_format") != "optifine_entity":
        fail("wolf.bbmodel must remain an OptiFine Entity model project")
    if wolf_baby_model is not None and wolf_baby_model.get("meta", {}).get("model_format") != "optifine_entity":
        fail("wolf_baby.bbmodel must remain an OptiFine Entity model project")

    embedded_texture = extract_entity_texture(model)
    baby_embedded_texture = extract_entity_texture(baby_model)
    if png_dimensions(embedded_texture, "Embedded ChristmasHat texture") != (128, 128):
        fail("Expected the embedded entity hat texture to be 128x128")
    if baby_embedded_texture != embedded_texture:
        fail("Kitten Blockbench model must use the same ChristmasHat texture as the adult model")
    if wolf_model is not None:
        if extract_entity_texture(wolf_model) != embedded_texture:
            fail("Adult wolf Blockbench model must use the same ChristmasHat texture as the cat model")
        if extract_entity_texture(wolf_baby_model) != embedded_texture:
            fail("Puppy Blockbench model must use the same ChristmasHat texture as the cat model")
    if not entity_texture_path.is_file():
        fail(f"Separate entity texture is missing: {entity_texture_path}")
    entity_texture = entity_texture_path.read_bytes()
    if embedded_texture != entity_texture:
        fail("Separate entity texture differs from the 128x128 texture embedded in ChristmasCat.bbmodel")
    if png_dimensions(entity_texture, "Entity hat texture") != (128, 128):
        fail("Expected the entity hat texture to be 128x128")

    if not item_icon_path.is_file():
        fail(f"Item icon is missing: {item_icon_path}")
    item_icon = item_icon_path.read_bytes()
    if png_dimensions(item_icon, "Item hat icon") != (32, 32):
        fail("Expected the inventory/hand icon to be 32x32")

    java_source = build_java_source(model, baby_model)
    wolf_java_source = None
    if wolf_model is not None:
        wolf_java_source = build_java_source(align_hat_group_to_head(wolf_model), wolf_baby_model)
        wolf_java_source = wolf_java_source.replace(
            "ChristmasCatHatModelData", "ChristmasWolfHatModelData"
        )
    punchy_geometry = build_punchy_geometry(model)
    namespace = assets_path / MOD_ID
    entity_target = namespace / "textures/entity/accessories/christmas_hat.png"
    icon_target = namespace / "textures/item/christmas_hat.png"
    model_target = namespace / "models/item/christmas_hat.json"
    definition_target = namespace / "items/christmas_hat.json"
    punchy_definition_target = namespace / "punchy/model_parts_items/definitions/christmas_hat.json"
    punchy_geometry_target = namespace / "punchy/model_parts_items/geo/christmas_hat.geo.json"
    java_target = java_path / Path(*JAVA_PACKAGE.split(".")) / "ChristmasCatHatModelData.java"
    wolf_java_target = java_path / Path(*JAVA_PACKAGE.split(".")) / "ChristmasWolfHatModelData.java"
    targets = [
        entity_target, icon_target, model_target, definition_target,
        punchy_definition_target, punchy_geometry_target, java_target
    ]
    if wolf_java_source is not None:
        targets.append(wolf_java_target)

    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
    entity_target.write_bytes(entity_texture)
    icon_target.write_bytes(item_icon)
    model_target.write_text(json.dumps({
        "parent": "minecraft:item/generated",
        "textures": {"layer0": f"{MOD_ID}:item/christmas_hat"},
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    definition_target.write_text(json.dumps({
        "model": {
            "type": "minecraft:model",
            "model": f"{MOD_ID}:item/christmas_hat",
        }
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    punchy_definition_target.write_text(json.dumps({
        "items": [f"{MOD_ID}:christmas_hat"],
        "geo": f"{MOD_ID}:punchy/model_parts_items/geo/christmas_hat.geo.json",
        "texture": f"{MOD_ID}:textures/entity/accessories/christmas_hat",
        "display": PUNCHY_FIRST_PERSON_DISPLAY,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    punchy_geometry_target.write_text(
        json.dumps(punchy_geometry, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    java_target.write_text(java_source, encoding="utf-8")
    if wolf_java_source is not None:
        wolf_java_target.write_text(wolf_java_source, encoding="utf-8")
    print("Generated adult/kitten cat hats, adult/puppy wolf hats and a Blockbench-converted static Punchy model")




def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--baby-model", required=True, type=Path)
    parser.add_argument("--wolf-model", required=True, type=Path)
    parser.add_argument("--wolf-baby-model", required=True, type=Path)
    parser.add_argument("--entity-texture", required=True, type=Path)
    parser.add_argument("--item-icon", required=True, type=Path)
    parser.add_argument("--assets", required=True, type=Path)
    parser.add_argument("--java", required=True, type=Path)
    args = parser.parse_args()
    generate(
        args.model, args.entity_texture, args.item_icon, args.assets, args.java, args.baby_model,
        args.wolf_model, args.wolf_baby_model
    )


if __name__ == "__main__":
    main()
