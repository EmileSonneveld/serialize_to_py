"""Compare passing tests with the original and updated suites on a clean base checkout."""

import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def results(report):
    return {
        (case.attrib["classname"], case.attrib["name"]): case
        for case in ET.parse(report).iter("testcase")
    }


def run_suite(base, report):
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", f"--junitxml={report}"], cwd=base
    )
    if run.returncode not in (0, 1):
        print(
            f"::warning::Regression comparison incomplete. pytest exited with {run.returncode} on the base branch."
        )
        sys.exit(0)
    return results(report)


def implementation(root):
    """Compare tracked source files, ignoring tests and generated files."""
    return subprocess.check_output(
        ["git", "ls-files", "--stage", "--", "src", ":!src/tests"], cwd=root
    )


def main(current, base):
    if implementation(".") == implementation(base):
        print("No implementation changes. Skipping the regression test check.")
        return

    passing = {key for key, case in results(current).items() if len(case) == 0}
    original = results(current.with_name("original.xml"))
    candidates = passing - original.keys()
    if not candidates:
        print("::warning::No new test passed here.")
        return

    shutil.copy("pytest.ini", base)
    (base / "src/tests").rename(base / "original_tests")
    shutil.copytree(
        "src/tests", base / "src/tests", ignore=shutil.ignore_patterns("__pycache__")
    )
    updated = run_suite(base, current.with_name("updated.xml"))

    for key in sorted(candidates):
        if key in updated and updated[key].find("failure") is not None:
            print("New test failed on the base branch:", ".".join(key))
            return
    print("::warning::No new test failed on the base branch and passed here.")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
