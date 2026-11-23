/ Reads USER_CODE and TEST_CASES_JSON from env vars, runs the user's f
/ against each test case, prints a JSON verdict array to stdout, then exits.

usersCode:  getenv `USER_CODE
casesJson: getenv `TEST_CASES_JSON
testCases: .j.k casesJson

/ Wraps value[] as (1b; result) on success, (0b; "error string") on failure.
/ This makes success unambiguous even when f legitimately returns 0b.
safeEval:{.[{(1b; value x)}; enlist x; {(0b; x)}]}

runCase:{[tc]
  / Evaluate the input q expression
  inpR: safeEval tc`input;
  if[not first inpR; :`passed`error!(0b; "input eval error: ", last inpR)];
  inp: last inpR;

  / Expected is authored by us — eval without trapping
  expVal: value tc`expected;

  / Call user's function; trap runtime errors
  res: .[{(1b; f[x])}; enlist inp; {(0b; x)}];

  $[first res;
    [actual: last res;
     `passed`actual`expected!(actual ~ expVal; .j.j actual; .j.j expVal)];
    `passed`error!(0b; last res)
  ]}

/ Load user's function definition (defines f in global scope).
/ Errors here surface as 'f undefined on each test case — no special handling needed.
.[value; enlist usersCode; {-2 "load error: ", x}];

/ Run all test cases and emit JSON verdict array to stdout
-1 .j.j runCase each testCases;
exit 0
