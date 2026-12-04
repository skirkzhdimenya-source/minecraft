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
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.block.state.properties.StairsShape;
import net.minecraft.world.level.redstone.Orientation;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

public final class ChristmasGarlandBlock extends HorizontalDirectionalBlock {
    public static final BooleanProperty OUTER_CORNER = BooleanProperty.create("outer_corner");
    public static final BooleanProperty OUTER_CORNER_REVERSED = BooleanProperty.create("outer_corner_reversed");
    public static final BooleanProperty STAIR_SIDE = BooleanProperty.create("stair_side");
    public static final BooleanProperty STAIR_REVERSED = BooleanProperty.create("stair_reversed");

    private static final double MIN_Y = 2.75D / 16.0D;
    private static final double THICKNESS = 2.0D / 16.0D;

    private static final VoxelShape EAST_SHAPE = Shapes.box(0.0D, MIN_Y, 0.0D, THICKNESS, 1.0D, 1.0D);
    private static final VoxelShape SOUTH_SHAPE = Shapes.box(0.0D, MIN_Y, 0.0D, 1.0D, 1.0D, THICKNESS);
    private static final VoxelShape WEST_SHAPE = Shapes.box(1.0D - THICKNESS, MIN_Y, 0.0D, 1.0D, 1.0D, 1.0D);
    private static final VoxelShape NORTH_SHAPE = Shapes.box(0.0D, MIN_Y, 1.0D - THICKNESS, 1.0D, 1.0D, 1.0D);

    private static final VoxelShape EAST_STAIR_SHAPE = Shapes.box(0.0D, 0.0D, 0.0D, THICKNESS, 1.0D, 1.0D);
    private static final VoxelShape SOUTH_STAIR_SHAPE = Shapes.box(0.0D, 0.0D, 0.0D, 1.0D, 1.0D, THICKNESS);
    private static final VoxelShape WEST_STAIR_SHAPE = Shapes.box(1.0D - THICKNESS, 0.0D, 0.0D, 1.0D, 1.0D, 1.0D);
    private static final VoxelShape NORTH_STAIR_SHAPE = Shapes.box(0.0D, 0.0D, 1.0D - THICKNESS, 1.0D, 1.0D, 1.0D);

    public ChristmasGarlandBlock(BlockBehaviour.Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any()
            .setValue(FACING, Direction.NORTH)
            .setValue(OUTER_CORNER, false)
            .setValue(OUTER_CORNER_REVERSED, false)
            .setValue(STAIR_SIDE, false)
            .setValue(STAIR_REVERSED, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, OUTER_CORNER, OUTER_CORNER_REVERSED, STAIR_SIDE, STAIR_REVERSED);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction facing = context.getHorizontalDirection().getOpposite();
        BlockState placed = this.defaultBlockState()
            .setValue(FACING, facing)
            .setValue(OUTER_CORNER, false);
        return applyStairVariant(context.getLevel(), context.getClickedPos(), placed);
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
        BlockState updated = updateDerivedState(level, pos, current);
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
        return updateDerivedState(level, pos, updated);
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

    private BlockState updateDerivedState(LevelReader level, BlockPos pos, BlockState state) {
        Direction facing = state.getValue(FACING);
        BlockState updated = state
            .setValue(OUTER_CORNER, hasOuterCorner(level, pos, state, facing.getCounterClockWise()))
            .setValue(OUTER_CORNER_REVERSED, hasOuterCorner(level, pos, state, facing.getClockWise()));
        return applyStairVariant(level, pos, updated);
    }

    private BlockState applyStairVariant(LevelReader level, BlockPos pos, BlockState state) {
        StairVariant variant = getStairVariant(level, pos, state);
        return state
            .setValue(STAIR_SIDE, variant != StairVariant.NONE)
            .setValue(STAIR_REVERSED, variant == StairVariant.REVERSED);
    }

    private StairVariant getStairVariant(LevelReader level, BlockPos pos, BlockState state) {
        BlockPos supportPos = getSupportPos(pos, state);
        BlockState supportState = level.getBlockState(supportPos);
        if (!(supportState.getBlock() instanceof StairBlock)) return StairVariant.NONE;
        if (supportState.getValue(StairBlock.HALF) != Half.BOTTOM
            || supportState.getValue(StairBlock.SHAPE) != StairsShape.STRAIGHT) {
            return StairVariant.NONE;
        }

        Direction stairDownhill = supportState.getValue(StairBlock.FACING).getOpposite();
        Direction garlandFacing = state.getValue(FACING);
        if (stairDownhill == garlandFacing.getClockWise()) return StairVariant.NORMAL;
        if (stairDownhill == garlandFacing.getCounterClockWise()) return StairVariant.REVERSED;
        return StairVariant.NONE;
    }

    private boolean hasOuterCorner(LevelReader level, BlockPos pos, BlockState state, Direction cornerDirection) {
        BlockPos supportPos = getSupportPos(pos, state);
        BlockState supportState = level.getBlockState(supportPos);
        BlockPos diagonalGarlandPos = supportPos.relative(cornerDirection);
        BlockState diagonalGarlandState = level.getBlockState(diagonalGarlandPos);
        return !supportState.isAir()
            && diagonalGarlandState.is(this)
            && diagonalGarlandState.getValue(FACING) == cornerDirection
            && getSupportPos(diagonalGarlandPos, diagonalGarlandState).equals(supportPos);
    }

    private static BlockPos getSupportPos(BlockPos pos, BlockState state) {
        return pos.relative(state.getValue(FACING).getOpposite());
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        boolean stairSide = state.getValue(STAIR_SIDE);
        return switch (state.getValue(FACING)) {
            case EAST -> stairSide ? EAST_STAIR_SHAPE : EAST_SHAPE;
            case SOUTH -> stairSide ? SOUTH_STAIR_SHAPE : SOUTH_SHAPE;
            case WEST -> stairSide ? WEST_STAIR_SHAPE : WEST_SHAPE;
            case NORTH -> stairSide ? NORTH_STAIR_SHAPE : NORTH_SHAPE;
            default -> stairSide ? EAST_STAIR_SHAPE : EAST_SHAPE;
        };
    }

    private enum StairVariant {
        NONE,
        NORMAL,
        REVERSED
    }
}
