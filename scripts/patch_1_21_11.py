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


# Remember armor before the death callback so trial credit is not lost when
# vanilla death-drop handling empties equipment slots.
combat_path = root / (src + "CombatSystem.java")
combat_text = combat_path.read_text(encoding="utf-8")
combat_replacements = [
    (
        "import net.minecraft.world.entity.LivingEntity;",
        "import net.minecraft.world.entity.LivingEntity;\nimport net.minecraft.world.entity.EquipmentSlot;\nimport net.minecraft.world.item.Items;"
    ),
    (
        "    private static final Map<UUID, Map<UUID, Long>> RECENT_ATTACKERS = new HashMap<>();",
        "    private static final Map<UUID, Map<UUID, Long>> RECENT_ATTACKERS = new HashMap<>();\n"
        "    private static final Map<UUID, ArmorSnapshot> RECENT_ARMOR_SNAPSHOTS = new HashMap<>();"
    ),
    (
        "        RECENT_ATTACKERS.clear();",
        "        RECENT_ATTACKERS.clear();\n        RECENT_ARMOR_SNAPSHOTS.clear();"
    ),
    (
        "        long now = victim.level().getServer().overworld().getGameTime();\n"
        "        RECENT_ATTACKERS.computeIfAbsent",
        "        long now = victim.level().getServer().overworld().getGameTime();\n"
        "        RECENT_ARMOR_SNAPSHOTS.put(victim.getUUID(), captureArmor(victim, now));\n"
        "        RECENT_ATTACKERS.computeIfAbsent"
    ),
    (
        "        MinecraftServer server = victim.level().getServer();\n"
        "        PlayerKiller killer = directPlayerKiller(source);",
        "        MinecraftServer server = victim.level().getServer();\n"
        "        ArmorSnapshot victimArmor = RECENT_ARMOR_SNAPSHOTS.remove(victim.getUUID());\n"
        "        PlayerKiller killer = directPlayerKiller(source);"
    ),
    (
        "        onAnonymousKill(server, killer, victim);",
        "        onAnonymousKill(server, killer, victim, victimArmor);"
    ),
    (
        "    private static void onAnonymousKill(MinecraftServer server, PlayerKiller killer, ServerPlayer victim) {",
        "    private static void onAnonymousKill(MinecraftServer server, PlayerKiller killer, ServerPlayer victim, ArmorSnapshot victimArmor) {"
    ),
    (
        "        // Progression is still credited if the shooter disconnected after firing.\n"
        "        TaskManager.onDirectKill(server, onlineHunter, victim, engaged, attackers.size());",
        "        // Use the last pre-death equipment snapshot; fall back to current slots only if none exists.\n"
        "        boolean recentSnapshot = victimArmor != null && now - victimArmor.capturedAtTick() <= 40L;\n"
        "        boolean woreFullDiamondArmor = recentSnapshot ? victimArmor.fullDiamond() : hasFullDiamondArmor(victim);\n"
        "        boolean woreFullNetheriteArmor = recentSnapshot ? victimArmor.fullNetherite() : hasFullNetheriteArmor(victim);\n"
        "        // Progression is still credited if the shooter disconnected after firing.\n"
        "        TaskManager.onDirectKill(server, onlineHunter, victim, engaged, attackers.size(),\n"
        "                woreFullDiamondArmor, woreFullNetheriteArmor);"
    ),
    (
        "    public static void tick(MinecraftServer server) {\n"
        "        long now = server.overworld().getGameTime();\n"
        "        long window = AnonymousConfig.get().combatWindowSeconds * 20L;",
        "    public static void tick(MinecraftServer server) {\n"
        "        long now = server.overworld().getGameTime();\n"
        "        for (ServerPlayer online : server.getPlayerList().getPlayers()) {\n"
        "            RECENT_ARMOR_SNAPSHOTS.put(online.getUUID(), captureArmor(online, now));\n"
        "        }\n"
        "        RECENT_ARMOR_SNAPSHOTS.entrySet().removeIf(entry -> now - entry.getValue().capturedAtTick() > 40L);\n"
        "        long window = AnonymousConfig.get().combatWindowSeconds * 20L;"
    ),
    (
        "    public static void permanentlyBan(MinecraftServer server, ServerPlayer victim, String reason) {",
        "    private static ArmorSnapshot captureArmor(ServerPlayer player, long tick) {\n"
        "        return new ArmorSnapshot(hasFullDiamondArmor(player), hasFullNetheriteArmor(player), tick);\n"
        "    }\n\n"
        "    private static boolean hasFullDiamondArmor(ServerPlayer player) {\n"
        "        return player.getItemBySlot(EquipmentSlot.HEAD).is(Items.DIAMOND_HELMET)\n"
        "                && player.getItemBySlot(EquipmentSlot.CHEST).is(Items.DIAMOND_CHESTPLATE)\n"
        "                && player.getItemBySlot(EquipmentSlot.LEGS).is(Items.DIAMOND_LEGGINGS)\n"
        "                && player.getItemBySlot(EquipmentSlot.FEET).is(Items.DIAMOND_BOOTS);\n"
        "    }\n\n"
        "    private static boolean hasFullNetheriteArmor(ServerPlayer player) {\n"
        "        return player.getItemBySlot(EquipmentSlot.HEAD).is(Items.NETHERITE_HELMET)\n"
        "                && player.getItemBySlot(EquipmentSlot.CHEST).is(Items.NETHERITE_CHESTPLATE)\n"
        "                && player.getItemBySlot(EquipmentSlot.LEGS).is(Items.NETHERITE_LEGGINGS)\n"
        "                && player.getItemBySlot(EquipmentSlot.FEET).is(Items.NETHERITE_BOOTS);\n"
        "    }\n\n"
        "    public static void permanentlyBan(MinecraftServer server, ServerPlayer victim, String reason) {"
    ),
    (
        "    private record PlayerKiller(UUID uuid, String name, ServerPlayer onlinePlayer) {}",
        "    private record ArmorSnapshot(boolean fullDiamond, boolean fullNetherite, long capturedAtTick) {}\n"
        "    private record PlayerKiller(UUID uuid, String name, ServerPlayer onlinePlayer) {}"
    )
]
for old, new in combat_replacements:
    if old not in combat_text:
        if new not in combat_text:
            raise SystemExit(f"CombatSystem armor-snapshot patch context missing: {old[:110]!r}")
    else:
        combat_text = combat_text.replace(old, new, 1)
