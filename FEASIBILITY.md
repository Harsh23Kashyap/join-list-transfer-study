# FEASIBILITY

Checked 2026-12-16 on the Apple M4 Pro laptop (48 GB, macOS 26), free disk 93 GB.

## Analysis environment (built)

- uv 0.11.31, Python 3.12.13 (uv-managed), packages pinned in environment/pyproject.toml and locked in environment/uv.lock (sha256 334feb4006595bba24b2a3e78c479f4e9c8329953ecb5b72f9ea343c17c8895f): numpy 2.2.6, pandas 2.3.3, scipy 1.16.3, pytest 8.4.2.
- Command used (through prt heavy, log results/logs/env-build.log):
  `cd toolkit && PRT_HEAVY_GB=1 python3 -m prt heavy -- sh -c "cd <pkg>/environment && UV_PROJECT_ENVIRONMENT=<pkg>/.venv uv lock --python 3.12 && UV_PROJECT_ENVIRONMENT=<pkg>/.venv uv sync --frozen --python 3.12"`
- The venv lives at <pkg>/.venv, outside environment/.
- Preflight: 9 of 9 unit tests pass (results/logs/tests-preseal.log); the development-slice baseline runs in under 2 seconds; the power simulation took 34 seconds of CPU.

## Pinned inputs

- Repository https://github.com/xxks-kkk/treetracker at commit 4b82d9353812fe5612d5fca9111c465fa9b0ca5a (shallow clone in the shared cache, MIT). Every runner checks `git rev-parse HEAD` against this commit and refuses to run otherwise.
- Input files and their sha256 values are written into every output (`inputs_sha256`): three perf reports (the Table 1 sources named in scripts/plot/constants.py) and twelve aggregate statistics files (HASH_JOIN, TTJHP, TTJHP_NO_NG and Yannakakis1Pass for JOB, SSB and TPC-H).
- Paper reading copy: TODS revision manuscript, sha256 5030ed860450c6d2c6ae3b4033a2ee4162a46c3e6fdc79d8933cf67e0fa3ec03.

## Compute for the sealed run

The primary run reads 15 CSV files and runs about 100,000 cluster bootstrap resamples in total across the primary and secondary measures; expected under 2 minutes on one core, under 1 GB memory. It is light analysis and does not need prt heavy.

## Fresh execution of the engine (not built; unrun)

A fresh probe-count run would make the reproduction "fresh reproduced" instead of a released-output replay. What it needs, none installed yet:

- JDK 17 (prebuilt Temurin tarball; the pom targets Java 11 and Lombok 1.18.22 will not compile under the installed JDK 25) and Apache Maven 3.9 (prebuilt tarball), both into cache/toolchains.
- DuckDB v0.7.0 CLI (the bundled JDBC snapshot fixes the file format) to ingest data with the repository's setup-ssb.sh and setup-tpch scripts, after reading them.
- SSB SF1 from eyalroz/ssb-dbgen (LICENSE not read yet) and TPC-H SF1 from TPC dbgen (TPC EULA), both C sources built locally.
- Build `mvn clean install -DskipTests -P stats` (statistics profile, as the README says for HJ and TTJ counters), then the GatherAdditionalStatistics benchmark class.
- Estimate: 1 to 2 hours of setup, 10 to 20 minutes per build, minutes per benchmark; about 3 GB in cache/datasets. Timings would come from different hardware, so only the probe counts are a reproduction target.
