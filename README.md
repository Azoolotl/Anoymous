# THE ANONYMOUS

Minecraft Java 1.21.11 / Fabric supernatural Hunter and God progression mod.

## Build and download

GitHub Actions reassembles the source archive from the ordered base64 text parts under `source-parts/`, validates the XZ archive, extracts the complete Fabric Gradle project, and builds it with JDK 21 and Gradle 9.9.1.

Open **Actions → Build THE ANONYMOUS → latest successful run → Artifacts** and download **the-anonymous-0.2.0-alpha**. The artifact contains the compiled mod JAR.

## Source

The complete structured Gradle source is distributed as `the-anonymous-0.2.0-alpha.tar.xz`, reconstructed in CI from `source-parts/part-00.b64` through `part-09.b64`. To reconstruct it locally:

```sh
cat source-parts/part-*.b64 | base64 --decode > the-anonymous-0.2.0-alpha.tar.xz
tar -xJf the-anonymous-0.2.0-alpha.tar.xz
```

This is an alpha build. The source archive README documents features, setup, commands, configuration, and known technical limitations.
