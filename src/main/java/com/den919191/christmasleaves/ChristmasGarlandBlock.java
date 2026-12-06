package com.den919191.christmasleaves;

import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.Set;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.tags.ItemTags;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.block.state.properties.StairsShape;
import net.minecraft.world.level.redstone.Orientation;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

public final class ChristmasGarlandBlock extends HorizontalDirectionalBlock {
    public static final BooleanProperty OUTER_CORNER = BooleanProperty.create("outer_corner");
    public static final BooleanProperty OUTER_CORNER_REVERSED = BooleanProperty.create("outer_corner_reversed");
    public static final BooleanProperty STAIR_SIDE = BooleanProperty.create("stair_side");
    public static final BooleanProperty STAIR_REVERSED = BooleanProperty.create("stair_reversed");
    public static final BooleanProperty AIR_SUPPORT = BooleanProperty.create("air_support");
    public static final BooleanProperty SLAB_SUPPORT = BooleanProperty.create("slab_support");
    public static final BooleanProperty TRAPDOOR_SUPPORT = BooleanProperty.create("trapdoor_support");
    public static final BooleanProperty DIAGONAL_PAIR = BooleanProperty.create("diagonal_pair");
    public static final BooleanProperty PAIR_UP = BooleanProperty.create("pair_up");
    public static final BooleanProperty PAIR_REVERSED = BooleanProperty.create("pair_reversed");
    public static final BooleanProperty OUTER_CORNER_DUAL = PAIR_UP;
    public static final BooleanProperty OUTER_CORNER_DUAL_REVERSED = PAIR_REVERSED;
    public static final IntegerProperty MODE = IntegerProperty.create("mode", 0, 15);
    public static final IntegerProperty SNOW_LAYERS = IntegerProperty.create("snow_layers", 0, 8);

    private static final int MODE_AUTO = 0;
    private static final int MODE_DEFAULT = 1;
    private static final int MODE_OFFSET_8 = 2;
    private static final int MODE_OFFSET_13 = 3;
    private static final int MODE_AIR = 4;
    private static final int MODE_STAIR = 5;
    private static final int MODE_STAIR_REVERSED = 6;
    private static final int MODE_STYPENKA2 = 7;
    private static final int MODE_STYPENKA2_REVERSED = 8;
    private static final int MODE_DUAL = 9;
    private static final int MODE_TWO_VODNOI_AUTO = 10;
    private static final int MODE_TWO_VODNOI_MANUAL = 11;
    private static final int MODE_TWO_VODNOI_STAIRS_AUTO_UP_CCW = 12;
    private static final int MODE_TWO_VODNOI_STAIRS_AUTO_UP_CW = 13;
    private static final int MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW = 14;
    private static final int MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW = 15;

    private static final double MIN_Y = 2.75D / 16.0D;
    private static final double THICKNESS = 2.0D / 16.0D;
    private static final Direction[] HORIZONTAL_DIRECTIONS = {
        Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST
    };
    private static final double MODEL_PIXELS_PER_BLOCK = 16.0D;
    private static final double CORNER_HEIGHT_EPSILON = 1.0E-6D;

