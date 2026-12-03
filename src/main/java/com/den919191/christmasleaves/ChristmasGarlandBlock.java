package com.den919191.christmasleaves;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

public final class ChristmasGarlandBlock extends HorizontalDirectionalBlock {
    private static final double MIN_Y = 2.75D / 16.0D;
    private static final double THICKNESS = 2.0D / 16.0D;

    private static final VoxelShape EAST_SHAPE = Shapes.box(0.0D, MIN_Y, 0.0D, THICKNESS, 1.0D, 1.0D);
    private static final VoxelShape SOUTH_SHAPE = Shapes.box(0.0D, MIN_Y, 0.0D, 1.0D, 1.0D, THICKNESS);
    private static final VoxelShape WEST_SHAPE = Shapes.box(1.0D - THICKNESS, MIN_Y, 0.0D, 1.0D, 1.0D, 1.0D);
    private static final VoxelShape NORTH_SHAPE = Shapes.box(0.0D, MIN_Y, 1.0D - THICKNESS, 1.0D, 1.0D, 1.0D);

    public ChristmasGarlandBlock(BlockBehaviour.Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction facing = context.getHorizontalDirection().getOpposite();
        return this.defaultBlockState().setValue(FACING, facing);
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
