package com.den919191.christmasleaves;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public final class ChristmasGarlandContinuationBlock extends HorizontalDirectionalBlock {
    public static final IntegerProperty OFFSET = IntegerProperty.create("offset", 0, 6);
    public static final BooleanProperty REAR_AIR = BooleanProperty.create("rear_air");

    public ChristmasGarlandContinuationBlock(BlockBehaviour.Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any()
            .setValue(FACING, Direction.NORTH)
            .setValue(OFFSET, 0)
            .setValue(REAR_AIR, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, OFFSET, REAR_AIR);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState parent = context.getLevel().getBlockState(context.getClickedPos().above());
        if (!ChristmasGarlandBlock.supportsContinuation(parent)) return null;
        Direction facing = parent.getValue(FACING);
        return this.defaultBlockState()
            .setValue(FACING, facing)
            .setValue(OFFSET, ChristmasGarlandBlock.continuationOffset(parent))
            .setValue(REAR_AIR, isRearAir(context.getLevel(), context.getClickedPos(), facing));
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return ChristmasGarlandBlock.getGarlandShape(state.getValue(FACING), state.getValue(OFFSET) >= 3);
    }

    @Override
    public void spawnDestroyByEntityParticles(Level level, Entity entity, BlockPos pos, BlockState state) {
        ChristmasGarlandBlock.spawnGarlandParticles(level, pos, entity);
    }

    @Override
    public void spawnDestroyParticles(Level level, BlockPos pos, BlockState state) {
        ChristmasGarlandBlock.spawnGarlandParticles(level, pos, null);
    }

    @Override
    public boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return ChristmasGarlandBlock.supportsContinuation(level.getBlockState(pos.above()));
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks,
                                     BlockPos pos, Direction directionToNeighbour, BlockPos neighbourPos,
                                     BlockState neighbourState, RandomSource random) {
        BlockState updated = super.updateShape(
            state, level, ticks, pos, directionToNeighbour, neighbourPos, neighbourState, random
        );
        BlockState parent = level.getBlockState(pos.above());
        if (!ChristmasGarlandBlock.supportsContinuation(parent)) {
            return Blocks.AIR.defaultBlockState();
        }
        Direction facing = parent.getValue(FACING);
        return updated
            .setValue(FACING, facing)
            .setValue(OFFSET, ChristmasGarlandBlock.continuationOffset(parent))
            .setValue(REAR_AIR, isRearAir(level, pos, facing));
    }

    private static boolean isRearAir(LevelReader level, BlockPos pos, Direction facing) {
        return level.getBlockState(pos.relative(facing.getOpposite())).isAir();
    }
}
