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


def build_java_source(model):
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
    )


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


def generate(model_path, entity_texture_path, item_icon_path, assets_path, java_path):
    model_path = Path(model_path)
    entity_texture_path = Path(entity_texture_path)
    item_icon_path = Path(item_icon_path)
    assets_path = Path(assets_path)
    java_path = Path(java_path)

    model = json.loads(model_path.read_text(encoding="utf-8"))
    if model.get("meta", {}).get("model_format") != "optifine_entity":
        fail("ChristmasCat.bbmodel must remain an OptiFine Entity model project")
    embedded_texture = extract_entity_texture(model)
    if png_dimensions(embedded_texture, "Embedded ChristmasHat texture") != (128, 128):
        fail("Expected the embedded entity hat texture to be 128x128")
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

    java_source = build_java_source(model)
    namespace = assets_path / MOD_ID
    entity_target = namespace / "textures/entity/accessories/christmas_hat.png"
    icon_target = namespace / "textures/item/christmas_hat.png"
    model_target = namespace / "models/item/christmas_hat.json"
    definition_target = namespace / "items/christmas_hat.json"
    java_target = java_path / Path(*JAVA_PACKAGE.split(".")) / "ChristmasCatHatModelData.java"

    for target in (entity_target, icon_target, model_target, definition_target, java_target):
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
    java_target.write_text(java_source, encoding="utf-8")
    print("Generated cat hat item assets and model data (7 Blockbench cubes, 42 custom-UV faces)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, type=Path)
    parser.add_argument("--entity-texture", required=True, type=Path)
    parser.add_argument("--item-icon", required=True, type=Path)
    parser.add_argument("--assets", required=True, type=Path)
    parser.add_argument("--java", required=True, type=Path)
    args = parser.parse_args()
    generate(args.model, args.entity_texture, args.item_icon, args.assets, args.java)


if __name__ == "__main__":
    main()
