# THE ANONYMOUS

Minecraft Java 1.21.11 / Fabric supernatural Hunter and God progression mod.

## Build and download

GitHub Actions reconstructs the source snapshot from `source-parts/`, validates and extracts the archive, applies the explicit 1.21.11 mapping compatibility patch in `scripts/patch_1_21_11.py`, then builds with Java 25 (Loom runtime), Java 21 bytecode target, and Gradle 9.9.1.

Open **Actions → Build THE ANONYMOUS → latest successful run → Artifacts** and download **the-anonymous-0.2.0-alpha**. The artifact contains the compiled mod JAR.

## Source

The complete Fabric Gradle source is distributed as `the-anonymous-0.2.0-alpha.tar.xz`, reconstructed in CI from the ordered base64 chunks under `source-parts/`.

To reconstruct locally:

```sh
cat source-parts/part-*.b64 | base64 --decode > the-anonymous-0.2.0-alpha.tar.xz
tar -xJf the-anonymous-0.2.0-alpha.tar.xz
```

This is an alpha build. Compilation does not replace dedicated-server, two-client multiplayer, persistence, kill-attribution, and execution-ban testing. See the source archive README for implemented features and limitations.
