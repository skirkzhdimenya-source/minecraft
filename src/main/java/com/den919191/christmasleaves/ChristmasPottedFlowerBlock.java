package com.den919191.christmasleaves;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Prediction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public final class ChristmasPottedFlowerBlock extends Block {
    private static final VoxelShape SHAPE = Block.column(6.0, 0.0, 6.0);
    private final Block flower;

    public ChristmasPottedFlowerBlock(Block flower, BlockBehaviour.Properties properties) {
        super(properties);
        this.flower = flower;
        this.registerDefaultState(this.stateDefinition.any()
            .setValue(ChristmasMugBlock.DESIGN, MugDesign.CANDYCANE)
            .setValue(ChristmasMugBlock.HANDLE_FACING, Direction.SOUTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(ChristmasMugBlock.DESIGN, ChristmasMugBlock.HANDLE_FACING);
    }

    @Override
    protected VoxelShape getShape(
        BlockState state, BlockGetter level, BlockPos pos, CollisionContext context
    ) {
        return SHAPE;
    }

    @Override
    protected InteractionResult useWithoutItem(
        BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hitResult
    ) {
        ItemStack flowerStack = new ItemStack(this.flower);
        if (!player.addItem(flowerStack)) player.drop(flowerStack, false, Prediction.PREDICTED);

        BlockState emptyMug = ModBlocks.getChristmasBlock("flower_pot").defaultBlockState()
            .setValue(ChristmasMugBlock.DESIGN, state.getValue(ChristmasMugBlock.DESIGN))
            .setValue(ChristmasMugBlock.HANDLE_FACING, state.getValue(ChristmasMugBlock.HANDLE_FACING));
        level.setBlockAndUpdate(pos, emptyMug);
        level.gameEvent(player, GameEvent.BLOCK_CHANGE, pos);
        return InteractionResult.SUCCESS;
    }

    @Override
    protected ItemStack getCloneItemStack(
        LevelReader level, BlockPos pos, BlockState state, boolean includeData
    ) {
        return new ItemStack(this.flower);
    }

    @Override
    protected BlockState updateShape(
        BlockState state,
        LevelReader level,
        ScheduledTickAccess ticks,
        BlockPos pos,
        Direction directionToNeighbour,
        BlockPos neighbourPos,
        BlockState neighbourState,
        RandomSource random
    ) {
        return directionToNeighbour == Direction.DOWN && !state.canSurvive(level, pos)
            ? Blocks.AIR.defaultBlockState()
            : super.updateShape(state, level, ticks, pos, directionToNeighbour, neighbourPos, neighbourState, random);
    }

    @Override
    protected boolean isPathfindable(
        BlockState state, net.minecraft.world.level.pathfinder.PathComputationType type
    ) {
        return false;
    }
}
