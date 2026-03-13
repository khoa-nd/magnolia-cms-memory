# magnolia-core 6.4.3

## Identity

- Group ID: `info.magnolia`
- Artifact ID: `magnolia-core`
- Version: `6.4.3`
- GAV: `info.magnolia:magnolia-core:6.4.3`

## Local Assets

- Jar: `artifacts/jars/info.magnolia/magnolia-core/6.4.3/magnolia-core-6.4.3.jar`
- Unpacked: `artifacts/unpacked/info.magnolia/magnolia-core/6.4.3`
- Decompiled: `artifacts/decompiled/info.magnolia/magnolia-core/6.4.3`
- Decompiler used: `none`

## Structural Summary

- Class files found: `1288`
- Decompiled Java files found: `0`

## Top Packages

- `info/magnolia/cms/security`: 138 classes
- `info/magnolia/module/delta`: 106 classes
- `info/magnolia/jcr/wrapper`: 58 classes
- `info/magnolia/cms/util`: 53 classes
- `info/magnolia/cms/filters`: 52 classes
- `info/magnolia/context`: 47 classes
- `info/magnolia/voting/voters`: 42 classes
- `info/magnolia/jcr/util`: 40 classes
- `info/magnolia/module`: 38 classes
- `info/magnolia/objectfactory/guice`: 38 classes
- `info/magnolia/objectfactory`: 26 classes
- `info/magnolia/cms/core/version`: 25 classes
- `info/magnolia/cms/i18n`: 25 classes
- `info/magnolia/setup`: 25 classes
- `info/magnolia/cms/beans/config`: 23 classes

## Interpretation Notes

- Start by inspecting package clusters with high class density.
- Look for Magnolia-specific entry points such as module descriptors, commands, UI definitions, rendering, templating, and REST integration.
- If decompilation is unavailable, install `jadx` or set `MAGNOLIA_CFR_JAR` for source-level inspection.

## Next Enrichment Tasks

- Identify the module bootstrap path and key public services.
- Map important classes to Magnolia concepts such as apps, dialogs, renderers, commands, and configuration.
- Link related Magnolia docs from `knowledge/docs/` once the docs crawl grows.
