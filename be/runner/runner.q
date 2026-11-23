/ Reads USER_CODE and TEST_CASES_JSON from env vars, runs the user's f
/ against each test case, prints a JSON verdict array to stdout, then exits.

usersCode: getenv `USER_CODE
casesJson: getenv `TEST_CASES_JSON
testCases: .j.k casesJson

/ Wraps value[] as (1b; result) on success, (0b; "error string") on failure.
/ This makes success unambiguous even when f legitimately returns 0b.
safeEval:{.[{(1b; value x)}; enlist x; {(0b; x)}]}

runCase:{[tc]
  inpR: safeEval tc`input;
  if[not first inpR; :`passed`error!(0b; "input eval error: ", last inpR)];
  inp: last inpR;

  / Expected is authored by us — eval without trapping
  expVal: value tc`expected;

  / Call user's function; trap runtime errors
  res: .[{(1b; f[x])}; enlist inp; {(0b; x)}];

  $[first res;
    [actual: last res;
     `passed`input`actual`expected!(actual ~ expVal; .j.j inp; .j.j actual; .j.j expVal)];
    `passed`input`error!(0b; .j.j inp; "runtime error: '", (last res), "'")
  ]}

/ Load user's function definition — if it fails, fail all test cases with a compile error.
loadR: safeEval usersCode;
if[not first loadR;
  -1 .j.j ({`passed`input`error!(0b; x`input; "compile error: '", (last loadR), "'")} each testCases);
  exit 0];

/ Run all test cases and emit JSON verdict array to stdout
-1 .j.j runCase each testCases;
exit 0
