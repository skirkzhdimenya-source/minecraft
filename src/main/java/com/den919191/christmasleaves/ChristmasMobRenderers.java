package com.den919191.christmasleaves;

import net.fabricmc.fabric.api.client.rendering.v1.ModelLayerRegistry;
import net.minecraft.client.model.animal.bee.AdultBeeModel;
import net.minecraft.client.model.animal.golem.IronGolemModel;
import net.minecraft.client.model.animal.pig.PigModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.AdultAndBabyModelPair;
import net.minecraft.world.entity.animal.pig.PigVariant;
import com.den919191.christmasleaves.mixin.PigRendererAccessor;
import java.util.Map;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.monster.creeper.CreeperModel;
import net.minecraft.client.model.monster.shulker.ShulkerModel;
import net.minecraft.client.renderer.entity.EntityRenderers;
import net.minecraft.client.renderer.entity.WitchRenderer;
import net.minecraft.client.renderer.entity.IronGolemRenderer;
import net.minecraft.client.renderer.entity.PigRenderer;
import net.minecraft.client.renderer.entity.EndermanRenderer;
import net.minecraft.client.renderer.entity.SlimeRenderer;
import net.minecraft.client.renderer.entity.BeeRenderer;
import net.minecraft.client.renderer.entity.CreeperRenderer;
import net.minecraft.client.renderer.entity.ShulkerRenderer;
import net.minecraft.client.renderer.entity.state.WitchRenderState;
import net.minecraft.client.renderer.entity.state.PigRenderState;
import net.minecraft.client.renderer.entity.state.EndermanRenderState;
import net.minecraft.client.renderer.entity.state.SlimeRenderState;
import net.minecraft.client.renderer.entity.state.BeeRenderState;
import net.minecraft.client.renderer.entity.state.CreeperRenderState;
import net.minecraft.client.renderer.entity.state.IronGolemRenderState;
import net.minecraft.client.renderer.entity.state.ShulkerRenderState;
import net.minecraft.resources.Identifier;

public final class ChristmasMobRenderers {
    private static final ModelLayerLocation PIG_LAYER = new ModelLayerLocation(ChristmasLeaves.id("pig"), "main");
    private static final ModelLayerLocation PIG_BABY_LAYER = new ModelLayerLocation(ChristmasLeaves.id("pig"), "baby");
    private static final ModelLayerLocation IRON_GOLEM_LAYER = new ModelLayerLocation(ChristmasLeaves.id("iron_golem"), "main");
    private static final ModelLayerLocation BEE_LAYER = new ModelLayerLocation(ChristmasLeaves.id("bee"), "main");
    private static final ModelLayerLocation CREEPER_LAYER = new ModelLayerLocation(ChristmasLeaves.id("creeper"), "main");
    private static final ModelLayerLocation SHULKER_LAYER = new ModelLayerLocation(ChristmasLeaves.id("shulker"), "main");

    public static void register() {
        ModelLayerRegistry.registerModelLayer(PIG_LAYER,
            () -> ChristmasPigModel.createChristmasBodyLayer(new CubeDeformation(0.0F)));
        ModelLayerRegistry.registerModelLayer(PIG_BABY_LAYER,
            () -> ChristmasPigModel.createBabyBodyLayer(new CubeDeformation(0.0F)));
        ModelLayerRegistry.registerModelLayer(IRON_GOLEM_LAYER, IronGolemModel::createBodyLayer);
        ModelLayerRegistry.registerModelLayer(BEE_LAYER, AdultBeeModel::createBodyLayer);
        ModelLayerRegistry.registerModelLayer(CREEPER_LAYER,
            () -> CreeperModel.createBodyLayer(new CubeDeformation(0.0F)));
        ModelLayerRegistry.registerModelLayer(SHULKER_LAYER, ShulkerModel::createBodyLayer);
        EntityRenderers.register(ModChristmasMobs.WITCH, ChristmasWitchRenderer::new);
        EntityRenderers.register(ModChristmasMobs.IRON_GOLEM, ChristmasIronGolemRenderer::new);
        EntityRenderers.register(ModChristmasMobs.PIG, ChristmasPigRenderer::new);
        EntityRenderers.register(ModChristmasMobs.ENDERMAN, ChristmasEndermanRenderer::new);
        EntityRenderers.register(ModChristmasMobs.SLIME, ChristmasSlimeRenderer::new);
        EntityRenderers.register(ModChristmasMobs.BEE, ChristmasBeeRenderer::new);
        EntityRenderers.register(ModChristmasMobs.CREEPER, ChristmasCreeperRenderer::new);
        EntityRenderers.register(ModChristmasMobs.SHULKER, ChristmasShulkerRenderer::new);
    }

