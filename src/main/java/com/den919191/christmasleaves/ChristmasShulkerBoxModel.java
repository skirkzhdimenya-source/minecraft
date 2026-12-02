package com.den919191.christmasleaves;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.EnumSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.Model;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.core.Direction;
import org.joml.Matrix4f;
import org.joml.Vector3f;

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
        super.setupAnim(progress);
        float open = progress == null ? 0.0F : progress;
        this.root().getChild("base").setPos(0.0F, 24.0F, 0.0F);
        this.lid.setPos(0.0F, 24.0F - open * 8.0F, 0.0F);
        this.lid.xRot = 0.0F;
        this.lid.yRot = (float) Math.toRadians(270.0F * open);
        this.lid.zRot = 0.0F;
        setBowPose("bow1", 0.0F, -17.0F, 3.0F, 20.0F, 0.0F, 0.0F);
        setBowPose("bow2", -3.0F, -17.0F, 0.0F, 20.0F, -90.0F, 0.0F);
        setBowPose("bow3", 0.0F, -17.0F, -3.0F, -160.0F, 0.0F, 180.0F);
        setBowPose("bow4", 3.0F, -17.0F, 0.0F, 0.0F, 90.0F, -20.0F);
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

        ModelPart bow1 = ribbonPart(0.0F, -17.0F, 3.0F, 20.0F, 0.0F, 0.0F, -2.0F, -1.0F, -2.0F, 4.0F, 3.0F, 5.0F);
        ModelPart bow2 = ribbonPart(-3.0F, -17.0F, 0.0F, 20.0F, -90.0F, 0.0F, -2.0F, -1.25F, -3.0F, 4.0F, 3.0F, 5.0F);
        ModelPart bow3 = ribbonPart(0.0F, -17.0F, -3.0F, -160.0F, 0.0F, 180.0F, -2.0F, -1.0F, -2.0F, 4.0F, 3.0F, 5.0F);
        ModelPart bow4 = ribbonPart(3.0F, -17.0F, 0.0F, 0.0F, 90.0F, -20.0F, -2.0F, -1.25F, -3.0F, 4.0F, 3.0F, 5.0F);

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
            List.of(new CemTexturedCube(minX, minY, minZ, width, height, depth)),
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
            float[] uv = entry.getValue();

            result.add(new CemFaceCube(
                x, y, z, width, height, depth,
                renderFace, vertices, uv
            ));
        }
        return result;
    }

    /**
     * CEM cube path shared by custom-UV faces and texture-offset ribbon boxes.
     *
     * Sodium snapshots ModelPart.Cube constructor arguments into ModelCuboid.
     * Rendering the retained ModelPart polygons here keeps both CEM cube types
     * on the same path used by EMF instead of mixing Sodium's baked cuboids
     * with the custom CEM geometry.
     */
    private abstract static class CemCube extends ModelPart.Cube {
        private CemCube(
            int u, int v,
            float x, float y, float z,
            float width, float height, float depth,
            Set<Direction> visibleFaces
        ) {
            super(
                u, v, x, y, z, width, height, depth,
                0.0F, 0.0F, 0.0F, false, 64.0F, 64.0F, visibleFaces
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
                float nx = normal.x();
                float ny = normal.y();
                float nz = normal.z();

                for (ModelPart.Vertex vertex : polygon.vertices()) {
                    Vector3f position = matrix.transformPosition(
                        vertex.worldX(), vertex.worldY(), vertex.worldZ(), scratch
                    );
                    builder.addVertex(
                        position.x(), position.y(), position.z(),
                        color, vertex.u(), vertex.v(),
                        overlayCoords, lightCoords, nx, ny, nz
                    );
                }
            }
        }
    }

    private static final class CemFaceCube extends CemCube {
        private CemFaceCube(
            float x, float y, float z,
            float width, float height, float depth,
            Direction renderFace,
            ModelPart.Vertex[] vertices,
            float[] uv
        ) {
            super(0, 0, x, y, z, width, height, depth, Set.of(renderFace));
            this.polygons[0] = new ModelPart.Polygon(
                vertices, uv[0], uv[1], uv[2], uv[3],
                64.0F, 64.0F, false, renderFace
            );
        }
    }

    private static final class CemTexturedCube extends CemCube {
        private CemTexturedCube(
            float x, float y, float z,
            float width, float height, float depth
        ) {
            super(46, 56, x, y, z, width, height, depth, EnumSet.allOf(Direction.class));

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

            float u0 = 46.0F;
            float u1 = u0 + depth;
            float u2 = u1 + width;
            float u3 = u2 + width;
            float u4 = u3 + depth;
            float u5 = u4 + width;
            float v0u = 56.0F;
            float v1u = v0u + depth;
            float v2u = v1u + height;

            this.polygons[0] = new ModelPart.Polygon(
                new ModelPart.Vertex[]{v5, v4, v0, v1},
                u1, v0u, u2, v1u, 64.0F, 64.0F, false, Direction.DOWN
            );
            this.polygons[1] = new ModelPart.Polygon(
                new ModelPart.Vertex[]{v2, v3, v7, v6},
                u2, v1u, u3, v0u, 64.0F, 64.0F, false, Direction.UP
            );
            this.polygons[2] = new ModelPart.Polygon(
                new ModelPart.Vertex[]{v0, v4, v7, v3},
                u1, v1u, u0, v2u, 64.0F, 64.0F, false, Direction.WEST
            );
            this.polygons[3] = new ModelPart.Polygon(
                new ModelPart.Vertex[]{v1, v0, v3, v2},
                u1, v1u, u2, v2u, 64.0F, 64.0F, false, Direction.NORTH
            );
            this.polygons[4] = new ModelPart.Polygon(
                new ModelPart.Vertex[]{v5, v1, v2, v6},
                u2, v1u, u4, v2u, 64.0F, 64.0F, false, Direction.EAST
            );
            this.polygons[5] = new ModelPart.Polygon(
                new ModelPart.Vertex[]{v4, v5, v6, v7},
                u4, v1u, u5, v2u, 64.0F, 64.0F, false, Direction.SOUTH
            );
        }
    }

    private static ModelPart.Vertex vertex(float x, float y, float z) {
        return new ModelPart.Vertex(x, y, z, 0.0F, 0.0F);
    }

    private static Direction renderFace(Direction cemFace) {
        // Match EMF's custom-UV CEM cuboid constructor exactly.
        // UV west is emitted on the east-facing polygon; UV east on west.
        return switch (cemFace) {
            case UP -> Direction.DOWN;
            case DOWN -> Direction.UP;
            case WEST -> Direction.EAST;
            case EAST -> Direction.WEST;
            default -> cemFace;
        };
    }

    private static ModelPart.Vertex[] faceVertices(
        Direction cemFace,
        ModelPart.Vertex v0, ModelPart.Vertex v1,
        ModelPart.Vertex v2, ModelPart.Vertex v3,
        ModelPart.Vertex v4, ModelPart.Vertex v5,
        ModelPart.Vertex v6, ModelPart.Vertex v7
    ) {
        return switch (cemFace) {
            case UP -> new ModelPart.Vertex[]{v0, v1, v5, v4};
            case DOWN -> new ModelPart.Vertex[]{v7, v6, v2, v3};
            case WEST -> new ModelPart.Vertex[]{v5, v1, v2, v6};
            case NORTH -> new ModelPart.Vertex[]{v1, v0, v3, v2};
            case EAST -> new ModelPart.Vertex[]{v0, v4, v7, v3};
            case SOUTH -> new ModelPart.Vertex[]{v4, v5, v6, v7};
        };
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
