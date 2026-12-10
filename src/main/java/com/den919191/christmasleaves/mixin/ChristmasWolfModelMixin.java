package com.den919191.christmasleaves.mixin;

import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

import com.den919191.christmasleaves.ChristmasWolfRenderStateAccess;
import com.den919191.christmasleaves.ModItems;
import net.minecraft.client.model.animal.wolf.WolfModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.state.WolfRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(WolfModel.class)
public abstract class ChristmasWolfModelMixin {
    @Unique
    private static final Map<ModelPart, Boolean> christmas$originalEarVisibility = new WeakHashMap<>();

    @Unique
    private static final Map<ModelPart, List<ModelPart.Cube>> christmas$originalAdultHeadCubes = new WeakHashMap<>();

    @Inject(method = "setupAnim", at = @At("TAIL"))
    private void christmas$toggleHatEars(WolfRenderState state, CallbackInfo ci) {
        ModelPart root = ((WolfModel) (Object) this).root();
        boolean hasHat = ((ChristmasWolfRenderStateAccess) state).christmas$hasHat();
        christmas$updateNamedEarParts(root, hasHat);
        christmas$updateAdultWolfEarCubes(root, hasHat);
    }

    @Unique
    private static void christmas$updateNamedEarParts(ModelPart parent, boolean hide) {
        Map<String, ModelPart> children =
            ((ChristmasModelPartAccessor) (Object) parent).christmas$getChildren();
        for (Map.Entry<String, ModelPart> entry : children.entrySet()) {
            ModelPart child = entry.getValue();
            String name = entry.getKey().toLowerCase(java.util.Locale.ROOT);
            if (name.contains("left_ear") || name.contains("right_ear")) {
                if (hide) {
                    christmas$originalEarVisibility.putIfAbsent(child, child.visible);
                    child.visible = false;
                } else {
                    Boolean original = christmas$originalEarVisibility.remove(child);
                    if (original != null) {
                        child.visible = original;
                    }
                }
            }
            christmas$updateNamedEarParts(child, hide);
        }
    }

    @Unique
    private static void christmas$updateAdultWolfEarCubes(ModelPart root, boolean hide) {
        Map<String, ModelPart> rootChildren =
            ((ChristmasModelPartAccessor) (Object) root).christmas$getChildren();
        ModelPart head = rootChildren.get("head");
        if (head == null) {
            return;
        }
        Map<String, ModelPart> headChildren =
            ((ChristmasModelPartAccessor) (Object) head).christmas$getChildren();
        ModelPart realHead = headChildren.get("real_head");
        if (realHead == null) {
            return;
        }

        ChristmasModelPartAccessor accessor = (ChristmasModelPartAccessor) (Object) realHead;
        if (hide) {
            List<ModelPart.Cube> original = christmas$originalAdultHeadCubes.get(realHead);
            if (original == null && accessor.christmas$getCubes().size() == 4) {
                original = List.copyOf(accessor.christmas$getCubes());
                christmas$originalAdultHeadCubes.put(realHead, original);
            }
            if (original != null && original.size() == 4) {
                accessor.christmas$setCubes(List.of(original.get(0), original.get(3)));
            }
        } else {
            List<ModelPart.Cube> original = christmas$originalAdultHeadCubes.remove(realHead);
            if (original != null) {
                accessor.christmas$setCubes(original);
            }
        }
    }
}
