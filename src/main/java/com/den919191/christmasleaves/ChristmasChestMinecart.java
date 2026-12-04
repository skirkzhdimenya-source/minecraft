package com.den919191.christmasleaves;

import net.minecraft.core.Direction;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.vehicle.minecart.MinecartChest;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.state.BlockState;

public final class ChristmasChestMinecart extends MinecartChest {
    public ChristmasChestMinecart(EntityType<? extends MinecartChest> type, Level level) {
        super(type, level);
    }

    @Override
    protected Item getDropItem() {
        return christmasMinecartItem();
    }

    @Override
    public ItemStack getPickResult() {
        return new ItemStack(christmasMinecartItem());
    }

    @Override
    public BlockState getDefaultDisplayBlockState() {
        Block christmasChest = ModBlocks.getChristmasBlock("chest");
        Block displayBlock = christmasChest == null ? Blocks.CHEST : christmasChest;
        return displayBlock.defaultBlockState().setValue(ChestBlock.FACING, Direction.NORTH);
    }

    private static Item christmasMinecartItem() {
        Item item = ModItems.getChristmasItem("chest_minecart");
        return item == null ? Items.CHEST_MINECART : item;
    }
}
