# Minecraft 26.3 client reproduction profile

The following is the exact client mod list supplied on 2026-12-05 for reproducing the Christmas mob / spawn-egg rendering report. It describes the baseline with `christmas-collection-2.0.46.jar`; replace that one JAR with the candidate release when testing it, without silently dropping the other listed mods.

```text
appleskin-fabric-mc26.3-3.0.10.jar
audioplayer-fabric-2.5.2+26.3.jar
christmas-collection-2.0.46.jar
clientcommands-2.16.4.jar
cloth-config-fabric-26.3.159.jar
Configured-mc26.3-v1.9.8.jar
continuity-3.0.1+26.3.jar
CreativeCore_FABRIC_v2.14.24_mc26.3.jar
cristellib-fabric-26.3-3.1.13.jar
e4mc-fabric-6.2.3-modern.jar
e4mc-voice-bridge-1.2.0+26.3.jar
entity_model_features-3.3.12-26.3-fabric.jar
entity_texture_features-7.2.7-26.3-fabric.jar
fabric-api-0.168.0+26.3.jar
fabric-language-kotlin-1.14.2+kotlin.2.4.21.jar
ferritecore-9.0.0-fabric.jar
framework-fabric-26.3-0.13.27.jar
fwa+26.3-1.3.4.jar
fzzy_config-0.7.7+fix3+26.3.jar
geckolib-fabric-26.3-5.5.7.jar
ImmediatelyFast-Fabric-1.17.1+26.3.jar
iris-fabric-1.11.7+mc26.3.jar
ItemPhysic_FABRIC_v1.8.18_mc26.3.jar
Jade-mc26.3-Fabric-26.3.5.jar
jei-26.3-fabric-31.14.0.72.jar
journeymap-fabric-26.3-6.0.10.jar
Kiwi-mc26.3-Fabric-26.3.1.jar
lambdynamiclights-4.13.0+26.3.jar
libjf-26.3.1.jar
litematica-fabric-26.3-0.29.1.jar
lithium-fabric-0.26.3+mc26.3.jar
macos-input-fixes-1.16.jar
malilib-fabric-26.3-0.30.2.jar
mcw-holidays-1.1.3-mc26.3fabric.jar
mezz_config-26.3-fabric-0.7.1.jar
modmenu-21.0.0.jar
moreculling-fabric-26.3-1.9.1.jar
NaturesCompass-26.3-2.5.1-fabric.jar
notenoughanimations-fabric-1.12.7-mc26.3.jar
placeholder-api-3.2.0+26.3.jar
punchy_puppies-2.0.5-fabric-26.3.jar
punchy-3.2a-fabric-26.3.jar
reeses-sodium-options-fabric-2.2.5+mc26.3.jar
respackopts-26.3.0.jar
shulkerboxtooltip-fabric-5.4.3+26.3.jar
SnowRealMagic-mc26.3-Fabric-26.3.1.jar
sodium-extra-fabric-0.9.5+mc26.3.jar
sodium-fabric-0.9.2+mc26.3.jar
SubtleEffects-fabric-26.3-1.15.1-hotfix.1.jar
voicechat-fabric-2.6.27+26.3.jar
wadvanced-xray-fabric-26.3.0.4.jar
wfreecam-fabric-1.5.1+mc26.3.jar
WI-Zoom-1.7-MC26.3.jar
worldedit-mod-7.4.6.jar
```

Enabled resource packs: Fresh Animations and the user's winter/Christmas resource pack (exact ZIP/version not specified). Keep Sodium, Iris, EMF, ETF, Fresh Animations and the winter/Christmas pack enabled for primary client reproduction; use controlled isolation only as a diagnostic after code/resource checks.
