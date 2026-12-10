package com.den919191.christmasleaves;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.equipment.Equippable;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.BoatItem;
import net.minecraft.world.item.MinecartItem;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.vehicle.boat.AbstractBoat;
import net.minecraft.world.entity.vehicle.minecart.AbstractMinecart;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class ModItems {
    private static final Logger LOGGER = LoggerFactory.getLogger(ChristmasLeaves.MOD_ID);
    private static final Map<String, Item> ITEMS = new LinkedHashMap<>();
    public static Item CHRISTMAS_HAT = Items.AIR;

    public static final String[] CLONED_ITEMS = {
        "bundle", "white_bundle", "orange_bundle", "magenta_bundle", "light_blue_bundle", "yellow_bundle",
        "lime_bundle", "pink_bundle", "gray_bundle", "light_gray_bundle", "cyan_bundle", "purple_bundle",
        "blue_bundle", "brown_bundle", "green_bundle", "red_bundle", "black_bundle",
        "oak_chest_boat", "spruce_chest_boat", "birch_chest_boat", "jungle_chest_boat", "acacia_chest_boat",
        "dark_oak_chest_boat", "mangrove_chest_boat", "cherry_chest_boat", "pale_oak_chest_boat", "bamboo_chest_raft",
        "elytra", "chest_minecart", "cocoa_beans", "cookie", "magma_cream", "slime_ball", "slime_spawn_egg"
    };

    public static void initialize() {
        for (String id : CLONED_ITEMS) registerVanillaItem(id);
        registerChristmasHat();
    }

    public static Map<String, Item> allItems() {
        return Collections.unmodifiableMap(ITEMS);
    }

    public static void addCustomItem(String id, Item item) {
        ITEMS.put(id, item);
    }

    public static Item getChristmasItem(String vanillaId) {
        if ("cocoa_beans".equals(vanillaId)) {
            return ModBlocks.getChristmasBlockItem("cocoa");
        }
        return ITEMS.get(vanillaId);
    }

    private static void registerVanillaItem(String vanillaId) {
        if (ITEMS.containsKey(vanillaId)) return;
        Item original = BuiltInRegistries.ITEM.getValue(Identifier.fromNamespaceAndPath("minecraft", vanillaId));
        if (original == null || original == Items.AIR) {
            LOGGER.warn("Skipping missing vanilla item {}", vanillaId);
            return;
        }

        try {
            Identifier id = ChristmasLeaves.id("christmas_" + vanillaId);
            if ("cocoa_beans".equals(vanillaId)) {
                Item existing = BuiltInRegistries.ITEM.getValue(id);
                if (existing != null && existing != Items.AIR
                    && existing == ModBlocks.getChristmasBlockItem("cocoa")) {
                    LOGGER.info("Reusing the Christmas cocoa block item as the only Christmas cocoa beans item");
                    return;
                }
            }
            ResourceKey<Item> itemKey = ResourceKey.create(BuiltInRegistries.ITEM.key(), id);
            Item.Properties properties = ItemCloner.copyProperties(original, itemKey);
            EntityType<? extends AbstractBoat> boatType = ModBoatEntities.get(vanillaId);
            EntityType<? extends AbstractMinecart> minecartType = ModMinecartEntities.get(vanillaId);
            Item copy;
            if ("slime_spawn_egg".equals(vanillaId)) {
                properties.spawnEgg(ModChristmasMobs.SLIME);
                copy = new net.minecraft.world.item.SpawnEggItem(properties);
            } else if (boatType != null && original instanceof BoatItem) {
                copy = new BoatItem(boatType, properties);
            } else if (minecartType != null && original instanceof MinecartItem) {
                copy = new MinecartItem(minecartType, properties);
            } else {
                copy = (Item) ConstructorCloner.clone(original.getClass(), original, Item.Properties.class, properties, null);
            }
            Registry.register(BuiltInRegistries.ITEM, itemKey, copy);
            ITEMS.put(vanillaId, copy);
            LOGGER.info("Registered Christmas copy of item {}", vanillaId);
        } catch (RuntimeException exception) {
            LOGGER.error("Could not register Christmas copy of item {}; leaving it out instead of crashing the game", vanillaId, exception);
        }
    }

    private static void registerChristmasHat() {
        Identifier id = ChristmasLeaves.id("christmas_hat");
        ResourceKey<Item> itemKey = ResourceKey.create(BuiltInRegistries.ITEM.key(), id);
        Item.Properties properties = new Item.Properties()
            .setId(itemKey)
            .stacksTo(1)
            .component(
                DataComponents.EQUIPPABLE,
                Equippable.builder(EquipmentSlot.HEAD)
                    .setAllowedEntities(
                        BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.fromNamespaceAndPath("minecraft", "cat")),
                        BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.fromNamespaceAndPath("minecraft", "wolf"))
                    )
                    .setDispensable(false)
                    .setSwappable(false)
                    .setDamageOnHurt(false)
                    .setEquipOnInteract(false)
                    .setCanBeSheared(true)
                    .build()
            );
        CHRISTMAS_HAT = Registry.register(
            BuiltInRegistries.ITEM,
            itemKey,
            new ChristmasHatItem(properties)
        );
        ITEMS.put("christmas_hat", CHRISTMAS_HAT);
        LOGGER.info("Registered the wearable Christmas hat for cats and wolves");
    }

    private ModItems() {
    }
}
