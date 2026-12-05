package com.den919191.christmasleaves.mixin;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.storage.loot.LootTable;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import java.util.Optional;
import java.util.Set;

@Mixin(EntityType.class)
public abstract class ChristmasMobLootMixin {
    private static final Set<String> MOB_IDS = Set.of(
        "christmas_witch", "christmas_iron_golem", "christmas_pig", "christmas_enderman",
        "christmas_slime", "christmas_bee", "christmas_creeper", "christmas_shulker"
    );
    @Inject(method = "getDefaultLootTable", at = @At("HEAD"), cancellable = true)
    private void christmas$reuseVanillaMobLoot(CallbackInfoReturnable<Optional<ResourceKey<LootTable>>> cir) {
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey((EntityType<?>) (Object) this);
        if (!"christmas_leaves".equals(id.getNamespace()) || !MOB_IDS.contains(id.getPath())) return;
        ResourceKey<LootTable> key = ResourceKey.create(Registries.LOOT_TABLE,
            Identifier.fromNamespaceAndPath("minecraft", "entities/" + id.getPath().substring("christmas_".length())));
        cir.setReturnValue(Optional.of(key));
    }
}