    private static final class ChristmasPigModel extends PigModel {
        private ChristmasPigModel(ModelPart root) {
            super(root);
        }

        private static LayerDefinition createChristmasBodyLayer(CubeDeformation deformation) {
            return LayerDefinition.create(createBasePigModel(deformation), 64, 32);
        }

        private static LayerDefinition createBabyBodyLayer(CubeDeformation deformation) {
            return createChristmasBodyLayer(deformation).apply(PigModel.BABY_TRANSFORMER);
        }
    }

    private static Identifier remap(Identifier original) {
        return ChristmasLeaves.id(original.getPath());
    }

    private static final class ChristmasWitchRenderer extends WitchRenderer {
        private ChristmasWitchRenderer(net.minecraft.client.renderer.entity.EntityRendererProvider.Context c) { super(c); }
        @Override public Identifier getTextureLocation(WitchRenderState state) {
            return ChristmasLeaves.id("textures/entity/witch.png");
        }
    }
    private static final class ChristmasIronGolemRenderer extends IronGolemRenderer {
        private ChristmasIronGolemRenderer(net.minecraft.client.renderer.entity.EntityRendererProvider.Context c) {
            super(c);
            this.model = new IronGolemModel(c.bakeLayer(IRON_GOLEM_LAYER));
        }
        @Override public Identifier getTextureLocation(IronGolemRenderState state) {
            return ChristmasLeaves.id("textures/entity/iron_golem/iron_golem.png");
        }
    }
    private static final class ChristmasPigRenderer extends PigRenderer {
        private ChristmasPigRenderer(net.minecraft.client.renderer.entity.EntityRendererProvider.Context c) {
            super(c);
            PigRendererAccessor accessor = (PigRendererAccessor) (Object) this;
            accessor.christmas$setModels(Map.of(
                PigVariant.ModelType.NORMAL, new AdultAndBabyModelPair<>(
                    new ChristmasPigModel(c.bakeLayer(PIG_LAYER)),
                    new ChristmasPigModel(c.bakeLayer(PIG_BABY_LAYER))
                ),
                PigVariant.ModelType.COLD, new AdultAndBabyModelPair<>(
                    new ChristmasPigModel(c.bakeLayer(PIG_LAYER)),
                    new ChristmasPigModel(c.bakeLayer(PIG_BABY_LAYER))
                )
            ));
            this.model = new ChristmasPigModel(c.bakeLayer(PIG_LAYER));
        }
        @Override public Identifier getTextureLocation(PigRenderState state) {
            return ChristmasLeaves.id("textures/entity/pig/pig.png");
        }
    }
    private static final class ChristmasEndermanRenderer extends EndermanRenderer {
        private ChristmasEndermanRenderer(net.minecraft.client.renderer.entity.EntityRendererProvider.Context c) { super(c); }
        @Override public Identifier getTextureLocation(EndermanRenderState state) {
            return ChristmasLeaves.id("textures/entity/enderman/enderman.png");
        }
    }
    private static final class ChristmasSlimeRenderer extends SlimeRenderer {
        private ChristmasSlimeRenderer(net.minecraft.client.renderer.entity.EntityRendererProvider.Context c) { super(c); }
        @Override public Identifier getTextureLocation(SlimeRenderState state) {
            return ChristmasLeaves.id("textures/entity/slime/slime.png");
        }
    }
    private static final class ChristmasBeeRenderer extends BeeRenderer {
        private ChristmasBeeRenderer(net.minecraft.client.renderer.entity.EntityRendererProvider.Context c) {
            super(c);
            this.model = new AdultBeeModel(c.bakeLayer(BEE_LAYER));
        }
        @Override public Identifier getTextureLocation(BeeRenderState state) {
            return remap(super.getTextureLocation(state));
        }
    }
    private static final class ChristmasCreeperRenderer extends CreeperRenderer {
        private ChristmasCreeperRenderer(net.minecraft.client.renderer.entity.EntityRendererProvider.Context c) {
            super(c);
            this.model = new CreeperModel(c.bakeLayer(CREEPER_LAYER));
        }
        @Override public Identifier getTextureLocation(CreeperRenderState state) {
            return ChristmasLeaves.id("textures/entity/creeper/creeper.png");
        }
    }
    private static final class ChristmasShulkerRenderer extends ShulkerRenderer {
        private ChristmasShulkerRenderer(net.minecraft.client.renderer.entity.EntityRendererProvider.Context c) {
            super(c);
            this.model = new ShulkerModel(c.bakeLayer(SHULKER_LAYER));
        }
        @Override public Identifier getTextureLocation(ShulkerRenderState state) {
            return remap(super.getTextureLocation(state));
        }
    }

    private ChristmasMobRenderers() {
    }
}