combat_path.write_text(combat_text, encoding="utf-8")

# Award armor trials from the pre-death gear snapshot.
edit(src + "TaskManager.java", [
    (
        "public static void onDirectKill(MinecraftServer server, ServerPlayer hunter, ServerPlayer victim, boolean engaged, int recentAttackers)",
        "public static void onDirectKill(MinecraftServer server, ServerPlayer hunter, ServerPlayer victim, boolean engaged, int recentAttackers, boolean woreFullDiamondArmor, boolean woreFullNetheriteArmor)"
    ),
    ("firstKillOfVictim && hasFullDiamondArmor(victim)", "firstKillOfVictim && woreFullDiamondArmor"),
    ("firstKillOfVictim && hasFullNetheriteArmor(victim)", "firstKillOfVictim && woreFullNetheriteArmor")
])

# Show the requested visible name and restore ordinary name display on removal.
edit(src + "AnonymityController.java", [
    ("team.setDisplayName(Component.literal(\"???\"));", "team.setDisplayName(Component.literal(\"*???*\"));"),
    ("team.setNameTagVisibility(config.concealNametag ? Team.Visibility.NEVER : Team.Visibility.ALWAYS);",
     "team.setNameTagVisibility(Team.Visibility.ALWAYS);"),
    ("team.setColor(ChatFormatting.BLACK);",
     "team.setColor(ChatFormatting.DARK_PURPLE);"),
    ("        scoreboard.addPlayerToTeam(hunter.getScoreboardName(), team);",
     "        scoreboard.addPlayerToTeam(hunter.getScoreboardName(), team);\n"
     "        hunter.setCustomName(Component.literal(\"*???*\").withStyle(ChatFormatting.DARK_PURPLE, ChatFormatting.BOLD));\n"
     "        hunter.setCustomNameVisible(true);"),
    ("        PlayerTeam team = scoreboard.getPlayerTeam(TEAM_NAME);\n"
     "        if (team != null) scoreboard.removePlayerFromTeam(scoreboardName, team);",
     "        PlayerTeam team = scoreboard.getPlayerTeam(TEAM_NAME);\n"
     "        if (team != null) scoreboard.removePlayerFromTeam(scoreboardName, team);\n"
     "        for (ServerPlayer player : server.getPlayerList().getPlayers()) {\n"
     "            if (player.getScoreboardName().equals(scoreboardName)) {\n"
     "                if (player.getCustomName() != null && \"*???*\".equals(player.getCustomName().getString())) {\n"
     "                    player.setCustomName(null);\n"
     "                    player.setCustomNameVisible(false);\n"
     "                }\n"
     "                break;\n"
     "            }\n"
     "        }")
])

# Make tab-completion list every selectable ability, including passive Divine Execution.
edit(src + "AnonymousCommands.java", [
    (
        '.then(Commands.argument("ability", StringArgumentType.word()).executes(context -> activate(context.getSource(), StringArgumentType.getString(context, "ability"))))',
        '.then(Commands.argument("ability", StringArgumentType.word())\n'
        '                        .suggests((context, builder) -> net.minecraft.commands.SharedSuggestionProvider.suggest(\n'
        '                                java.util.List.of("void_strike", "shadow_step", "predator", "gods_wrath", "divine_execution"), builder))\n'
        '                        .executes(context -> activate(context.getSource(), StringArgumentType.getString(context, "ability"))))'
    )
])

