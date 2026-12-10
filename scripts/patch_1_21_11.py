#!/usr/bin/env python3
"""Apply audited Minecraft 1.21.11 Mojang-mapping compatibility changes."""
from __future__ import annotations

import re
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit("usage: python patch_1_21_11.py <extracted-project-directory>")

root = Path(sys.argv[1]).resolve()
if not (root / "build.gradle").is_file():
    raise SystemExit(f"Not a THE ANONYMOUS Gradle project: {root}")


def edit(rel: str, transforms) -> None:
    path = root / rel
    if not path.is_file():
        raise SystemExit(f"Required source file missing: {path}")
    text = path.read_text(encoding="utf-8")
    original = text
    for old, new in transforms:
        # Import insertions must be idempotent: the anchor import remains after insertion.
        if old.startswith("import ") and new.startswith(old):
            added_import = new.splitlines()[-1]
            if added_import not in text:
                if old not in text:
                    raise SystemExit(f"Patch context not found in {rel}: {old[:90]!r}")
                text = text.replace(old, new)
        elif old in text:
            text = text.replace(old, new)
        elif new not in text:
            raise SystemExit(f"Patch context not found in {rel}: {old[:90]!r}")
    if text != original:
        path.write_text(text, encoding="utf-8")


src = "src/main/java/dev/kuku/theanonymous/"
edit(src + "AbilitySystem.java", [
    ("import net.minecraft.world.phys.ClipContext;", "import net.minecraft.world.level.ClipContext;"),
    ("hunter.getServer()", "hunter.level().getServer()"),
    ("hunter.serverLevel()", "(ServerLevel) hunter.level()"),
    ("target.serverLevel()", "(ServerLevel) target.level()"),
])

edit(src + "AnonymityController.java", [
    ("hunter.getServer()", "hunter.level().getServer()"),
    ("sender.getServer()", "sender.level().getServer()"),
    ("sender.getGameProfile().getName()", "sender.getGameProfile().name()"),
])

edit(src + "AnonymousCommands.java", [
    ("import net.minecraft.server.level.ServerPlayer;", "import net.minecraft.server.level.ServerPlayer;\nimport net.minecraft.server.permissions.Permissions;"),
    ("source.hasPermission(2)", "source.permissions().hasPermission(Permissions.COMMANDS_ADMIN)"),
    (".getGameProfile().getName()", ".getGameProfile().name()"),
])

edit(src + "CombatSystem.java", [
    ("victim.getServer()", "victim.level().getServer()"),
    (".getGameProfile().getName()", ".getGameProfile().name()"),
    ("profile.getName()", "profile.name()"),
])

edit(src + "GodDialogue.java", [
    ("import net.minecraft.network.chat.Component;", "import net.minecraft.network.chat.Component;\nimport net.minecraft.network.chat.MutableComponent;"),
    ("StateStore.get(hunter.getServer())", "StateStore.get(hunter.level().getServer())"),
    ("Component header = Component.literal(", "MutableComponent header = Component.literal("),
    ("speak(hunter.getServer(), hunter, lines);", "speak(hunter.level().getServer(), hunter, lines);"),
    ('"I have not forgotten you. I am simply allowing you to think.");',
     '"I have not forgotten you. I am simply allowing you to think.",\n'
     '                    "Anonymity is not an absence. It is a weapon you have not learned to hold.",\n'
     '                    "Even the smallest star is visible only because the dark surrounds it.",\n'
     '                    "Do not confuse my silence with a lack of interest.");'),
    ('"You have grown. I have grown less patient.");',
     '"You have grown. I have grown less patient.",\n'
     '                    "I no longer need to remind you that every opponent is studying you.",\n'
     '                    "A victory repeated the same way becomes a weakness.",\n'
     '                    "You wanted to be noticed. Now learn to survive being watched.");'),
    ('"Your enemies are studying you. Change the answer.");',
     '"Your enemies are studying you. Change the answer.",\n'
     '                    "You are not feared because you are strong. You are feared because you are difficult to predict.",\n'
     '                    "Let them prepare for the Hunter you were yesterday.");'),
    ('"When the silence breaks, let it be by your choice.");',
     '"When the silence breaks, let it be by your choice.",\n'
     '                    "I have outlived every prayer ever spoken to me. Do not mistake age for mercy.",\n'
     '                    "The world is not waiting for its judge. It is waiting for its consequence.",\n'
     '                    "There are no witnesses in the place you are going.");'),
])

edit(src + "TaskManager.java", [
    ("import net.minecraft.world.item.Items;", "import net.minecraft.world.item.Items;\nimport net.minecraft.world.entity.EquipmentSlot;"),
    ("designated.getGameProfile().getName()", "designated.getGameProfile().name()"),
])

