package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ChristmasLeaves;
import net.minecraft.client.resources.SplashManager;
import net.minecraft.network.chat.Component;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.profiling.ProfilerFiller;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.io.BufferedReader;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

@Mixin(SplashManager.class)
public abstract class SplashManagerMixin {
    @Shadow
    private List<Component> splashes;

    @Inject(method = "apply", at = @At("TAIL"))
    private void christmas$appendHolidaySplashes(
        List<Component> preparedSplashes,
        ResourceManager resourceManager,
        ProfilerFiller profiler,
        CallbackInfo ci
    ) {
        try (BufferedReader reader = resourceManager.openAsReader(ChristmasLeaves.id("texts/splashes.txt"))) {
            List<Component> combined = new ArrayList<>(this.splashes);
            reader.lines()
                .map(String::strip)
                .filter(line -> !line.isEmpty() && !line.startsWith("#"))
                .map(Component::literal)
                .forEach(combined::add);
            this.splashes = List.copyOf(combined);
        } catch (IOException exception) {
            throw new IllegalStateException("Could not load Christmas splash texts", exception);
        }
    }
}
