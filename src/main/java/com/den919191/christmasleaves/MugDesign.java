package com.den919191.christmasleaves;

import net.minecraft.util.StringRepresentable;

public enum MugDesign implements StringRepresentable {
    CANDYCANE("candycane"),
    CREEPER("creeper"),
    FLANNEL("flannel"),
    GINGERBREAD("gingerbread"),
    PRESENT("present"),
    SPOTS("spots"),
    SNOWFLAKES("snowflakes"),
    SNOWMAN("snowman");

    private final String serializedName;

    MugDesign(String serializedName) {
        this.serializedName = serializedName;
    }

    @Override
    public String getSerializedName() {
        return this.serializedName;
    }
}
