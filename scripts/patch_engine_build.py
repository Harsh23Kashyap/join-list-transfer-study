"""Build-only patch for the exported engine copy (never the shared clone): the released root pom at 4b82d93 does
not declare org.redisson, which treetracker-common (RedissonClientSupplier) and treetracker-relational
(RedissonNoGoodList, a class no benchmark path constructs) import. Adds one inherited dependency, writes the diff."""
import difflib
import os
import sys

BUILD = "../../cache/build/treetracker-4b82d93/treeTracker/pom.xml"
DIFF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results/logs/engine-build-patch.diff")
DEP = """        <dependency>
            <groupId>org.redisson</groupId>
            <artifactId>redisson</artifactId>
            <version>3.17.7</version>
        </dependency>
"""

text = open(BUILD).read()
if "org.redisson" in text:
    sys.exit("already patched")
head, sep, tail = text.partition("</dependencyManagement>")
anchor = "<dependencies>\n"
i = tail.index(anchor) + len(anchor)
new = head + sep + tail[:i] + DEP + tail[i:]
diff = "".join(difflib.unified_diff(text.splitlines(True), new.splitlines(True), "a/treeTracker/pom.xml", "b/treeTracker/pom.xml"))
with open(DIFF, "x") as f:
    f.write(diff)
open(BUILD, "w").write(new)
print(diff)
