package com.den919191.christmasleaves;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Prediction;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.FlowerPotBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.BlockHitResult;

public final class ChristmasPottedFlowerBlock extends FlowerPotBlock {
    public ChristmasPottedFlowerBlock(Block flower, BlockBehaviour.Properties properties) {
        super(flower, properties);
        this.registerDefaultState(this.stateDefinition.any()
            .setValue(ChristmasMugBlock.DESIGN, MugDesign.CANDYCANE)
            .setValue(ChristmasMugBlock.HANDLE_FACING, Direction.SOUTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(ChristmasMugBlock.DESIGN, ChristmasMugBlock.HANDLE_FACING);
    }

    @Override
    protected InteractionResult useWithoutItem(
        BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hitResult
    ) {
        ItemStack flower = new ItemStack(this.getPotted());
        if (!player.addItem(flower)) player.drop(flower, false, Prediction.PREDICTED);

        BlockState emptyMug = ModBlocks.getChristmasBlock("flower_pot").defaultBlockState()
            .setValue(ChristmasMugBlock.DESIGN, state.getValue(ChristmasMugBlock.DESIGN))
            .setValue(ChristmasMugBlock.HANDLE_FACING, state.getValue(ChristmasMugBlock.HANDLE_FACING));
        level.setBlockAndUpdate(pos, emptyMug);
        level.gameEvent(player, GameEvent.BLOCK_CHANGE, pos);
        return InteractionResult.SUCCESS;
    }
}
