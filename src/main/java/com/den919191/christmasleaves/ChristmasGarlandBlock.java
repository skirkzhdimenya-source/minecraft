package com.den919191.christmasleaves;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.redstone.Orientation;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

public final class ChristmasGarlandBlock extends HorizontalDirectionalBlock {
    public static final BooleanProperty OUTER_CORNER = BooleanProperty.create("outer_corner");

    private static final double MIN_Y = 2.75D / 16.0D;
    private static final double THICKNESS = 2.0D / 16.0D;

    private static final VoxelShape EAST_SHAPE = Shapes.box(0.0D, MIN_Y, 0.0D, THICKNESS, 1.0D, 1.0D);
    private static final VoxelShape SOUTH_SHAPE = Shapes.box(0.0D, MIN_Y, 0.0D, 1.0D, 1.0D, THICKNESS);
    private static final VoxelShape WEST_SHAPE = Shapes.box(1.0D - THICKNESS, MIN_Y, 0.0D, 1.0D, 1.0D, 1.0D);
    private static final VoxelShape NORTH_SHAPE = Shapes.box(0.0D, MIN_Y, 1.0D - THICKNESS, 1.0D, 1.0D, 1.0D);

    public ChristmasGarlandBlock(BlockBehaviour.Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any()
            .setValue(FACING, Direction.NORTH)
            .setValue(OUTER_CORNER, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, OUTER_CORNER);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction facing = context.getHorizontalDirection().getOpposite();
        return this.defaultBlockState()
            .setValue(FACING, facing)
            .setValue(OUTER_CORNER, false);
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        super.setPlacedBy(level, pos, state, placer, stack);
        level.updateNeighborsAt(getSupportPos(pos, state), this);
    }

    @Override
    protected void neighborChanged(
        BlockState state,
        Level level,
        BlockPos pos,
        Block block,
        Orientation orientation,
        boolean movedByPiston
    ) {
        super.neighborChanged(state, level, pos, block, orientation, movedByPiston);
        BlockState current = level.getBlockState(pos);
        if (!current.is(this)) return;
        BlockState updated = current.setValue(OUTER_CORNER, hasOuterCorner(level, pos, current));
        if (!updated.equals(current)) level.setBlock(pos, updated, Block.UPDATE_CLIENTS);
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
        BlockState updated = super.updateShape(
            state, level, ticks, pos, directionToNeighbour, neighbourPos, neighbourState, random
        );
        return updated.setValue(OUTER_CORNER, hasOuterCorner(level, pos, updated));
    }

    @Override
    protected void affectNeighborsAfterRemoval(
        BlockState state,
        ServerLevel level,
        BlockPos pos,
        boolean movedByPiston
    ) {
        super.affectNeighborsAfterRemoval(state, level, pos, movedByPiston);
        level.updateNeighborsAt(getSupportPos(pos, state), this);
    }

    private boolean hasOuterCorner(LevelReader level, BlockPos pos, BlockState state) {
        Direction facing = state.getValue(FACING);
        Direction cornerDirection = facing.getCounterClockWise();
        BlockPos supportPos = getSupportPos(pos, state);
        BlockState supportState = level.getBlockState(supportPos);
        BlockPos diagonalGarlandPos = supportPos.relative(cornerDirection);
        BlockState diagonalGarlandState = level.getBlockState(diagonalGarlandPos);
        return supportState.isFaceSturdy(level, supportPos, facing)
            && supportState.isFaceSturdy(level, supportPos, cornerDirection)
            && diagonalGarlandState.is(this)
            && diagonalGarlandState.getValue(FACING) == cornerDirection;
    }

    private static BlockPos getSupportPos(BlockPos pos, BlockState state) {
        return pos.relative(state.getValue(FACING).getOpposite());
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return switch (state.getValue(FACING)) {
            case EAST -> EAST_SHAPE;
            case SOUTH -> SOUTH_SHAPE;
            case WEST -> WEST_SHAPE;
            case NORTH -> NORTH_SHAPE;
            default -> EAST_SHAPE;
        };
    }
}
