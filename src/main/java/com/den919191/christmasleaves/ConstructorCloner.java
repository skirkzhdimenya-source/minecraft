package com.den919191.christmasleaves;

import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

final class ConstructorCloner {
    static Object clone(Class<?> targetClass, Object original, Class<?> propertiesClass, Object properties, Object replacementBlock) {
        List<Constructor<?>> constructors = new ArrayList<>(List.of(targetClass.getDeclaredConstructors()));
        constructors.sort((a, b) -> Integer.compare(a.getParameterCount(), b.getParameterCount()));
        RuntimeException lastFailure = null;

        for (Constructor<?> constructor : constructors) {
            try {
                Object[] args = buildArguments(constructor.getParameterTypes(), original, propertiesClass, properties, replacementBlock);
                constructor.setAccessible(true);
                return constructor.newInstance(args);
            } catch (Exception exception) {
                lastFailure = new RuntimeException("Could not clone " + targetClass.getName() + " using " + constructor, exception);
            }
        }
        throw new IllegalStateException("No usable constructor found for vanilla class " + targetClass.getName(), lastFailure);
    }

    private static Object[] buildArguments(Class<?>[] parameterTypes, Object original, Class<?> propertiesClass, Object properties, Object replacementBlock) throws IllegalAccessException {
        List<Field> fields = collectInstanceFields(original.getClass());
        Set<Field> used = new HashSet<>();
        Object[] args = new Object[parameterTypes.length];

        for (int i = 0; i < parameterTypes.length; i++) {
            Class<?> parameterType = parameterTypes[i];
            if (parameterType == propertiesClass) {
                args[i] = properties;
                continue;
            }
            if (replacementBlock != null && net.minecraft.world.level.block.Block.class.isAssignableFrom(parameterType) && parameterType.isInstance(replacementBlock)) {
                args[i] = replacementBlock;
                continue;
            }

            Field matchingField = null;
            for (Field field : fields) {
                if (used.contains(field)) continue;
                if (isCompatible(parameterType, field.getType())) {
                    matchingField = field;
                    break;
                }
            }
            if (matchingField == null) throw new IllegalArgumentException("No instance field available for constructor parameter " + parameterType.getName());
            matchingField.setAccessible(true);
            args[i] = matchingField.get(original);
            used.add(matchingField);
        }
        return args;
    }

    private static boolean isCompatible(Class<?> parameterType, Class<?> fieldType) {
        if (parameterType.isPrimitive()) return parameterType == fieldType;
        return parameterType.isAssignableFrom(fieldType);
    }

    private static List<Field> collectInstanceFields(Class<?> type) {
        List<Field> fields = new ArrayList<>();
        for (Class<?> current = type; current != null && current != Object.class; current = current.getSuperclass()) {
            for (Field field : current.getDeclaredFields()) {
                if (!Modifier.isStatic(field.getModifiers()) && !field.isSynthetic()) fields.add(field);
            }
        }
        return fields;
    }

    private ConstructorCloner() {
    }
}
