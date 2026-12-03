package com.den919191.christmasleaves;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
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
        return this.defaultBlockState().setValue(FACING, facing);
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        super.setPlacedBy(level, pos, state, placer, stack);
        BlockState updated = state.setValue(OUTER_CORNER, hasOuterCorner(level, pos, state));
        if (!updated.equals(state)) {
            level.setBlock(pos, updated, Block.UPDATE_ALL);
        }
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

    private boolean hasOuterCorner(LevelReader level, BlockPos pos, BlockState state) {
        Direction cornerDirection = outerCornerDirection(state.getValue(FACING));
        BlockState neighbour = level.getBlockState(pos.relative(cornerDirection));
        return neighbour.getBlock() == this && neighbour.getValue(FACING) == cornerDirection;
    }

    private static Direction outerCornerDirection(Direction facing) {
        return switch (facing) {
            case EAST -> Direction.NORTH;
            case SOUTH -> Direction.EAST;
            case WEST -> Direction.SOUTH;
            case NORTH -> Direction.WEST;
            default -> Direction.NORTH;
        };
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
