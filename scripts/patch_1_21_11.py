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
