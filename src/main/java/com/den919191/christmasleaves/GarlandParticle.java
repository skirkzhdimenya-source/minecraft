package com.den919191.christmasleaves;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.RandomSource;

public final class GarlandParticle extends SingleQuadParticle {
    private final SingleQuadParticle.Layer layer;

    private GarlandParticle(
        ClientLevel level,
        double x,
        double y,
        double z,
        double xa,
        double ya,
        double za,
        TextureAtlasSprite sprite
    ) {
        super(level, x, y, z, xa, ya, za, sprite);
        this.gravity = 1.0F;
        this.quadSize /= 2.0F;
        this.layer = SingleQuadParticle.Layer.bySprite(sprite);
    }

    @Override
    public SingleQuadParticle.Layer getLayer() {
        return this.layer;
    }

    public static final class Provider implements ParticleProvider<SimpleParticleType> {
        private final SpriteSet sprites;

        public Provider(SpriteSet sprites) {
            this.sprites = sprites;
        }

        @Override
        public Particle createParticle(
            SimpleParticleType options,
            ClientLevel level,
            double x,
            double y,
            double z,
            double xAux,
            double yAux,
            double zAux,
            RandomSource random
        ) {
            return new GarlandParticle(level, x, y, z, xAux, yAux, zAux, this.sprites.get(random));
        }
    }
}