# Replace God chat lines with a typewriter action-bar message.
god_path = root / (src + "GodDialogue.java")
god_text = god_path.read_text(encoding="utf-8")
god_pairs = [
    (
        "import java.util.ArrayList;\nimport java.util.List;",
        "import java.util.ArrayList;\nimport java.util.HashMap;\nimport java.util.Iterator;\nimport java.util.List;\nimport java.util.Map;\nimport java.util.UUID;"
    ),
    (
        "    private static final int MAX_HISTORY = 24;",
        "    private static final int MAX_HISTORY = 24;\n"
        "    private static final long TYPEWRITER_TICKS_PER_CHARACTER = 2L;\n"
        "    private static final long FINAL_MESSAGE_HOLD_TICKS = 80L;\n"
        "    private static final Map<UUID, HudMessage> HUD_MESSAGES = new HashMap<>();"
    ),
    (
        "    public static void privateMessage(ServerPlayer hunter, String line) {\n"
        "        AnonymousData data = StateStore.get(hunter.level().getServer());\n"
        "        MutableComponent header = Component.literal(\"THE GOD  //  \" + stageName(data.tier))\n"
        "                .withStyle(ChatFormatting.DARK_PURPLE, ChatFormatting.BOLD);\n"
        "        Component body = Component.literal(\"\\n“\" + line + \"”\")\n"
        "                .withStyle(ChatFormatting.LIGHT_PURPLE, ChatFormatting.ITALIC);\n"
        "        hunter.sendSystemMessage(header.append(body));\n"
        "    }",
        "    public static void privateMessage(ServerPlayer hunter, String line) {\n"
        "        if (hunter == null || line == null || line.isBlank()) return;\n"
        "        long now = hunter.level().getServer().overworld().getGameTime();\n"
        "        HUD_MESSAGES.put(hunter.getUUID(), new HudMessage(\"THE GOD: “\" + line + \"”\", now));\n"
        "    }\n\n"
        "    public static void clearTransientState() {\n"
        "        HUD_MESSAGES.clear();\n"
        "    }\n\n"
        "    private static void tickHudMessages(MinecraftServer server) {\n"
        "        long now = server.overworld().getGameTime();\n"
        "        Iterator<Map.Entry<UUID, HudMessage>> iterator = HUD_MESSAGES.entrySet().iterator();\n"
        "        while (iterator.hasNext()) {\n"
        "            Map.Entry<UUID, HudMessage> entry = iterator.next();\n"
        "            ServerPlayer player = server.getPlayerList().getPlayer(entry.getKey());\n"
        "            if (player == null) {\n"
        "                iterator.remove();\n"
        "                continue;\n"
        "            }\n"
        "            HudMessage message = entry.getValue();\n"
        "            long elapsed = Math.max(0L, now - message.startedAtTick());\n"
        "            int length = message.text().length();\n"
        "            long typingFinishedAt = Math.max(0L, (long) (length - 1) * TYPEWRITER_TICKS_PER_CHARACTER);\n"
        "            if (elapsed > typingFinishedAt + FINAL_MESSAGE_HOLD_TICKS) {\n"
        "                player.displayClientMessage(Component.empty(), true);\n"
        "                iterator.remove();\n"
        "                continue;\n"
        "            }\n"
        "            int visibleCharacters = elapsed >= typingFinishedAt ? length\n"
        "                    : Math.min(length, 1 + (int) (elapsed / TYPEWRITER_TICKS_PER_CHARACTER));\n"
        "            String visible = message.text().substring(0, visibleCharacters);\n"
        "            player.displayClientMessage(Component.literal(visible)\n"
        "                    .withStyle(ChatFormatting.LIGHT_PURPLE, ChatFormatting.ITALIC), true);\n"
        "        }\n"
        "    }\n\n"
        "    private record HudMessage(String text, long startedAtTick) {}"
    ),
    (
        "    public static void tick(MinecraftServer server) {\n"
        "        AnonymousData data = StateStore.get(server);",
        "    public static void tick(MinecraftServer server) {\n"
        "        tickHudMessages(server);\n"
        "        AnonymousData data = StateStore.get(server);"
    )
]
for old, new in god_pairs:
    if old not in god_text:
        if new not in god_text:
            raise SystemExit(f"GodDialogue HUD patch context missing: {old[:110]!r}")
    else:
        god_text = god_text.replace(old, new, 1)
god_path.write_text(god_text, encoding="utf-8")

# Make the client-side overhead label use the exact requested text.
mixin_path = root / "src/main/java/dev/kuku/theanonymous/client/AvatarRendererMixin.java"
if not mixin_path.is_file():
    raise SystemExit(f"Avatar renderer mixin missing: {mixin_path}")
mixin_text = mixin_path.read_text(encoding="utf-8")
if 'Component.literal("???")' in mixin_text:
    mixin_text = mixin_text.replace('Component.literal("???")', 'Component.literal("*???*")')
elif 'Component.literal("*???*")' not in mixin_text:
    raise SystemExit("AvatarRendererMixin scoreText patch context missing")
mixin_path.write_text(mixin_text, encoding="utf-8")

# Remove all purple/colored skin pixels while retaining the original alpha mask.
from PIL import Image
skin_path = root / "src/main/resources/assets/theanonymous/textures/entity/black_skin.png"
if not skin_path.is_file():
    raise SystemExit(f"Black skin texture missing: {skin_path}")
with Image.open(skin_path) as source_image:
    rgba = source_image.convert("RGBA")
    rgba.putdata([(0, 0, 0, alpha) for _red, _green, _blue, alpha in rgba.getdata()])
    rgba.save(skin_path, format="PNG", optimize=True)

# Ensure transient HUD messages do not leak between integrated/dedicated server sessions.
edit(src + "TheAnonymousMod.java", [
    ("            AbilitySystem.clearTransientState();",
     "            AbilitySystem.clearTransientState();\n            GodDialogue.clearTransientState();")
])

print(f"Applied/verified THE ANONYMOUS Minecraft 1.21.11 compatibility patch: {root}")