    private static final EndpointYBounds MAIN_START_BOUNDS = new EndpointYBounds(4.25D, 16.0D);
    private static final EndpointYBounds MAIN_END_BOUNDS = new EndpointYBounds(4.0D, 16.0D);
    private static final EndpointYBounds STAIR_START_BOUNDS = new EndpointYBounds(2.0D, 16.0D);
    private static final EndpointYBounds STAIR_END_BOUNDS = new EndpointYBounds(0.25D, 8.0D);
    private static final EndpointYBounds STYPENKA2_START_BOUNDS = new EndpointYBounds(1.5D, 16.0D);
    private static final EndpointYBounds STYPENKA2_END_BOUNDS = new EndpointYBounds(-7.25D, 0.25D);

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
            .setValue(STAIR_REVERSED, false)
            .setValue(AIR_SUPPORT, false)
            .setValue(SLAB_SUPPORT, false)
            .setValue(TRAPDOOR_SUPPORT, false)
            .setValue(DIAGONAL_PAIR, false)
            .setValue(PAIR_UP, false)
            .setValue(PAIR_REVERSED, false)
            .setValue(MODE, MODE_AUTO)
            .setValue(SNOW_LAYERS, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, OUTER_CORNER, OUTER_CORNER_REVERSED, STAIR_SIDE, STAIR_REVERSED,
            AIR_SUPPORT, SLAB_SUPPORT, TRAPDOOR_SUPPORT, DIAGONAL_PAIR, PAIR_UP, PAIR_REVERSED, MODE, SNOW_LAYERS);
    }

    @Override
    public boolean canBeReplaced(BlockState state, BlockPlaceContext context) {
        if (state.getValue(MODE) == MODE_DUAL || !context.getItemInHand().is(this.asItem())) return false;
        Direction clickedFace = context.getClickedFace();
        if (!clickedFace.getAxis().isHorizontal()) return false;
        Direction addedFacing = clickedFace;
        Direction facing = state.getValue(FACING);
        return addedFacing == facing.getClockWise() || addedFacing == facing.getCounterClockWise();
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockPos pos = context.getClickedPos();
        BlockState existing = context.getLevel().getBlockState(pos);
        if (existing.is(this) && canBeReplaced(existing, context)) {
            Direction currentFacing = existing.getValue(FACING);
            Direction addedFacing = context.getClickedFace();
            Direction canonicalFacing = addedFacing == currentFacing.getCounterClockWise() ? addedFacing : currentFacing;
            return updateDerivedState(context.getLevel(), pos,
                existing.setValue(FACING, canonicalFacing).setValue(MODE, MODE_DUAL));
        }
        Direction facing = context.getHorizontalDirection().getOpposite();
        return updateDerivedState(context.getLevel(), pos,
            this.defaultBlockState().setValue(FACING, facing));
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state,
                            net.minecraft.world.entity.LivingEntity placer, ItemStack stack) {
        super.setPlacedBy(level, pos, state, placer, stack);
        BlockState placedState = level.getBlockState(pos);
        if (!placedState.is(this)) return;
        BlockState updated = updateDerivedState(level, pos, placedState);
        if (!updated.equals(placedState)) {
            level.setBlock(pos, updated, Block.UPDATE_CLIENTS);
            placedState = updated;
        }
        updateSupportNeighbors(level, pos, placedState);
        refreshGarlandNeighborsAround(level, pos);
    }

    @Override
    protected void neighborChanged(BlockState state, Level level, BlockPos pos, Block block,
                                   Orientation orientation, boolean movedByPiston) {
        super.neighborChanged(state, level, pos, block, orientation, movedByPiston);
        BlockState current = level.getBlockState(pos);
        if (!current.is(this)) return;
        BlockState updated = updateDerivedState(level, pos, current);
        if (!updated.equals(current)) {
            level.setBlock(pos, updated, Block.UPDATE_CLIENTS);
            level.updateNeighborsAt(pos, this);
        }
        refreshGarlandNeighborsAround(level, pos);
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks,
                                     BlockPos pos, Direction directionToNeighbour, BlockPos neighbourPos,
                                     BlockState neighbourState, RandomSource random) {
        BlockState updated = super.updateShape(
            state, level, ticks, pos, directionToNeighbour, neighbourPos, neighbourState, random
        );
        return updateDerivedState(level, pos, updated);
    }

    @Override
    protected void affectNeighborsAfterRemoval(BlockState state, ServerLevel level, BlockPos pos,
                                               boolean movedByPiston) {
        super.affectNeighborsAfterRemoval(state, level, pos, movedByPiston);
        updateSupportNeighbors(level, pos, state);
        refreshGarlandNeighborsAround(level, pos);
    }

    @Override
    protected InteractionResult useItemOn(ItemStack itemStack, BlockState state, Level level, BlockPos pos,
                                          Player player, InteractionHand hand, BlockHitResult hitResult) {
        int layers = state.getValue(SNOW_LAYERS);
        if (itemStack.is(Items.SNOW) && layers < 8) {
            if (!level.isClientSide()) {
                level.setBlock(pos, state.setValue(SNOW_LAYERS, layers + 1), Block.UPDATE_ALL);
                if (!player.getAbilities().instabuild) itemStack.shrink(1);
            }
            return InteractionResult.SUCCESS;
        }
        if (itemStack.is(ItemTags.SHOVELS) && layers > 0) {
            if (!level.isClientSide()) {
                level.setBlock(pos, state.setValue(SNOW_LAYERS, layers - 1), Block.UPDATE_ALL);
                if (!player.getAbilities().instabuild) itemStack.hurtAndBreak(1, player, hand);
            }
            return InteractionResult.SUCCESS;
        }
        return itemStack.isEmpty()
            ? InteractionResult.TRY_WITH_EMPTY_HAND
            : InteractionResult.PASS;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos,
                                               Player player, BlockHitResult hitResult) {
        if (state.getValue(MODE) == MODE_DUAL) return InteractionResult.SUCCESS;
        int currentMode = state.getValue(MODE);
        int nextMode = switch (currentMode) {
            case MODE_AUTO -> MODE_DEFAULT;
            case MODE_DEFAULT -> MODE_OFFSET_8;
            case MODE_OFFSET_8 -> MODE_OFFSET_13;
            case MODE_OFFSET_13 -> MODE_AIR;
            case MODE_AIR -> MODE_STAIR;
            case MODE_STAIR -> MODE_STAIR_REVERSED;
            case MODE_STAIR_REVERSED -> MODE_STYPENKA2;
            case MODE_STYPENKA2 -> MODE_STYPENKA2_REVERSED;
            case MODE_STYPENKA2_REVERSED -> MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW;
            case MODE_TWO_VODNOI_AUTO -> MODE_TWO_VODNOI_MANUAL;
            case MODE_TWO_VODNOI_STAIRS_AUTO_UP_CCW -> MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW;
            case MODE_TWO_VODNOI_STAIRS_AUTO_UP_CW -> MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW;
            case MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW -> MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW;
            case MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW -> MODE_TWO_VODNOI_MANUAL;
            case MODE_TWO_VODNOI_MANUAL -> MODE_DEFAULT;
            default -> MODE_AUTO;
        };
        if (!level.isClientSide()) {
            level.setBlock(pos, state.setValue(MODE, nextMode), Block.UPDATE_ALL);
            BlockState current = level.getBlockState(pos);
            if (current.is(this)) {
                BlockState updated = updateDerivedState(level, pos, current);
                if (!updated.equals(current)) level.setBlock(pos, updated, Block.UPDATE_CLIENTS);
                refreshGarlandNeighborsAround(level, pos);
            }
        }
        return InteractionResult.SUCCESS;
    }

    static boolean supportsContinuation(BlockState state) {
        if (!(state.getBlock() instanceof ChristmasGarlandBlock)) return false;
        int mode = state.getValue(MODE);
        if (mode == MODE_STAIR || mode == MODE_STAIR_REVERSED) return true;
        if (mode == MODE_STYPENKA2 || mode == MODE_STYPENKA2_REVERSED) return true;
        if (mode == MODE_AUTO && state.getValue(DIAGONAL_PAIR)
            && !state.getValue(SLAB_SUPPORT) && !state.getValue(TRAPDOOR_SUPPORT)) return true;
        if (state.getValue(DIAGONAL_PAIR)) return false;
        if (mode < MODE_AUTO || mode > MODE_OFFSET_13) return false;
        if (mode != MODE_AUTO) return true;
        return !state.getValue(AIR_SUPPORT)
            && (!state.getValue(STAIR_SIDE) || (!state.getValue(SLAB_SUPPORT) && !state.getValue(TRAPDOOR_SUPPORT)));
    }

    static int continuationOffset(BlockState state) {
        int mode = state.getValue(MODE);
        if (mode == MODE_STAIR) return 3;
        if (mode == MODE_STAIR_REVERSED) return 4;
        if (mode == MODE_STYPENKA2) return 5;
        if (mode == MODE_STYPENKA2_REVERSED) return 6;
        if (mode == MODE_AUTO && state.getValue(DIAGONAL_PAIR)
            && !state.getValue(SLAB_SUPPORT) && !state.getValue(TRAPDOOR_SUPPORT)) {
            return state.getValue(PAIR_REVERSED) ? 6 : 5;
        }
        if (mode == MODE_AUTO && state.getValue(STAIR_SIDE)
            && !state.getValue(SLAB_SUPPORT) && !state.getValue(TRAPDOOR_SUPPORT)) {
            return state.getValue(STAIR_REVERSED) ? 4 : 3;
        }
        if (mode == MODE_OFFSET_8 || (mode == MODE_AUTO && state.getValue(SLAB_SUPPORT))) return 1;
        if (mode == MODE_OFFSET_13 || (mode == MODE_AUTO && state.getValue(TRAPDOOR_SUPPORT))) return 2;
        return 0;
    }

    private static boolean usesContinuationPairFlag(BlockState state) {
        int mode = state.getValue(MODE);
        return mode == MODE_STAIR || mode == MODE_STAIR_REVERSED
            || mode == MODE_STYPENKA2 || mode == MODE_STYPENKA2_REVERSED
            || (mode == MODE_AUTO && state.getValue(DIAGONAL_PAIR)
                && !state.getValue(SLAB_SUPPORT) && !state.getValue(TRAPDOOR_SUPPORT));
    }

    private BlockState updateDerivedState(LevelReader level, BlockPos pos, BlockState state) {
        BlockState structuralState = updateStructuralState(level, pos, state);
        int currentMode = structuralState.getValue(MODE);
        if (currentMode == MODE_AUTO || currentMode == MODE_TWO_VODNOI_AUTO
            || currentMode == MODE_TWO_VODNOI_STAIRS_AUTO_UP_CCW
            || currentMode == MODE_TWO_VODNOI_STAIRS_AUTO_UP_CW) {
            BlockState twoVodnoiCandidate = structuralState.setValue(MODE, MODE_TWO_VODNOI_AUTO);
            int connectedCorners = countDiagonalCornerConnections(level, pos, twoVodnoiCandidate);
            if (connectedCorners == 4) {
                structuralState = structuralState.setValue(MODE, MODE_TWO_VODNOI_AUTO);
            } else {
                BlockState stairsUpCounterClockwise = structuralState.setValue(MODE, MODE_TWO_VODNOI_STAIRS_AUTO_UP_CCW);
                BlockState stairsUpClockwise = structuralState.setValue(MODE, MODE_TWO_VODNOI_STAIRS_AUTO_UP_CW);
                if (hasTwoVodnoiForStairsConnections(level, pos, stairsUpCounterClockwise, true)) {
                    structuralState = stairsUpCounterClockwise;
                } else if (hasTwoVodnoiForStairsConnections(level, pos, stairsUpClockwise, false)) {
                    structuralState = stairsUpClockwise;
                } else {
                    structuralState = structuralState.setValue(MODE, MODE_AUTO);
                }
            }
        }
        Direction facing = structuralState.getValue(FACING);
        BlockState updated = structuralState
            .setValue(OUTER_CORNER, hasOuterCorner(level, pos, structuralState,
                facing, facing.getCounterClockWise()))
            .setValue(OUTER_CORNER_REVERSED, hasOuterCorner(level, pos, structuralState,
                facing, facing.getClockWise()));
        int resolvedMode = structuralState.getValue(MODE);
        if (resolvedMode == MODE_TWO_VODNOI_AUTO || resolvedMode == MODE_TWO_VODNOI_MANUAL) {
            return updated
                .setValue(OUTER_CORNER, hasOuterCornerProfile(level, pos, structuralState,
                    facing, facing.getCounterClockWise(), 0))
                .setValue(OUTER_CORNER_REVERSED, hasOuterCornerProfile(level, pos, structuralState,
                    facing, facing.getClockWise(), 1))
                .setValue(PAIR_UP, hasOuterCornerProfile(level, pos, structuralState,
                    facing, facing.getCounterClockWise(), 1))
                .setValue(PAIR_REVERSED, hasOuterCornerProfile(level, pos, structuralState,
                    facing, facing.getClockWise(), 0));
        }
        if (isTwoVodnoiForStairsMode(resolvedMode)) {
            boolean upOnCounterClockwise = isTwoVodnoiForStairsUpCounterClockwise(resolvedMode);
            int counterClockwiseLowProfile = upOnCounterClockwise ? 1 : 0;
            return updated
                .setValue(OUTER_CORNER, upOnCounterClockwise
                    && hasOuterCornerProfile(level, pos, structuralState,
                        facing, facing.getCounterClockWise(), 0))
                .setValue(OUTER_CORNER_REVERSED, !upOnCounterClockwise
                    && hasOuterCornerProfile(level, pos, structuralState,
                        facing, facing.getClockWise(), 1))
                .setValue(PAIR_UP, hasOuterCornerProfile(level, pos, structuralState,
                    facing, facing.getCounterClockWise(), counterClockwiseLowProfile))
                .setValue(PAIR_REVERSED, hasOuterCornerProfile(level, pos, structuralState,
                    facing, facing.getClockWise(), 0));
        }
        if (structuralState.getValue(MODE) != MODE_DUAL) {
            boolean hasContinuation = level.getBlockState(pos.below()).is(ModGarland.CONTINUATION_BLOCK);
            if (usesContinuationPairFlag(structuralState)) {
                updated = updated.setValue(PAIR_UP, supportsContinuation(structuralState) && hasContinuation);
            } else if (supportsContinuation(structuralState) && hasContinuation) {
                updated = updated.setValue(PAIR_UP, true);
            }
            return updated;
        }

        Direction dualFacing = facing.getClockWise();
        return updated
            .setValue(OUTER_CORNER_DUAL, hasOuterCorner(level, pos, structuralState,
                dualFacing, dualFacing.getCounterClockWise()))
            .setValue(OUTER_CORNER_DUAL_REVERSED, hasOuterCorner(level, pos, structuralState,
                dualFacing, dualFacing.getClockWise()));
    }

    private BlockState updateStructuralState(LevelReader level, BlockPos pos, BlockState state) {
        BlockState supportState = level.getBlockState(getSupportPos(pos, state));
        PairVariant pair = getDiagonalPair(level, pos, state);
        BlockState updated = state
            .setValue(AIR_SUPPORT, supportState.isAir())
            .setValue(SLAB_SUPPORT, isBottomSlab(supportState) || isLowerStairFace(supportState, state))
            .setValue(TRAPDOOR_SUPPORT, isLowerTrapDoor(supportState))
            .setValue(DIAGONAL_PAIR, pair != null)
            .setValue(PAIR_UP, pair != null && pair.up())
            .setValue(PAIR_REVERSED, pair != null && pair.reversed());
        return applyStairVariant(level, pos, updated);
    }

    private void refreshGarlandNeighborsAround(Level level, BlockPos pos) {
        ArrayDeque<BlockPos> pending = new ArrayDeque<>();
        Set<BlockPos> queued = new HashSet<>();
        enqueueNearbyGarlands(pos, pending, queued);

        while (!pending.isEmpty()) {
            BlockPos neighborPos = pending.removeFirst();
            queued.remove(neighborPos);
            BlockState neighbor = level.getBlockState(neighborPos);
            if (!neighbor.is(this)) continue;

            BlockState updated = updateDerivedState(level, neighborPos, neighbor);
            if (!updated.equals(neighbor)) {
                level.setBlock(neighborPos, updated, Block.UPDATE_CLIENTS);
                enqueueNearbyGarlands(neighborPos, pending, queued);
            }
        }
    }

    private void enqueueNearbyGarlands(BlockPos pos, ArrayDeque<BlockPos> pending, Set<BlockPos> queued) {
        for (int x = -1; x <= 1; x++) {
            for (int y = -1; y <= 1; y++) {
                for (int z = -1; z <= 1; z++) {
                    if (x == 0 && y == 0 && z == 0) continue;
                    BlockPos candidatePos = pos.offset(x, y, z);
                    if (queued.add(candidatePos)) pending.addLast(candidatePos);
                }
            }
        }
    }

    private BlockState applyStairVariant(LevelReader level, BlockPos pos, BlockState state) {
        StairVariant variant = getStairVariant(level, pos, state);
        return state.setValue(STAIR_SIDE, variant != StairVariant.NONE)
            .setValue(STAIR_REVERSED, variant == StairVariant.REVERSED);
    }

    private StairVariant getStairVariant(LevelReader level, BlockPos pos, BlockState state) {
        BlockState supportState = level.getBlockState(getSupportPos(pos, state));
        if (isLowerStairFace(supportState, state)) return StairVariant.NONE;
        if (supportState.getBlock() instanceof StairBlock
            && supportState.getValue(StairBlock.HALF) == Half.BOTTOM
            && supportState.getValue(StairBlock.SHAPE) == StairsShape.STRAIGHT) {
            Direction downhill = supportState.getValue(StairBlock.FACING).getOpposite();
            Direction facing = state.getValue(FACING);
            if (downhill == facing.getClockWise()) return StairVariant.NORMAL;
            if (downhill == facing.getCounterClockWise()) return StairVariant.REVERSED;
        }
        if (isHalfSlab(supportState)) return StairVariant.NONE;
        return getSlabPairVariant(level, pos, state);
    }

    private StairVariant getSlabPairVariant(LevelReader level, BlockPos pos, BlockState state) {
        Direction facing = state.getValue(FACING);
        Direction clockwise = facing.getClockWise();
        for (Direction side : new Direction[]{clockwise, facing.getCounterClockWise()}) {
            BlockPos neighborPos = pos.relative(side);
            BlockState neighbor = level.getBlockState(neighborPos);
            Direction neighborFacing = getMatchingFacing(neighbor, facing);
            if (neighborFacing == null) continue;
            BlockState neighborSupport = level.getBlockState(getSupportPos(neighborPos, neighborFacing));
            if (isHalfSlab(neighborSupport)) {
                return side == clockwise ? StairVariant.NORMAL : StairVariant.REVERSED;
            }
        }
        return StairVariant.NONE;
    }

    private static boolean isHalfSlab(BlockState state) {
        return state.getBlock() instanceof SlabBlock && state.getValue(SlabBlock.TYPE) != SlabType.DOUBLE;
    }

    private static boolean isBottomSlab(BlockState state) {
        return state.getBlock() instanceof SlabBlock && state.getValue(SlabBlock.TYPE) == SlabType.BOTTOM;
    }

    private static boolean isLowerStairFace(BlockState supportState, BlockState garlandState) {
        return supportState.getBlock() instanceof StairBlock
            && supportState.getValue(StairBlock.HALF) == Half.BOTTOM
            && supportState.getValue(StairBlock.FACING).getOpposite() == garlandState.getValue(FACING);
    }

    private static boolean isLowerTrapDoor(BlockState state) {
        return state.getBlock() instanceof TrapDoorBlock
            && !state.getValue(TrapDoorBlock.OPEN)
            && state.getValue(TrapDoorBlock.HALF) == Half.BOTTOM;
    }

    private PairVariant getDiagonalPair(LevelReader level, BlockPos pos, BlockState state) {
        Direction facing = state.getValue(FACING);
        Direction[] sides = {facing.getClockWise(), facing.getCounterClockWise()};
        for (int index = 0; index < sides.length; index++) {
            Direction side = sides[index];
            boolean neighborAbove = true;
            if (isMatchingGarland(level.getBlockState(pos.relative(side).above()), facing)) {
                return new PairVariant(true, (index == 1) ^ neighborAbove);
            }
            neighborAbove = false;
            if (isMatchingGarland(level.getBlockState(pos.relative(side).below()), facing)) {
                return new PairVariant(false, (index == 1) ^ neighborAbove);
            }
        }
        return null;
    }

    private static boolean isMatchingGarland(BlockState state, Direction facing) {
        return getMatchingFacing(state, facing) != null;
    }

    private static Direction getMatchingFacing(BlockState state, Direction facing) {
        if (!(state.getBlock() instanceof ChristmasGarlandBlock)) return null;
        Direction primaryFacing = state.getValue(FACING);
        if (primaryFacing == facing) return primaryFacing;
        if (state.getValue(MODE) == MODE_DUAL) {
            Direction secondFacing = primaryFacing.getClockWise();
            if (secondFacing == facing) return secondFacing;
        }
        return null;
    }

    private static Direction[] getMountFacings(BlockState state) {
        Direction facing = state.getValue(FACING);
        if (state.getValue(MODE) == MODE_DUAL) {
            return new Direction[]{facing, facing.getClockWise()};
        }
        return new Direction[]{facing};
    }

    private boolean hasOuterCorner(LevelReader level, BlockPos pos, BlockState state,
                                   Direction mountFacing, Direction cornerDirection) {
        for (int verticalOffset = -1; verticalOffset <= 1; verticalOffset++) {
            if (hasEndpointConnection(level, pos, state, mountFacing, cornerDirection,
                    verticalOffset, true, -1)
                || hasParallelDiagonalEndpointConnection(level, pos, state, mountFacing, cornerDirection,
                    verticalOffset, true, -1)) {
                return true;
            }
        }
        return false;
    }

    private int countDiagonalCornerConnections(LevelReader level, BlockPos pos, BlockState candidate) {
        Direction facing = candidate.getValue(FACING);
        Direction[] sides = {facing.getClockWise(), facing.getCounterClockWise()};
        int connected = 0;
        for (Direction side : sides) {
            for (int verticalOffset : new int[]{-1, 1}) {
                if (hasDiagonalEndpointConnection(level, pos, candidate, facing, side,
                        verticalOffset, false, -1)) connected++;
            }
        }
        return connected;
    }

    private boolean hasTwoVodnoiForStairsConnections(LevelReader level, BlockPos pos,
                                                      BlockState candidate, boolean upOnCounterClockwise) {
        Direction facing = candidate.getValue(FACING);
        Direction counterClockwise = facing.getCounterClockWise();
        Direction clockwise = facing.getClockWise();
        int counterClockwiseLow = upOnCounterClockwise ? 1 : 0;
        int clockwiseLow = 0;
        if (!hasDiagonalEndpointConnection(level, pos, candidate, facing, counterClockwise,
                -1, false, counterClockwiseLow)
            || !hasDiagonalEndpointConnection(level, pos, candidate, facing, clockwise,
                -1, false, clockwiseLow)) return false;

        Direction upperSide = upOnCounterClockwise ? counterClockwise : clockwise;
        int upperProfile = upOnCounterClockwise ? 0 : 1;
        return hasDiagonalEndpointConnection(level, pos, candidate, facing, upperSide,
            1, false, upperProfile);
    }

    private boolean hasDiagonalEndpointConnection(LevelReader level, BlockPos pos, BlockState state,
                                                  Direction mountFacing, Direction side,
                                                  int verticalOffset, boolean enforceCanonicalOwner,
                                                  int ownProfileIndex) {
        return hasEndpointConnection(level, pos, state, mountFacing, side,
                verticalOffset, enforceCanonicalOwner, ownProfileIndex)
            || hasParallelDiagonalEndpointConnection(level, pos, state, mountFacing, side,
                verticalOffset, enforceCanonicalOwner, ownProfileIndex);
    }

    private boolean hasOuterCornerProfile(LevelReader level, BlockPos pos, BlockState state,
                                          Direction mountFacing, Direction cornerDirection, int profileIndex) {
        for (int verticalOffset = -1; verticalOffset <= 1; verticalOffset++) {
            if (hasDiagonalEndpointConnection(level, pos, state, mountFacing, cornerDirection,
                    verticalOffset, true, profileIndex)) return true;
        }
        return false;
    }

    private boolean hasEndpointConnection(LevelReader level, BlockPos pos, BlockState state,
                                          Direction mountFacing, Direction cornerDirection,
                                          int verticalOffset, boolean enforceCanonicalOwner, int ownProfileIndex) {
        BlockPos supportPos = getSupportPos(pos, mountFacing);
        BlockPos neighborPos = supportPos.relative(cornerDirection).above(verticalOffset);
        BlockState neighborState = level.getBlockState(neighborPos);
        Direction neighborFacing = getMatchingFacing(neighborState, cornerDirection);
        if (neighborFacing == null) return false;
        BlockPos neighborSupport = getSupportPos(neighborPos, neighborFacing);
        if (neighborSupport.getX() != supportPos.getX() || neighborSupport.getZ() != supportPos.getZ()) return false;

        boolean ownStart = isStartEndpoint(mountFacing, cornerDirection);
        boolean neighborStart = isStartEndpoint(neighborFacing, mountFacing);
        BlockState neighborProfile = updateStructuralState(level, neighborPos, neighborState);
        EndpointYBounds[] ownProfiles = getEndpointYProfiles(state, ownStart);
        EndpointYBounds[] neighborProfiles = getEndpointYProfiles(neighborProfile, neighborStart);
        double ownBaseY = pos.getY() * MODEL_PIXELS_PER_BLOCK;
        double neighborBaseY = neighborPos.getY() * MODEL_PIXELS_PER_BLOCK;
        for (int profileIndex = 0; profileIndex < ownProfiles.length; profileIndex++) {
            if (ownProfileIndex >= 0 && profileIndex != ownProfileIndex) continue;
            EndpointYBounds ownBounds = ownProfiles[profileIndex];
            double ownBottom = ownBaseY + ownBounds.minY();
            double ownTop = ownBaseY + ownBounds.maxY();
            for (EndpointYBounds neighborBounds : neighborProfiles) {
                double neighborBottom = neighborBaseY + neighborBounds.minY();
                double neighborTop = neighborBaseY + neighborBounds.maxY();
                if (enforceCanonicalOwner) {
                    if (ownTop > neighborTop + CORNER_HEIGHT_EPSILON) continue;
                    if (neighborBottom > ownTop + CORNER_HEIGHT_EPSILON) continue;
                    if (Math.abs(ownTop - neighborTop) <= CORNER_HEIGHT_EPSILON
                        && !isCanonicalCornerOwner(pos, neighborPos)) continue;
                } else {
                    if (ownTop < neighborBottom - CORNER_HEIGHT_EPSILON) continue;
                    if (neighborTop < ownBottom - CORNER_HEIGHT_EPSILON) continue;
                }
                return true;
            }
        }
        return false;
    }

    private boolean hasParallelDiagonalEndpointConnection(LevelReader level, BlockPos pos, BlockState state,
                                                           Direction mountFacing, Direction side,
                                                           int verticalOffset, boolean enforceCanonicalOwner,
                                                           int ownProfileIndex) {
        if (verticalOffset == 0) return false;
        BlockPos neighborPos = pos.relative(side).above(verticalOffset);
        BlockState neighborState = level.getBlockState(neighborPos);
        if (!isTwoVodnoiMode(state) && !isTwoVodnoiMode(neighborState)) return false;

        Direction neighborFacing = getMatchingFacing(neighborState, mountFacing);
        if (neighborFacing == null) return false;

        boolean ownStart = isStartEndpoint(mountFacing, side);
        boolean neighborStart = isStartEndpoint(neighborFacing, side.getOpposite());
        BlockState neighborProfile = updateStructuralState(level, neighborPos, neighborState);
        EndpointYBounds[] ownProfiles = getEndpointYProfiles(state, ownStart);
        EndpointYBounds[] neighborProfiles = getEndpointYProfiles(neighborProfile, neighborStart);
        double ownBaseY = pos.getY() * MODEL_PIXELS_PER_BLOCK;
        double neighborBaseY = neighborPos.getY() * MODEL_PIXELS_PER_BLOCK;
        for (int profileIndex = 0; profileIndex < ownProfiles.length; profileIndex++) {
            if (ownProfileIndex >= 0 && profileIndex != ownProfileIndex) continue;
            EndpointYBounds ownBounds = ownProfiles[profileIndex];
            double ownBottom = ownBaseY + ownBounds.minY();
            double ownTop = ownBaseY + ownBounds.maxY();
            for (EndpointYBounds neighborBounds : neighborProfiles) {
                double neighborBottom = neighborBaseY + neighborBounds.minY();
                double neighborTop = neighborBaseY + neighborBounds.maxY();
                if (enforceCanonicalOwner) {
                    if (ownTop > neighborTop + CORNER_HEIGHT_EPSILON) continue;
                    if (neighborBottom > ownTop + CORNER_HEIGHT_EPSILON) continue;
                    if (Math.abs(ownTop - neighborTop) <= CORNER_HEIGHT_EPSILON
                        && !isCanonicalCornerOwner(pos, neighborPos)) continue;
                } else {
                    if (ownTop < neighborBottom - CORNER_HEIGHT_EPSILON) continue;
                    if (neighborTop < ownBottom - CORNER_HEIGHT_EPSILON) continue;
                }
                return true;
            }
        }
        return false;
    }

    private static boolean isTwoVodnoiMode(BlockState state) {
        if (!(state.getBlock() instanceof ChristmasGarlandBlock)) return false;
        int mode = state.getValue(MODE);
        return mode == MODE_TWO_VODNOI_AUTO || mode == MODE_TWO_VODNOI_MANUAL
            || isTwoVodnoiForStairsMode(mode);
    }

    private static boolean isTwoVodnoiForStairsMode(int mode) {
        return mode >= MODE_TWO_VODNOI_STAIRS_AUTO_UP_CCW
            && mode <= MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW;
    }

    private static boolean isTwoVodnoiForStairsMode(BlockState state) {
        return state.getBlock() instanceof ChristmasGarlandBlock
            && isTwoVodnoiForStairsMode(state.getValue(MODE));
    }

    private static boolean isTwoVodnoiForStairsUpCounterClockwise(int mode) {
        return mode == MODE_TWO_VODNOI_STAIRS_AUTO_UP_CCW
            || mode == MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW;
    }

    private static EndpointYBounds[] getEndpointYProfiles(BlockState state, boolean atStart) {
        int mode = state.getValue(MODE);
        if (mode == MODE_TWO_VODNOI_AUTO || mode == MODE_TWO_VODNOI_MANUAL) {
            return atStart
                ? new EndpointYBounds[]{STYPENKA2_START_BOUNDS, STYPENKA2_END_BOUNDS}
                : new EndpointYBounds[]{STYPENKA2_END_BOUNDS, STYPENKA2_START_BOUNDS};
        }
        if (isTwoVodnoiForStairsMode(mode)) {
            if (isTwoVodnoiForStairsUpCounterClockwise(mode)) {
                return atStart
                    ? new EndpointYBounds[]{STYPENKA2_START_BOUNDS, STYPENKA2_END_BOUNDS}
                    : new EndpointYBounds[]{STYPENKA2_END_BOUNDS};
            }
            return atStart
                ? new EndpointYBounds[]{STYPENKA2_END_BOUNDS}
                : new EndpointYBounds[]{STYPENKA2_END_BOUNDS, STYPENKA2_START_BOUNDS};
        }
        return new EndpointYBounds[]{getEndpointYBounds(state, atStart)};
    }

    private static boolean isStartEndpoint(Direction facing, Direction sideDirection) {
        return sideDirection == facing.getCounterClockWise();
    }

    private static boolean isCanonicalCornerOwner(BlockPos currentPos, BlockPos otherPos) {
        if (currentPos.getY() != otherPos.getY()) return currentPos.getY() < otherPos.getY();
        if (currentPos.getX() != otherPos.getX()) return currentPos.getX() < otherPos.getX();
        return currentPos.getZ() < otherPos.getZ();
    }

    private static EndpointYBounds getEndpointYBounds(BlockState state, boolean atStart) {
        int mode = state.getValue(MODE);
        if (mode == MODE_AUTO) {
            if (state.getValue(DIAGONAL_PAIR)) {
                return selectEndpointBounds(STYPENKA2_START_BOUNDS, STYPENKA2_END_BOUNDS,
                    atStart, state.getValue(PAIR_REVERSED));
            }
            if (state.getValue(STAIR_SIDE)) {
                return selectEndpointBounds(STAIR_START_BOUNDS, STAIR_END_BOUNDS,
                    atStart, state.getValue(STAIR_REVERSED));
            }
            if (state.getValue(SLAB_SUPPORT)) return offsetEndpointBounds(atStart, 8.0D);
            if (state.getValue(TRAPDOOR_SUPPORT)) return offsetEndpointBounds(atStart, 13.0D);
            return atStart ? MAIN_START_BOUNDS : MAIN_END_BOUNDS;
        }

        return switch (mode) {
            case MODE_OFFSET_8 -> offsetEndpointBounds(atStart, 8.0D);
            case MODE_OFFSET_13 -> offsetEndpointBounds(atStart, 13.0D);
            case MODE_STAIR -> atStart ? STAIR_START_BOUNDS : STAIR_END_BOUNDS;
            case MODE_STAIR_REVERSED -> atStart ? STAIR_END_BOUNDS : STAIR_START_BOUNDS;
            case MODE_STYPENKA2 -> atStart ? STYPENKA2_START_BOUNDS : STYPENKA2_END_BOUNDS;
            case MODE_STYPENKA2_REVERSED -> atStart ? STYPENKA2_END_BOUNDS : STYPENKA2_START_BOUNDS;
            case MODE_TWO_VODNOI_STAIRS_AUTO_UP_CCW, MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW ->
                atStart ? STYPENKA2_START_BOUNDS : STYPENKA2_END_BOUNDS;
            case MODE_TWO_VODNOI_STAIRS_AUTO_UP_CW, MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW ->
                atStart ? STYPENKA2_END_BOUNDS : STYPENKA2_START_BOUNDS;
            default -> atStart ? MAIN_START_BOUNDS : MAIN_END_BOUNDS;
        };
    }

    private static EndpointYBounds selectEndpointBounds(EndpointYBounds start, EndpointYBounds end,
                                                          boolean atStart, boolean reversed) {
        boolean selectedStart = reversed ? !atStart : atStart;
        return selectedStart ? start : end;
    }

    private static EndpointYBounds offsetEndpointBounds(boolean atStart, double pixels) {
        EndpointYBounds bounds = atStart ? MAIN_START_BOUNDS : MAIN_END_BOUNDS;
        return new EndpointYBounds(bounds.minY() - pixels, bounds.maxY() - pixels);
    }

    private static BlockPos getSupportPos(BlockPos pos, BlockState state) {
        return getSupportPos(pos, state.getValue(FACING));
    }

    private static BlockPos getSupportPos(BlockPos pos, Direction facing) {
        return pos.relative(facing.getOpposite());
    }

    private void updateSupportNeighbors(Level level, BlockPos pos, BlockState state) {
        for (Direction mountFacing : getMountFacings(state)) {
            level.updateNeighborsAt(getSupportPos(pos, mountFacing), this);
        }
    }

    static VoxelShape getGarlandShape(Direction facing, boolean stairSide) {
        return switch (facing) {
            case EAST -> stairSide ? EAST_STAIR_SHAPE : EAST_SHAPE;
            case SOUTH -> stairSide ? SOUTH_STAIR_SHAPE : SOUTH_SHAPE;
            case WEST -> stairSide ? WEST_STAIR_SHAPE : WEST_SHAPE;
            case NORTH -> stairSide ? NORTH_STAIR_SHAPE : NORTH_SHAPE;
            default -> stairSide ? EAST_STAIR_SHAPE : EAST_SHAPE;
        };
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        boolean dual = state.getValue(MODE) == MODE_DUAL;
        boolean stairSide = !dual && (state.getValue(MODE) == MODE_STAIR
            || state.getValue(MODE) == MODE_STAIR_REVERSED
            || (state.getValue(MODE) == MODE_AUTO && state.getValue(STAIR_SIDE)
                && !state.getValue(DIAGONAL_PAIR) && !state.getValue(SLAB_SUPPORT)
                && !state.getValue(TRAPDOOR_SUPPORT)));
        Direction facing = state.getValue(FACING);
        VoxelShape garlandShape = getGarlandShape(facing, stairSide);
        if (dual) garlandShape = Shapes.or(garlandShape, getGarlandShape(facing.getClockWise(), false));
        int snowLayers = state.getValue(SNOW_LAYERS);
        if (snowLayers == 0) return garlandShape;
        VoxelShape snowShape = Shapes.box(0.0D, 0.0D, 0.0D, 1.0D, snowLayers / 8.0D, 1.0D);
        return Shapes.or(garlandShape, snowShape);
    }

    @Override
    public void spawnDestroyByEntityParticles(Level level, Entity entity, BlockPos pos, BlockState state) {
        spawnGarlandParticles(level, pos, entity);
    }

    @Override
    public void spawnDestroyParticles(Level level, BlockPos pos, BlockState state) {
        spawnGarlandParticles(level, pos, null);
    }

    static void spawnGarlandParticles(Level level, BlockPos pos, Entity breaker) {
        RandomSource random = level.getRandom();
        int wireCount = 18;
        int bulbCount = 4;
        if (level instanceof ServerLevel serverLevel) {
            for (ServerPlayer recipient : serverLevel.players()) {
                if (recipient == breaker || recipient.distanceToSqr(
                    pos.getX() + 0.5D, pos.getY() + 0.5D, pos.getZ() + 0.5D
                ) > 64.0D * 64.0D) continue;
                for (int i = 0; i < wireCount; i++) {
                    sendParticle(serverLevel, recipient, ModGarlandParticles.GARLAND_WIRE, pos, random);
                }
                for (int i = 0; i < bulbCount; i++) {
                    sendParticle(serverLevel, recipient, ModGarlandParticles.GARLAND_BULB, pos, random);
                }
            }
            return;
        }
        if (!level.isClientSide()) return;
        for (int i = 0; i < wireCount; i++) addParticle(level, ModGarlandParticles.GARLAND_WIRE, pos, random);
        for (int i = 0; i < bulbCount; i++) addParticle(level, ModGarlandParticles.GARLAND_BULB, pos, random);
    }

    private static void sendParticle(ServerLevel level, ServerPlayer player, SimpleParticleType type,
                                     BlockPos pos, RandomSource random) {
        double relX = random.nextDouble();
        double relY = random.nextDouble();
        double relZ = random.nextDouble();
        level.sendParticles(player, type, false, true,
            pos.getX() + relX, pos.getY() + relY, pos.getZ() + relZ,
            0, relX - 0.5D, relY - 0.5D, relZ - 0.5D, 1.0D);
    }

    private static void addParticle(Level level, SimpleParticleType type, BlockPos pos, RandomSource random) {
        double relX = random.nextDouble();
        double relY = random.nextDouble();
        double relZ = random.nextDouble();
        level.addParticle(type,
            pos.getX() + relX, pos.getY() + relY, pos.getZ() + relZ,
            relX - 0.5D, relY - 0.5D, relZ - 0.5D);
    }

    private record PairVariant(boolean up, boolean reversed) {
    }

    private record EndpointYBounds(double minY, double maxY) {
    }

    private enum StairVariant { NONE, NORMAL, REVERSED }
}
