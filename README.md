# magnolia-cms-memory

`magnolia-cms-memory` is a local knowledge-building pipeline for Magnolia CMS.

It is designed to:

- crawl Magnolia official documentation pages and save them as Markdown
- download Magnolia Maven artifacts from the Magnolia Nexus repository
- unpack and decompile JARs into source-like files when a decompiler is available
- generate module knowledge notes that combine artifact metadata, Java structure, and documentation context

## Project layout

```text
magnolia-cms-memory/
├── artifacts/
│   ├── decompiled/
│   ├── jars/
│   └── unpacked/
├── config/
│   ├── artifacts.yaml
│   └── settings.yaml
├── data/
│   ├── crawled_html/
│   └── manifests/
├── knowledge/
│   ├── docs/
│   └── modules/
├── src/
│   └── magnolia_cms_memory/
└── tests/
```

## Quick start

### 1. Create a virtualenv

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 2. Crawl a small docs sample

```bash
python3 -m magnolia_cms_memory.cli.main crawl-docs --limit 10
```

### 3. Download a configured Magnolia artifact list

```bash
python3 -m magnolia_cms_memory.cli.main fetch-artifacts
```

### 4. Analyze one downloaded module

```bash
python3 -m magnolia_cms_memory.cli.main analyze-module info.magnolia/magnolia-core/6.4.3
```

The module identifier format is:

```text
groupId/artifactId/version
```

## Decompiler support

The analysis pipeline can always:

- unpack jars
- inspect manifests
- enumerate `.class` files
- generate structural Markdown notes

For real Java decompilation, install one of these tools:

- `jadx`
- `cfr` via `java -jar /path/to/cfr.jar`

Then expose it to the scaffold through environment variables:

```bash
export MAGNOLIA_DECOMPILER=jadx
export MAGNOLIA_CFR_JAR=/absolute/path/to/cfr.jar
```

## Commands

```bash
python3 -m magnolia_cms_memory.cli.main crawl-docs
python3 -m magnolia_cms_memory.cli.main fetch-artifacts
python3 -m magnolia_cms_memory.cli.main analyze-module <group/artifact/version>
python3 -m magnolia_cms_memory.cli.main analyze-all
```

## Next steps

- expand `config/artifacts.yaml` with the Magnolia modules you care about
- add smarter Java code summarization heuristics in `src/magnolia_cms_memory/services/java_analysis.py`
- enrich docs-to-module linking logic with package names, module descriptors, and Magnolia YAML conventions