# ---------------------------------------------------------------------------
# THE GOD'S PRESENCE: adaptive combat awareness, interventions, and memory.
# This class is injected after the compatibility patch so it uses the final
# 1.21.11 Mojang-mapped source API directly.
# ---------------------------------------------------------------------------
presence_path = root / (src + "GodPresenceSystem.java")
presence_code = r'''package dev.kuku.theanonymous;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraft.world.phys.Vec3;

public final class GodPresenceSystem {
    private static final long COMBAT_MEMORY_TICKS = 200L;
    private static final long ARMOR_REPAIR_INTERVAL = 100L;
    private static final long ARMOR_WARNING_REMAINING = 100L;
    private static final long PURSUIT_DURATION = 200L;
    private static final long PURSUIT_COOLDOWN = 1200L;
    private static final long PROTECTION_COOLDOWN = 2400L;
    private static final long MOMENTUM_COOLDOWN = 400L;
    private static final long MOMENTUM_WINDOW = 120L;
    private static final int MEMORY_LIMIT = 512;
    private static final EquipmentSlot[] ARMOR_SLOTS = {
            EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET
    };

    private static final Map<UUID, HunterState> HUNTERS = new HashMap<>();
    private static final Map<UUID, OpponentMemory> OPPONENTS = new HashMap<>();
    private static Path memoryFile;
    private static boolean memoryLoaded;
    private static boolean memoryDirty;
    private static long lastMemorySaveTick;

    private GodPresenceSystem() {}

    public static void clearTransientState() {
        HUNTERS.clear();
        OPPONENTS.clear();
        memoryFile = null;
        memoryLoaded = false;
        memoryDirty = false;
        lastMemorySaveTick = 0L;
    }

    public static void tick(MinecraftServer server) {
        if (server == null) return;

        AnonymousData data = StateStore.get(server);
        if (!data.hasHunter()) return;

        ServerPlayer hunter = null;
        for (ServerPlayer candidate : server.getPlayerList().getPlayers()) {
            if (data.isHunter(candidate.getUUID())) {
                hunter = candidate;
                break;
            }
        }
        if (hunter == null || !hunter.isAlive()) return;

        long now = server.overworld().getGameTime();
        ensureMemoryLoaded(server);
        HunterState state = HUNTERS.computeIfAbsent(hunter.getUUID(), ignored -> new HunterState());
        state.lastSeenTick = now;

        processHunterHealth(hunter, state, now);

        ServerPlayer target = selectTarget(hunter);
        if (target != null) {
            processTarget(server, hunter, target, state, now);
        } else {
            state.currentTarget = null;
            state.previousTargetDistance = Double.NaN;
            state.previousTargetHealth = Float.NaN;
        }

        boolean combatActive = now - state.lastCombatTick <= COMBAT_MEMORY_TICKS;
        if (combatActive) {
            preserveArmor(hunter, state, now);
            protectHunter(hunter, state, now);
            warnAboutSurroundings(server, hunter, state, now);
        }

        renderPursuit(hunter, state, now);
        saveMemoryIfNeeded(now);
    }

    private static ServerPlayer selectTarget(ServerPlayer hunter) {
        LivingEntity attacked = hunter.getLastHurtMob();
        if (attacked instanceof ServerPlayer player && player != hunter && player.isAlive()) {
            return player;
        }
        LivingEntity attacker = hunter.getLastHurtByMob();
        if (attacker instanceof ServerPlayer player && player != hunter && player.isAlive()) {
            return player;
        }
        return null;
    }

    private static void processHunterHealth(ServerPlayer hunter, HunterState state, long now) {
        float health = hunter.getHealth();
        if (!Float.isNaN(state.previousHunterHealth) && health < state.previousHunterHealth - 0.05F) {
            state.lastCombatTick = now;
            LivingEntity attacker = hunter.getLastHurtByMob();
            if (attacker instanceof ServerPlayer player && player != hunter) {
                speak(state, hunter, "Your condition is deteriorating. Watch your surroundings.",
                        now, 2, "hunter_damage", 100L);
            }
        }
        state.previousHunterHealth = health;
    }

    private static void processTarget(MinecraftServer server, ServerPlayer hunter,
                                      ServerPlayer target, HunterState state, long now) {
        boolean newTarget = state.currentTarget == null
                || !state.currentTarget.equals(target.getUUID());

        if (newTarget) {
            state.currentTarget = target.getUUID();
            state.previousTargetHealth = target.getHealth();
            state.previousTargetDistance = hunter.distanceTo(target);
            state.lastCombatTick = now;
            state.hitChain = 0;
            state.targetDeathRecorded = false;

            OpponentMemory memory = OPPONENTS.computeIfAbsent(target.getUUID(), ignored -> new OpponentMemory());
            memory.encounters++;
            memory.lastSeenTick = now;
            memoryDirty = true;

            String threat = classifyThreat(target, memory);
            String weapon = safeItemName(target.getMainHandItem());
            int healthPercent = Math.max(0, Math.min(100,
                    Math.round((target.getHealth() / Math.max(1.0F, target.getMaxHealth())) * 100.0F)));
            speak(state, hunter,
                    "Observation: " + healthPercent + "% health, armour " + target.getArmorValue()
                            + ", weapon " + weapon + ". Threat: " + threat + ".",
                    now, 1, "target_analysis", 200L);

            if (memory.encounters > 1) {
                speak(state, hunter, "I remember this opponent. Their methods are becoming familiar.",
                        now, 1, "remembered_opponent", 400L);
            } else if (memory.defeatsOfHunter > 0) {
                speak(state, hunter, "This is the one who defeated you. I trust you remember.",
                        now, 3, "old_defeater", 1200L);
            } else if (memory.retreats >= 3) {
                speak(state, hunter, "This one has a habit of retreating when pressured. Be ready.",
                        now, 2, "known_retreat", 600L);
            } else if (memory.healing >= 3) {
                speak(state, hunter, "They rely heavily on recovery. Do not give them time.",
                        now, 2, "known_healer", 600L);
            }
        }

        float health = target.getHealth();
        double distance = hunter.distanceTo(target);
        double previousDistance = state.previousTargetDistance;
        float previousHealth = state.previousTargetHealth;

        if (!Float.isNaN(previousHealth)) {
            if (health < previousHealth - 0.05F) {
                state.lastCombatTick = now;
                if (target.getLastHurtByMob() == hunter) {
                    registerSuccessfulHit(hunter, target, state, now);
                }
            } else if (health > previousHealth + 0.25F) {
                state.lastCombatTick = now;
                OpponentMemory memory = OPPONENTS.computeIfAbsent(target.getUUID(), ignored -> new OpponentMemory());
                memory.healing++;
                memory.lastSeenTick = now;
                memoryDirty = true;
                speak(state, hunter, "They are recovering. Do not give them time to regain their strength.",
                        now, 2, "target_recovery", 300L);
            }
        }

        if (!Double.isNaN(previousDistance)) {
            boolean visiblyRetreating = distance > previousDistance + 0.9D && distance > 12.0D;
            boolean hiddenNearby = !hunter.hasLineOfSight(target) && distance > 8.0D && distance <= 64.0D;
            if (visiblyRetreating || hiddenNearby) {
                startPursuit(hunter, target, state, now, visiblyRetreating);
            }
        }

        int nearbyEnemies = countNearbyPlayers(server, hunter, 12.0D);
        String threat = classifyThreat(target,
                OPPONENTS.computeIfAbsent(target.getUUID(), ignored -> new OpponentMemory()));
        if ("EXCEPTIONAL".equals(threat) || ("HIGH".equals(threat) && nearbyEnemies >= 2)) {
            speak(state, hunter, "Exercise caution. This opponent presents a serious threat.",
                    now, 3, "danger_assessment", 600L);
        }

        if (!hunter.hasLineOfSight(target) && distance <= 12.0D) {
            speak(state, hunter, "Behind you. React.",
                    now, 4, "enemy_behind", 160L);
        } else if (distance >= 10.0D && distance <= 36.0D && hunter.hasLineOfSight(target)
                && (target.getMainHandItem().is(Items.BOW) || target.getMainHandItem().is(Items.CROSSBOW))) {
            speak(state, hunter, "A ranged attack is possible. Keep moving.",
                    now, 2, "ranged_threat", 400L);
        }

        state.previousTargetHealth = health;
        state.previousTargetDistance = distance;
        state.lastTargetPosition = target.position();
        state.lastTargetDimension = target.level().dimension();
        state.currentTarget = target.getUUID();
        state.lastSeenTick = now;
    }

    private static void registerSuccessfulHit(ServerPlayer hunter, ServerPlayer target,
                                              HunterState state, long now) {
        if (now - state.lastMomentumHitTick > MOMENTUM_WINDOW) {
            state.hitChain = 0;
        }
        state.lastMomentumHitTick = now;
        state.hitChain++;

        if (state.hitChain >= 3 && now >= state.momentumCooldownUntil) {
            boolean applied = hunter.addEffect(new MobEffectInstance(MobEffects.SPEED, 60, 0, false, true, true));
            if (applied) {
                state.momentumCooldownUntil = now + MOMENTUM_COOLDOWN;
                state.hitChain = 0;
                speak(state, hunter, "Excellent. Maintain your momentum.",
                        now, 2, "divine_momentum", MOMENTUM_COOLDOWN);
            }
        }
    }

    private static void preserveArmor(ServerPlayer hunter, HunterState state, long now) {
        boolean damagedArmor = false;
        for (EquipmentSlot slot : ARMOR_SLOTS) {
            ItemStack stack = hunter.getItemBySlot(slot);
            if (stack.isEmpty() || stack.getMaxDamage() <= 0) {
                state.warnedArmorSlots.remove(slot);
                continue;
            }

            int remaining = stack.getMaxDamage() - stack.getDamageValue();
            if (remaining > 0 && remaining <= ARMOR_WARNING_REMAINING) {
                if (state.warnedArmorSlots.add(slot)) {
                    speak(state, hunter, "Your armour is close to breaking. I will preserve what remains.",
                            now, 3, "armor_warning", 600L);
                }
            } else if (remaining > ARMOR_WARNING_REMAINING) {
                state.warnedArmorSlots.remove(slot);
            }

            if (stack.getDamageValue() > 0) damagedArmor = true;
        }

        if (!damagedArmor || now - state.lastArmorRepairTick < ARMOR_REPAIR_INTERVAL) return;

        boolean repaired = false;
        for (EquipmentSlot slot : ARMOR_SLOTS) {
            ItemStack stack = hunter.getItemBySlot(slot);
            if (!stack.isEmpty() && stack.getDamageValue() > 0) {
                stack.setDamageValue(Math.max(0, stack.getDamageValue() - 1));
                repaired = true;
            }
        }

        state.lastArmorRepairTick = now;
        if (repaired) {
            speak(state, hunter, "Your armour is mended. Continue the hunt.",
                    now, 1, "armor_repaired", ARMOR_REPAIR_INTERVAL);
        }
    }

    private static void protectHunter(ServerPlayer hunter, HunterState state, long now) {
        float maxHealth = hunter.getMaxHealth();
        if (maxHealth <= 0.0F || hunter.getHealth() > maxHealth * 0.25F
                || now < state.protectionCooldownUntil || hunter.hasEffect(MobEffects.ABSORPTION)) {
            return;
        }

        if (hunter.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 100, 0, false, true, true))) {
            state.protectionCooldownUntil = now + PROTECTION_COOLDOWN;
            speak(state, hunter, "Enough. I will preserve your life. Finish this carefully.",
                    now, 4, "divine_protection", PROTECTION_COOLDOWN);
        }
    }

    private static void startPursuit(ServerPlayer hunter, ServerPlayer target,
                                     HunterState state, long now, boolean retreating) {
        if (now < state.pursuitCooldownUntil || state.trackingUntil > now) return;

        state.trackingTarget = target.getUUID();
        state.trackingUntil = now + PURSUIT_DURATION;
        state.pursuitCooldownUntil = now + PURSUIT_COOLDOWN;
        state.trackingLastPosition = target.position();
        state.trackingDimension = hunter.level().dimension();

        if (retreating) {
            OpponentMemory memory = OPPONENTS.computeIfAbsent(target.getUUID(), ignored -> new OpponentMemory());
            memory.retreats++;
            memory.lastSeenTick = now;
            memoryDirty = true;
            speak(state, hunter, "They are attempting to escape. I will not lose sight of them.",
                    now, 3, "target_fleeing", 600L);
        } else {
            speak(state, hunter, "You are searching in the wrong direction. Follow the light.",
                    now, 3, "divine_pursuit", PURSUIT_COOLDOWN);
        }
    }

    private static void renderPursuit(ServerPlayer hunter, HunterState state, long now) {
        if (state.trackingTarget == null || now > state.trackingUntil) return;
        if (!hunter.level().dimension().equals(state.trackingDimension)) {
            state.trackingTarget = null;
            return;
        }

        ServerPlayer target = hunter.level().getServer().getPlayerList().getPlayer(state.trackingTarget);
        if (target != null && target.level() == hunter.level()) {
            state.trackingLastPosition = target.position();
        }

        if (state.trackingLastPosition == null || now % 5L != 0L) return;
        ServerLevel level = (ServerLevel) hunter.level();

        if (target != null && target.level() == hunter.level()) {
            Vec3 start = hunter.getEyePosition();
            Vec3 end = target.position().add(0.0D, target.getBbHeight() * 0.55D, 0.0D);
            Vec3 delta = end.subtract(start);
            double distance = delta.length();
            if (distance > 96.0D) {
                end = start.add(delta.normalize().scale(96.0D));
                delta = end.subtract(start);
                distance = 96.0D;
            }
            int points = Math.max(2, Math.min(64, (int) (distance / 1.5D)));
            for (int i = 0; i <= points; i++) {
                Vec3 point = start.add(delta.scale((double) i / (double) points));
                level.sendParticles(hunter, ParticleTypes.END_ROD, true, true,
                        point.x, point.y, point.z, 1, 0.0D, 0.0D, 0.0D, 0.0D);
            }
        } else {
            Vec3 point = state.trackingLastPosition.add(0.0D, 0.75D, 0.0D);
            level.sendParticles(hunter, ParticleTypes.END_ROD, true, true,
                    point.x, point.y, point.z, 4, 0.35D, 0.45D, 0.35D, 0.01D);
        }
    }

    private static void warnAboutSurroundings(MinecraftServer server, ServerPlayer hunter,
                                              HunterState state, long now) {
        int nearby = countNearbyPlayers(server, hunter, 12.0D);
        if (nearby >= 3) {
            speak(state, hunter, "They are surrounding you. Numbers will not save them, but stay alert.",
                    now, 3, "surrounded", 600L);
        }
    }

    private static int countNearbyPlayers(MinecraftServer server, ServerPlayer hunter, double radius) {
        int count = 0;
        double radiusSquared = radius * radius;
        for (ServerPlayer player : server.getPlayerList().getPlayers()) {
            if (player == hunter || !player.isAlive() || player.level() != hunter.level()) continue;
            if (player.distanceToSqr(hunter) <= radiusSquared) count++;
        }
        return count;
    }

    private static String classifyThreat(ServerPlayer target, OpponentMemory memory) {
        int armor = target.getArmorValue();
        float healthRatio = target.getHealth() / Math.max(1.0F, target.getMaxHealth());
        if (memory.defeatsOfHunter > 0 || (armor >= 20 && healthRatio >= 0.80F)) return "EXCEPTIONAL";
        if (armor >= 18) return "HIGH";
        if (armor >= 10) return "MODERATE";
        return "LOW";
    }

    private static String safeItemName(ItemStack stack) {
        if (stack == null || stack.isEmpty()) return "unarmed";
        String name = stack.getHoverName().getString();
        if (name.length() > 32) return name.substring(0, 32);
        return name;
    }

    private static void speak(HunterState state, ServerPlayer hunter, String line,
                              long now, int priority, String event, long eventCooldown) {
        long readyAt = state.eventCooldowns.getOrDefault(event, 0L);
        if (now < readyAt) return;

        if (now < state.messageUntil && priority <= state.messagePriority) return;
        if (priority < 3 && state.lastMessageTick != Long.MIN_VALUE
                && now - state.lastMessageTick < 60L) return;

        GodDialogue.privateMessage(hunter, line);
        state.lastMessageTick = now;
        state.messagePriority = priority;
        state.messageUntil = now + Math.max(80L, (long) line.length() * 2L + 80L);
        state.eventCooldowns.put(event, now + eventCooldown);
    }

    private static void ensureMemoryLoaded(MinecraftServer server) {
        Path expected = server.getWorldPath(LevelResource.ROOT)
                .resolve("data").resolve("the_anonymous_presence.dat");
        if (memoryLoaded && expected.equals(memoryFile)) return;

        OPPONENTS.clear();
        memoryFile = expected;
        memoryLoaded = true;
        memoryDirty = false;

        if (!Files.isRegularFile(memoryFile)) return;
        try {
            for (String line : Files.readAllLines(memoryFile, StandardCharsets.UTF_8)) {
                String[] fields = line.split("\\t");
                if (fields.length != 6) continue;
                try {
                    UUID id = UUID.fromString(fields[0]);
                    OpponentMemory memory = new OpponentMemory();
                    memory.encounters = Integer.parseInt(fields[1]);
                    memory.healing = Integer.parseInt(fields[2]);
                    memory.retreats = Integer.parseInt(fields[3]);
                    memory.victories = Integer.parseInt(fields[4]);
                    memory.lastSeenTick = Long.parseLong(fields[5]);
                    OPPONENTS.put(id, memory);
                } catch (IllegalArgumentException ignored) {
                    // Ignore malformed records without preventing the hunt from loading.
                }
            }
        } catch (IOException ignored) {
            // Memory is optional; a read failure must never interrupt server startup.
        }
    }

    private static void saveMemoryIfNeeded(long now) {
        if (!memoryDirty || memoryFile == null || now - lastMemorySaveTick < 20L) return;

        if (OPPONENTS.size() > MEMORY_LIMIT) {
            UUID oldest = OPPONENTS.entrySet().stream()
                    .min(Comparator.comparingLong(entry -> entry.getValue().lastSeenTick))
                    .map(Map.Entry::getKey).orElse(null);
            if (oldest != null) OPPONENTS.remove(oldest);
        }

        List<String> lines = new ArrayList<>();
        for (Map.Entry<UUID, OpponentMemory> entry : OPPONENTS.entrySet()) {
            OpponentMemory memory = entry.getValue();
            lines.add(entry.getKey() + "\t" + memory.encounters + "\t" + memory.healing
                    + "\t" + memory.retreats + "\t" + memory.victories + "\t" + memory.lastSeenTick);
        }

        try {
            Files.createDirectories(memoryFile.getParent());
            Path temporary = memoryFile.resolveSibling(memoryFile.getFileName().toString() + ".tmp");
            Files.write(temporary, lines, StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING, StandardOpenOption.WRITE);
            try {
                Files.move(temporary, memoryFile, StandardCopyOption.REPLACE_EXISTING,
                        StandardCopyOption.ATOMIC_MOVE);
            } catch (IOException atomicMoveUnavailable) {
                Files.move(temporary, memoryFile, StandardCopyOption.REPLACE_EXISTING);
            }
            memoryDirty = false;
            lastMemorySaveTick = now;
        } catch (IOException ignored) {
            // Failed persistence is retried on a later tick; combat continues safely.
        }
    }

    private static final class HunterState {
        UUID currentTarget;
        UUID trackingTarget;
        Vec3 trackingLastPosition;
        net.minecraft.resources.ResourceKey<Level> trackingDimension;
        Vec3 lastTargetPosition;
        net.minecraft.resources.ResourceKey<Level> lastTargetDimension;
        double previousTargetDistance = Double.NaN;
        float previousTargetHealth = Float.NaN;
        float previousHunterHealth = Float.NaN;
        long lastCombatTick = Long.MIN_VALUE / 2L;
        long lastArmorRepairTick;
        long protectionCooldownUntil;
        long pursuitCooldownUntil;
        long trackingUntil;
        long momentumCooldownUntil;
        long lastMomentumHitTick;
        long lastMessageTick = Long.MIN_VALUE;
        long messageUntil;
        long lastSeenTick;
        int messagePriority;
        int hitChain;
        boolean targetDeathRecorded;
        final Set<EquipmentSlot> warnedArmorSlots = new HashSet<>();
        final Map<String, Long> eventCooldowns = new HashMap<>();
    }

    private static final class OpponentMemory {
        int encounters;
        int healing;
        int retreats;
        int victories;
        int defeatsOfHunter;
        long lastSeenTick;
    }
}
'''
presence_path.write_text(presence_code, encoding="utf-8")

