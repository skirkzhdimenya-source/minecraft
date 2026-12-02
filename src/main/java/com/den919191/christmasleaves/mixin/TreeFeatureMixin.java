package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.TreeFoliageReplacement;
import net.minecraft.world.level.levelgen.feature.TreeFeature;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Mixin(TreeFeature.class)
public abstract class TreeFeatureMixin {
    @ModifyArg(
        method = "lambda$doPlace$1",
        at = @At(
            value = "INVOKE",
            target = "Lnet/minecraft/world/level/levelgen/feature/foliageplacers/FoliagePlacer;createFoliage(Lnet/minecraft/world/level/WorldGenLevel;Lnet/minecraft/world/level/levelgen/feature/foliageplacers/FoliagePlacer$FoliageSetter;Lnet/minecraft/util/RandomSource;Lnet/minecraft/world/level/levelgen/feature/TreeFeature;ILnet/minecraft/world/level/levelgen/feature/foliageplacers/FoliagePlacer$FoliageAttachment;II)V"
        ),
        index = 1
    )
    private FoliagePlacer.FoliageSetter christmasCollection$wrapFoliageSetter(
        FoliagePlacer.FoliageSetter original
    ) {
        return TreeFoliageReplacement.wrapFoliageSetter(original);
    }
}
