#!/bin/sh
# Builds the authors' engine at the pinned commit from a git archive export (shared clone stays clean).
set -eu
ROOT=../..
COMMIT=4b82d9353812fe5612d5fca9111c465fa9b0ca5a
SRC="$ROOT/cache/src/xxks-kkk__treetracker"
BUILD="$ROOT/cache/build/treetracker-4b82d93"
M2="$ROOT/cache/toolchains/m2repo"
MVN="$ROOT/cache/toolchains/maven/apache-maven-3.9.9/bin/mvn"
JAVA_HOME=/Library/Java/JavaVirtualMachines/amazon-corretto-17.jdk/Contents/Home
export JAVA_HOME
test "$(git -C "$SRC" rev-parse HEAD)" = "$COMMIT"
if [ ! -d "$BUILD" ]; then
  mkdir -p "$BUILD"
  git -C "$SRC" archive "$COMMIT" treeTracker | tar -x -C "$BUILD"
fi
echo "start $(date +%Y-%m-%dT%H:%M:%S%z)"
"$JAVA_HOME/bin/java" -version 2>&1
cd "$BUILD/treeTracker"
"$MVN" -B -Dmaven.repo.local="$M2" clean install -DskipTests -P prod ${MVN_EXTRA:-}
echo "finished $(date +%Y-%m-%dT%H:%M:%S%z)"
command find "$BUILD/treeTracker" -name "*.jar" -path "*target*" -maxdepth 3 -exec ls -l {} \;