# Armor-slot iterators were removed; read the four concrete equipment slots.
task_path = root / (src + "TaskManager.java")
task_text = task_path.read_text(encoding="utf-8")
task_text, n1 = re.subn(
    r"private static boolean hasFullDiamondArmor\(Player player\) \{.*?\n    \}",
    """private static boolean hasFullDiamondArmor(Player player) {
        return player.getItemBySlot(EquipmentSlot.HEAD).is(Items.DIAMOND_HELMET)
                && player.getItemBySlot(EquipmentSlot.CHEST).is(Items.DIAMOND_CHESTPLATE)
                && player.getItemBySlot(EquipmentSlot.LEGS).is(Items.DIAMOND_LEGGINGS)
                && player.getItemBySlot(EquipmentSlot.FEET).is(Items.DIAMOND_BOOTS);
    }""",
    task_text,
    count=1,
    flags=re.S,
)
task_text, n2 = re.subn(
    r"private static boolean hasFullNetheriteArmor\(Player player\) \{.*?\n    \}",
    """private static boolean hasFullNetheriteArmor(Player player) {
        return player.getItemBySlot(EquipmentSlot.HEAD).is(Items.NETHERITE_HELMET)
                && player.getItemBySlot(EquipmentSlot.CHEST).is(Items.NETHERITE_CHESTPLATE)
                && player.getItemBySlot(EquipmentSlot.LEGS).is(Items.NETHERITE_LEGGINGS)
                && player.getItemBySlot(EquipmentSlot.FEET).is(Items.NETHERITE_BOOTS);
    }""",
    task_text,
    count=1,
    flags=re.S,
)
if n1 == 0 and "player.getItemBySlot(EquipmentSlot.HEAD).is(Items.DIAMOND_HELMET)" not in task_text:
    raise SystemExit("Diamond armor detector patch context not found")
if n2 == 0 and "player.getItemBySlot(EquipmentSlot.HEAD).is(Items.NETHERITE_HELMET)" not in task_text:
    raise SystemExit("Netherite armor detector patch context not found")
task_path.write_text(task_text, encoding="utf-8")

edit(src + "TheAnonymousMod.java", [
    ("player.getServer()", "player.level().getServer()"),
    ("newPlayer.getServer()", "newPlayer.level().getServer()"),
])


# Add an administrator-only progression override without resetting the active hunt.
commands_path = src + "AnonymousCommands.java"
edit(commands_path, [
    (
        '                .then(Commands.literal("ability")',
        '                .then(Commands.literal("unlockall").requires(source -> source.permissions().hasPermission(Permissions.COMMANDS_ADMIN))\n'
        '                        .executes(context -> unlockAll(context.getSource(), null))\n'
        '                        .then(Commands.argument("player", EntityArgument.player())\n'
        '                                .executes(context -> unlockAll(context.getSource(), EntityArgument.getPlayer(context, "player")))))\n'
        '                .then(Commands.literal("ability")'
    ),
    (
        '    private static int activate(CommandSourceStack source, String ability)',
        '''    private static int unlockAll(CommandSourceStack source, ServerPlayer requestedTarget) {
        MinecraftServer server = source.getServer();
        AnonymousData data = StateStore.get(server);
        if (!data.hasHunter()) {
            source.sendFailure(Component.literal("There is no active Anonymous Hunter to unlock."));
            return 0;
        }
        if (requestedTarget != null && !data.isHunter(requestedTarget.getUUID())) {
            source.sendFailure(Component.literal("The specified player is not the active Anonymous Hunter."));
            return 0;
        }

        data.tier = 4;
        data.tasksCompletedInTier = 2;
        data.activeTask = null;
        data.completedTaskIdsThisTier.clear();
        data.completedTaskIdsThisTier.add("elite_target");
        data.completedTaskIdsThisTier.add("survive_final_trial");
        data.unlockedAbilities.addAll(java.util.Set.of(
                "void_strike", "shadow_step", "predator", "gods_wrath", "divine_execution"));
        data.divineExecutionUnlocked = true;
        data.pvpWinStreak = 0;
        data.abilityCooldowns.clear();
        StateStore.save(server);

        ServerPlayer hunter = onlineHunter(server, data);
        if (hunter != null) {
            hunter.sendSystemMessage(Component.literal("✦ THE GOD HAS REMOVED ALL LIMITS ✦")
                    .withStyle(ChatFormatting.DARK_PURPLE, ChatFormatting.BOLD));
            hunter.sendSystemMessage(Component.literal("All four tiers completed. Every ability is unlocked.")
                    .withStyle(ChatFormatting.LIGHT_PURPLE));
            hunter.sendSystemMessage(Component.literal("DIVINE EXECUTION is now permanently active for this hunt.")
                    .withStyle(ChatFormatting.DARK_PURPLE));
        }
        source.sendSuccess(() -> Component.literal("Unlocked every ability and advanced " + data.hunterName + " to Tier IV. Divine Execution is active."), true);
        TheAnonymousMod.LOGGER.warn("ADMIN {} granted all tiers and abilities to active Hunter {} ({}).",
                source.getTextName(), data.hunterName, data.hunterUuid);
        return 1;
    }

    private static int activate(CommandSourceStack source, String ability)'''
    )
]);

print(f"Applied/verified THE ANONYMOUS Minecraft 1.21.11 compatibility patch: {root}")
