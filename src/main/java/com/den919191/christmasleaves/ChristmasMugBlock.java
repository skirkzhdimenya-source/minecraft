package com.den919191.christmasleaves;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.stats.Stats;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public final class ChristmasMugBlock extends Block {
    public static final EnumProperty<MugDesign> DESIGN = EnumProperty.create("design", MugDesign.class);
    public static final EnumProperty<Direction> HANDLE_FACING = EnumProperty.create("handle_facing", Direction.class, Direction.Plane.HORIZONTAL);
    private static final VoxelShape SHAPE = Block.column(6.0, 0.0, 6.0);

    public ChristmasMugBlock(BlockBehaviour.Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any()
            .setValue(DESIGN, MugDesign.CANDYCANE)
            .setValue(HANDLE_FACING, Direction.SOUTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(DESIGN, HANDLE_FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        MugDesign[] designs = MugDesign.values();
        long seed = context.getClickedPos().asLong()
            ^ ((long) context.getItemInHand().getCount() << 32)
            ^ ((long) context.getHand().ordinal() << 56);
        Player player = context.getPlayer();
        if (player != null) {
            seed ^= player.getUUID().getMostSignificantBits();
            seed ^= Long.rotateLeft(player.getUUID().getLeastSignificantBits(), 17);
        }
        seed ^= seed >>> 30;
        seed *= 0xbf58476d1ce4e5b9L;
        seed ^= seed >>> 27;
        seed *= 0x94d049bb133111ebL;
        seed ^= seed >>> 31;
        MugDesign design = designs[(int) Math.floorMod(seed, designs.length)];
        Direction handleFacing = context.getHorizontalDirection().getClockWise();
        return this.defaultBlockState().setValue(DESIGN, design).setValue(HANDLE_FACING, handleFacing);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected InteractionResult useItemOn(
        ItemStack itemStack, BlockState state, Level level, BlockPos pos,
        Player player, InteractionHand hand, BlockHitResult hitResult
    ) {
        if (!(itemStack.getItem() instanceof BlockItem blockItem)) return InteractionResult.TRY_WITH_EMPTY_HAND;
        Block potted = ModPottedFlowers.getForFlower(blockItem.getBlock());
        if (potted == null) return InteractionResult.TRY_WITH_EMPTY_HAND;

        BlockState plantedState = potted.defaultBlockState()
            .setValue(DESIGN, state.getValue(DESIGN))
            .setValue(HANDLE_FACING, state.getValue(HANDLE_FACING));
        level.setBlockAndUpdate(pos, plantedState);
        level.gameEvent(player, GameEvent.BLOCK_CHANGE, pos);
        player.awardStat(Stats.POT_FLOWER);
        itemStack.consume(1, player);
        return InteractionResult.SUCCESS;
    }

    @Override
    protected InteractionResult useWithoutItem(
        BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hitResult
    ) {
        return InteractionResult.CONSUME;
    }

    @Override
    protected boolean isPathfindable(
        BlockState state, net.minecraft.world.level.pathfinder.PathComputationType type
    ) {
        return false;
    }
}
