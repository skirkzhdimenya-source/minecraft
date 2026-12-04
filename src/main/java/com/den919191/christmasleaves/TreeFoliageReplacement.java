package com.den919191.christmasleaves;

import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacer;

public final class TreeFoliageReplacement {
    private static final ThreadLocal<Block> ACTIVE_LEAVES = new ThreadLocal<>();

    public static void begin(BlockState saplingState) {
        ACTIVE_LEAVES.remove();

        for (String saplingId : ModBlocks.SAPLINGS) {
            if (ModBlocks.getChristmasBlock(saplingId) != saplingState.getBlock()) continue;

            String leavesId = saplingId.substring(0, saplingId.length() - "_sapling".length()) + "_leaves";
            Block leaves = ModBlocks.getChristmasBlock(leavesId);
            if (leaves != null) ACTIVE_LEAVES.set(leaves);
            return;
        }
    }

    public static void end() {
        ACTIVE_LEAVES.remove();
    }

    public static BlockState replaceTreeDecoration(BlockState originalState) {
        if (ACTIVE_LEAVES.get() == null || originalState.getBlock() != Blocks.VINE) return originalState;
        Block christmasVine = ModBlocks.getChristmasBlock("vine");
        return christmasVine == null ? originalState : christmasVine.withPropertiesOf(originalState);
    }

    public static FoliagePlacer.FoliageSetter wrapFoliageSetter(FoliagePlacer.FoliageSetter original) {
        Block replacement = ACTIVE_LEAVES.get();
        if (replacement == null) return original;
        return new ChristmasFoliageSetter(original, replacement);
    }

    private static BlockState replaceLeaves(BlockState originalState, Block replacement) {
        if (!originalState.is(BlockTags.LEAVES)) return originalState;
        return replacement.withPropertiesOf(originalState);
    }

    private static final class ChristmasFoliageSetter implements FoliagePlacer.FoliageSetter {
        private final FoliagePlacer.FoliageSetter original;
        private final Block replacement;

        private ChristmasFoliageSetter(FoliagePlacer.FoliageSetter original, Block replacement) {
            this.original = original;
            this.replacement = replacement;
        }

        @Override
        public boolean isSet(BlockPos pos) {
            return original.isSet(pos);
        }

        @Override
        public void set(BlockPos pos, BlockState state) {
            original.set(pos, replaceLeaves(state, replacement));
        }
    }

    private TreeFoliageReplacement() {
    }
}
