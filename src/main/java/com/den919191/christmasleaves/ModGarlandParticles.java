package com.den919191.christmasleaves;

import net.fabricmc.fabric.api.particle.v1.FabricParticleTypes;
import net.minecraft.core.Registry;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.BuiltInRegistries;

public final class ModGarlandParticles {
    public static final SimpleParticleType GARLAND_WIRE = FabricParticleTypes.simple();
    public static final SimpleParticleType GARLAND_BULB = FabricParticleTypes.simple();

    public static void initialize() {
        Registry.register(BuiltInRegistries.PARTICLE_TYPE, ChristmasLeaves.id("garland_wire"), GARLAND_WIRE);
        Registry.register(BuiltInRegistries.PARTICLE_TYPE, ChristmasLeaves.id("garland_bulb"), GARLAND_BULB);
    }

    private ModGarlandParticles() {
    }
}
