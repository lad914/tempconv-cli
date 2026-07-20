# tempconv-cli

`tempconv` converts temperatures between Celsius, Fahrenheit and Kelvin
from the command line. Values are written as a number plus a unit, for
example `21C`, `98.6F` or `300K`, which keeps it usable inside pipelines.

## Quick start

```
$ python tempconv.py 21C --to F
69.8F
```

Several values can be converted in one call; results print one per line:

```
$ python tempconv.py 0C 100C -40C --to K
273.15K
373.15K
233.15K
```

## Arguments and flags

| Argument | Default | Meaning |
| --- | --- | --- |
| `TEMP ...` | required | one or more values, each a number followed by `C`, `F` or `K` |
| `--to`, `-t` | `C` | target unit; long names such as `kelvin` are accepted |
| `--precision`, `-p` | `2` | decimal places kept before trailing zeros are trimmed |
| `--json` | off | one JSON object per input value instead of plain text |

Units are case insensitive: `21c`, `21C` and `21 celsius` parse the same.
The absolute zero of the target scale is a hard lower bound, so colder
inputs are reported as errors instead of being converted.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | every value converted |
| `1` | a value failed to parse or sits below absolute zero |
| `2` | the arguments themselves were invalid, e.g. an unknown `--to` |

A failing value prints a message on stderr and the remaining inputs are
still converted, so batch runs report every problem at once.

## JSON output

```
$ python tempconv.py 100C --to F --json
{"input": "100C", "value": 212.0, "unit": "F"}
```

## Running the tests

```
python -m unittest discover -s tests -v
```