# Run the presence engine at the end of GodDialogue.tick so its prioritized
# combat messages are not immediately overwritten by routine God commentary.
god_path = root / (src + "GodDialogue.java")
god_text = god_path.read_text(encoding="utf-8")
tick_match = re.search(r"public static void tick\(MinecraftServer server\) \{[\s\S]*?\n    \}", god_text)
if not tick_match:
    raise SystemExit("Could not find GodDialogue.tick(MinecraftServer) for Presence integration")
tick_body = tick_match.group(0)
if "GodPresenceSystem.tick(server);" not in tick_body:
    tick_body = tick_body.rsplit("\n    }", 1)[0] + "\n        GodPresenceSystem.tick(server);\n    }"
    god_text = god_text[:tick_match.start()] + tick_body + god_text[tick_match.end():]
    god_path.write_text(god_text, encoding="utf-8")

# Clear only transient per-server state when the server lifecycle resets.
edit(src + "TheAnonymousMod.java", [
    ("            GodDialogue.clearTransientState();",
     "            GodDialogue.clearTransientState();\n            GodPresenceSystem.clearTransientState();")
])



# Feminine Divine Guide dialogue library. The generated voice recordings can later
# be placed under assets/the_anonymous/sounds/god/ using the IDs documented here.
voice_code = r'''package dev.kuku.theanonymous;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;

public final class GodVoiceLines {
    private static final Map<String, List<String>> LINES = Map.ofEntries(
        Map.entry("combat_start", List.of(
            "Careful now. You have company.",
            "An opponent approaches. Stay focused.",
            "This encounter may prove interesting.",
            "Your opponent is not here to negotiate."
        )),
        Map.entry("target_analysis", List.of(
            "Let me examine your opponent.",
            "Their defenses are formidable. Proceed carefully.",
            "Their armor is weak. This may be your opportunity.",
            "Do not underestimate them. They are more capable than they appear."
        )),
        Map.entry("target_fleeing", List.of(
            "They are getting away. Follow the trail I have revealed.",
            "I have not lost sight of them.",
            "There. I have found their trail."
        )),
        Map.entry("divine_pursuit", List.of(
            "You are searching in the wrong direction. Follow the light.",
            "Nothing escapes my sight.",
            "Their movements are no longer hidden from me."
        )),
        Map.entry("armor_warning", List.of(
            "Your armor is beginning to fail. Please, be careful.",
            "That equipment will not protect you forever.",
            "Your defenses are weakening. I would rather not see you hurt."
        )),
        Map.entry("armor_repaired", List.of(
            "I've reinforced your armor. Try not to waste the protection.",
            "Your defenses have been maintained. Continue.",
            "There. A little more protection. Now, be careful."
        )),
        Map.entry("divine_protection", List.of(
            "No. You are not falling here.",
            "Stay with me. I will protect you.",
            "A little more time. I have you.",
            "I will not allow this journey to end so easily."
        )),
        Map.entry("divine_momentum", List.of(
            "Yes! Keep that momentum!",
            "You have found your rhythm. Do not lose it.",
            "Excellent. Press your advantage.",
            "Now, show them what you can do."
        )),
        Map.entry("surrounded", List.of(
            "They are surrounding you. Stay close to your instincts.",
            "Numbers do not decide the outcome. Keep your guard up.",
            "Breathe. Watch their movements. I am right here."
        )),
        Map.entry("combat_recovery", List.of(
            "It is over. Take a breath.",
            "Well fought. Recover now.",
            "You survived. That is what matters."
        )),
        Map.entry("critical_health", List.of(
            "Your health is dangerously low!",
            "Please, be careful!",
            "Fall back. Survive first. We can fight another day."
        )),
        Map.entry("ambient", List.of(
            "Every player has a story. Yours is still being written.",
            "Power can change a person. Be certain it changes you for the better.",
            "There is always more to discover.",
            "Take a moment. Even you deserve some peace."
        )),
        Map.entry("personal", List.of(
            "You know... I have grown rather fond of you.",
            "I do not say this often, but I am glad you are here.",
            "You do not have to prove yourself to me every moment.",
            "You have done well, my dear Hunter. Truly."
        ))
    );

    private GodVoiceLines() {}

    public static String choose(String event, String fallback) {
        List<String> choices = LINES.get(event);
        if (choices == null || choices.isEmpty()) return fallback;
        return choices.get(ThreadLocalRandom.current().nextInt(choices.size()));
    }
}
'''
voice_path = root / (src + "GodVoiceLines.java")
voice_path.write_text(voice_code, encoding="utf-8")

# Route Presence event dialogue through the dedicated feminine Guide line bank.
presence_path = root / (src + "GodPresenceSystem.java")
presence_text = presence_path.read_text(encoding="utf-8")
old_call = "GodDialogue.privateMessage(hunter, line);"
new_call = "GodDialogue.privateMessage(hunter, GodVoiceLines.choose(event, line));"
if old_call in presence_text:
    presence_text = presence_text.replace(old_call, new_call, 1)
elif new_call not in presence_text:
    raise SystemExit("Could not find Presence dialogue dispatch point")
presence_path.write_text(presence_text, encoding="utf-8")
