
Install:
`python -m pip install -e .`

Use:
```python
import serialize_to_py

reusedObject = {'key': 'value'}
reusedObject['cyclicSelf'] = reusedObject
ob = {
    "s": "hello world!",
    "num": 3.1415,
    "bool": True,
    "None": None,
    "ob": {"foo": "bar", "reusedObject": reusedObject},
    "arr": [1, "2", reusedObject],
}
print(serialize_to_py.serialize(ob))
```

Will output:
```python

def serialise_to_python_temporary_function():
  root = {
    "s": "hello world!",
    "num": 3.1415,
    "bool": True,
    "None": None,
    "ob": {
      "foo": "bar",
      "reusedObject": {
        "key": "value",
        "cyclicSelf": 'Linked later'
      }
    },
    "arr": [
      1,
      "2",
      "Linked later"
    ]
  }
  root["ob"]["reusedObject"]["cyclicSelf"] = root["ob"]["reusedObject"];
  root["arr"][2] = root["ob"]["reusedObject"]

  return root
serialise_to_python_temporary_function()
```

Format:
`black --line-length 120 .`

## Running tests

CI uses Python 3.11 and Java 21 for PySpark. From the repository root, run

```sh
python -m pip install -r requirements-test.txt
python -m pytest
```

GitHub Actions runs the suite on pull requests and on pushes without an
open pull request. When a branch has an open PR, the push workflow checks
for it and skips the duplicate test job. Pull requests are compared with
their base revision and branch pushes with `master`.
When files under `src` outside `src/tests` change, CI warns unless a new
test passes here and fails against the base implementation.

Add a separately named test under `src/tests` for each regression. The check
identifies tests by their pytest class and name, including parameter IDs.
Adding assertions to an existing test does not count. A collection error
cannot demonstrate a failing test, so import new APIs inside the test when
they are missing on the base branch.

### Coverage

Run `python -m coverage run -m pytest` followed by `python -m coverage report`
to see line coverage and missing lines for `src`, excluding `src/tests`.
CI fails if overall coverage drops compared with the pull request's base
revision or, for branch pushes, `master`. Each revision runs its own tests
with the same coverage configuration. The comparison uses unrounded ratios.
Pushes to `master` report coverage without comparing it to itself.
