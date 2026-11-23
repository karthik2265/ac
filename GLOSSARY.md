# Glossary

## Challenge

A coding problem authored for array languages (currently kdb+/q). A Challenge has a title, a markdown description, a difficulty level, a starter code template, and a set of Test Cases.

**Difficulty levels:** Easy, Medium, Hard.

## Test Case

An input/expected-output pair belonging to a Challenge. Test Cases have a `hidden` flag:

- **Example test case** (`hidden: false`) — displayed in the problem description before the user submits.
- **Hidden test case** (`hidden: true`) — used for grading; revealed (input + expected + actual) only when the Submission fails that test case. Hidden test cases that pass are never shown.

## Submission

The q/kdb+ code a user sends for execution against a Challenge. A Submission always implements a function named `f` which the test runner calls with each test case's input.

## Verdict

The result of running a Submission against a Challenge's Test Cases. A Verdict is per-test-case: **Pass** or **Fail** (with actual vs expected output) or **Error** (runtime error or timeout).

## Execution

The process of running a Submission. Each Execution creates a Kubernetes Job using a custom Runner image. The Job receives the Submission code and the Challenge's Test Cases as environment variables, runs them, emits a JSON Verdict, and terminates. Execution has a configurable timeout (default 10 seconds).

## Runner

The custom Docker image (`FROM kxsys/kdb` + `runner.q`) used by Execution Jobs. The Runner evaluates the user's submitted code (which defines `f`), calls `f` with each Test Case input (a q expression evaluated with `value`), compares the result to the expected output using `~`, and prints a JSON array of per-test-case results to stdout.
