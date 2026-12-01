package com.den919191.christmasleaves;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.EnumSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import net.minecraft.client.model.Model;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.core.Direction;

public final class ChristmasShulkerBoxModel extends Model<Float> {
    private final ModelPart lid;

    public ChristmasShulkerBoxModel() {
        this(createRoot());
    }

    private ChristmasShulkerBoxModel(ModelPart root) {
        super(root, RenderTypes::entityCutout);
        this.lid = root.getChild("lid");
    }

    @Override
    public void setupAnim(Float progress) {
        float open = progress == null ? 0.0F : progress;
        this.root().getChild("base").setPos(0.0F, 24.0F, 0.0F);
        this.lid.setPos(0.0F, 24.0F - open * 8.0F, 0.0F);
        this.lid.xRot = 0.0F;
        this.lid.yRot = (float) Math.toRadians(270.0F * open);
        this.lid.zRot = 0.0F;
        setBowPose("bow1", 0.0F, -17.0F, 3.0F, -20.0F, 0.0F, 0.0F);
        setBowPose("bow2", -3.0F, -17.0F, 0.0F, -20.0F, 90.0F, 0.0F);
        setBowPose("bow3", 0.0F, -17.0F, -3.0F, 160.0F, 0.0F, 180.0F);
        setBowPose("bow4", 3.0F, -17.0F, 0.0F, 0.0F, -90.0F, -20.0F);
    }

    private void setBowPose(
        String name, float x, float y, float z,
        float xRot, float yRot, float zRot
    ) {
        ModelPart part = this.lid.getChild(name);
        part.setPos(x, y, z);
        part.setRotation(
            (float) Math.toRadians(xRot),
            (float) Math.toRadians(yRot),
            (float) Math.toRadians(zRot)
        );
    }

    private static ModelPart createRoot() {
        ModelPart base = new ModelPart(
            customBox(-7.0F, -11.0F, -7.0F, 14.0F, 11.0F, 14.0F, uv(
                Direction.NORTH, 17, 41, 31, 52,
                Direction.EAST, 1, 41, 15, 52,
                Direction.SOUTH, 49, 41, 63, 52,
                Direction.WEST, 33, 41, 47, 52,
                Direction.UP, 31, 43, 17, 29,
                Direction.DOWN, 47, 29, 33, 43
            )),
            Map.of()
        );
        base.setPos(0.0F, 24.0F, 0.0F);

        ModelPart bow1 = ribbonPart(0.0F, -17.0F, 3.0F, -20.0F, 0.0F, 0.0F, -2.0F, -2.0F, -2.0F, 4.0F, 3.0F, 5.0F);
        ModelPart bow2 = ribbonPart(-3.0F, -17.0F, 0.0F, -20.0F, 90.0F, 0.0F, -2.0F, -1.75F, -3.0F, 4.0F, 3.0F, 5.0F);
        ModelPart bow3 = ribbonPart(0.0F, -17.0F, -3.0F, 160.0F, 0.0F, 180.0F, -2.0F, -2.0F, -2.0F, 4.0F, 3.0F, 5.0F);
        ModelPart bow4 = ribbonPart(3.0F, -17.0F, 0.0F, 0.0F, -90.0F, -20.0F, -2.0F, -1.75F, -3.0F, 4.0F, 3.0F, 5.0F);

        ModelPart lid = new ModelPart(
            customBox(-8.0F, -16.0F, -8.0F, 16.0F, 5.0F, 16.0F, uv(
                Direction.NORTH, 16, 16, 32, 21,
                Direction.EAST, 0, 16, 16, 21,
                Direction.SOUTH, 48, 16, 64, 21,
                Direction.WEST, 32, 16, 48, 21,
                Direction.UP, 32, 16, 16, 0,
                Direction.DOWN, 32, 28, 16, 44
            )),
            Map.of("bow1", bow1, "bow2", bow2, "bow3", bow3, "bow4", bow4)
        );
        lid.setPos(0.0F, 24.0F, 0.0F);

        return new ModelPart(List.of(), Map.of("base", base, "lid", lid));
    }

    private static ModelPart ribbonPart(
        float x, float y, float z,
        float xRot, float yRot, float zRot,
        float minX, float minY, float minZ,
        float width, float height, float depth
    ) {
        ModelPart part = new ModelPart(
            List.of(new ModelPart.Cube(
                46, 56, minX, minY, minZ, width, height, depth,
                0.0F, 0.0F, 0.0F, false, 64.0F, 64.0F, EnumSet.allOf(Direction.class)
            )),
            Map.of()
        );
        part.setPos(x, y, z);
        part.setRotation(
            (float) Math.toRadians(xRot),
            (float) Math.toRadians(yRot),
            (float) Math.toRadians(zRot)
        );
        return part;
    }

    private static List<ModelPart.Cube> customBox(
        float x, float y, float z,
        float width, float height, float depth,
        Map<Direction, float[]> faceUvs
    ) {
        List<ModelPart.Cube> result = new ArrayList<>();
        for (Map.Entry<Direction, float[]> entry : faceUvs.entrySet()) {
            Direction face = entry.getKey();
            ModelPart.Cube cube = new ModelPart.Cube(
                0, 0, x, y, z, width, height, depth,
                0.0F, 0.0F, 0.0F, false, 64.0F, 64.0F, Set.of(face)
            );
            ModelPart.Polygon original = cube.polygons[0];
            float[] uv = entry.getValue();
            cube.polygons[0] = new ModelPart.Polygon(
                original.vertices(), uv[0], uv[1], uv[2], uv[3],
                64.0F, 64.0F, false, face
            );
            result.add(cube);
        }
        return result;
    }

    private static Map<Direction, float[]> uv(Object... values) {
        Map<Direction, float[]> result = new EnumMap<>(Direction.class);
        for (int i = 0; i < values.length; i += 5) {
            Direction face = (Direction) values[i];
            result.put(face, new float[] {
                ((Number) values[i + 1]).floatValue(),
                ((Number) values[i + 2]).floatValue(),
                ((Number) values[i + 3]).floatValue(),
                ((Number) values[i + 4]).floatValue()
            });
        }
        return result;
    }
}
