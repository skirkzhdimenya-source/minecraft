package com.den919191.christmasleaves;

import net.fabricmc.fabric.api.client.rendering.v1.ModelLayerRegistry;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.object.boat.BoatModel;
import net.minecraft.client.model.object.boat.RaftModel;
import net.minecraft.client.renderer.entity.BoatRenderer;
import net.minecraft.client.renderer.entity.EntityRenderers;
import net.minecraft.client.renderer.entity.RaftRenderer;
import net.minecraft.resources.Identifier;

public final class ChristmasBoatRenderers {
    private static final String[] CHEST_BOAT_WOODS = {
        "oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak"
    };

    public static void register() {
        for (String wood : CHEST_BOAT_WOODS) registerChestBoat(wood);
        ModelLayerLocation bambooLayer = new ModelLayerLocation(
            ChristmasLeaves.id("chest_boat/bamboo"), "main"
        );
        ModelLayerRegistry.registerModelLayer(bambooLayer, RaftModel::createChestRaftModel);
        EntityRenderers.register(
            ModBoatEntities.get("bamboo_chest_raft"),
            context -> new RaftRenderer(context, bambooLayer)
        );
    }

    private static void registerChestBoat(String wood) {
        Identifier modelId = wood.equals("pale_oak")
            ? Identifier.fromNamespaceAndPath("minecraft", "chest_boat/pale_oak")
            : ChristmasLeaves.id("chest_boat/" + wood);
        String layerName = wood.equals("pale_oak") ? "christmas" : "main";
        ModelLayerLocation layer = new ModelLayerLocation(modelId, layerName);
        ModelLayerRegistry.registerModelLayer(layer, BoatModel::createChestBoatModel);
        EntityRenderers.register(
            ModBoatEntities.get(wood + "_chest_boat"),
            context -> new BoatRenderer(context, layer)
        );
    }

    private ChristmasBoatRenderers() {
    }
}
