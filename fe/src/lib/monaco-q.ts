import type { Monaco } from '@monaco-editor/react'

const keywords = [
  'if', 'do', 'while', 'select', 'from', 'update', 'delete', 'insert', 'exec',
  'by', 'where', 'within', 'in', 'like', 'and', 'or', 'not',
]

const builtins = [
  'abs', 'acos', 'aj', 'aj0', 'all', 'any', 'asc', 'asin', 'asof', 'atan',
  'attr', 'avg', 'avgs', 'bin', 'binr', 'ceiling', 'cols', 'cor', 'cos',
  'count', 'cov', 'cross', 'csv', 'cut', 'deltas', 'desc', 'dev', 'differ',
  'distinct', 'div', 'dsave', 'each', 'enlist', 'eval', 'except', 'exit',
  'exp', 'fby', 'fills', 'first', 'flip', 'floor', 'get', 'getenv', 'group',
  'gtime', 'hclose', 'hcount', 'hdel', 'hopen', 'hsym', 'iasc', 'idesc',
  'ij', 'ijf', 'inter', 'inv', 'key', 'keys', 'last', 'lj', 'ljf', 'load',
  'log', 'lower', 'lsq', 'ltime', 'ltrim', 'mavg', 'max', 'maxs', 'mcount',
  'md5', 'mdev', 'med', 'meta', 'min', 'mins', 'mmax', 'mmin', 'mmu', 'mod',
  'msum', 'neg', 'next', 'null', 'over', 'parse', 'peach', 'pj', 'prev',
  'prior', 'rand', 'rank', 'ratios', 'raze', 'read0', 'read1', 'reval',
  'reverse', 'rload', 'rotate', 'rsave', 'rtrim', 'save', 'scan', 'scov',
  'sdev', 'set', 'setenv', 'show', 'signum', 'sin', 'sqrt', 'ss', 'ssr',
  'string', 'sum', 'sums', 'sv', 'svar', 'system', 'tables', 'tan', 'til',
  'trim', 'type', 'uj', 'ujf', 'ungroup', 'union', 'upper', 'upsert',
  'value', 'var', 'view', 'views', 'vs', 'wj', 'wj1', 'wsum', 'xasc',
  'xbar', 'xcol', 'xcols', 'xdesc', 'xexp', 'xgroup', 'xkey', 'xlog',
  'xprev', 'xrank',
]

export function registerQLanguage(monaco: Monaco) {
  if (!monaco.languages.getLanguages().some(l => l.id === 'q')) {
    monaco.languages.register({ id: 'q' })
    monaco.languages.setMonarchTokensProvider('q', {
      keywords,
      builtins,
      tokenizer: {
        root: [
          [/\/.*$/, 'comment'],
          [/"([^"\\]|\\.)*"/, 'string'],
          [/`[a-zA-Z0-9._]*/, 'q-symbol'],
          [/-?\d+(\.\d+)?[nehijfpmduvtz]?/, 'number'],
          [/[a-zA-Z_][a-zA-Z0-9_.]*/, {
            cases: {
              '@keywords': 'keyword',
              '@builtins': 'predefined',
              '@default': 'identifier',
            },
          }],
          [/[:+\-*%!&|~<>=@.,^#_?$\\]/, 'operator'],
          [/[{}[\]()]/, 'delimiter'],
        ],
      },
    })
  }

  // Always redefine themes — idempotent, needed on every editor mount
  monaco.editor.defineTheme('q-dark', {
    base: 'vs-dark',
    inherit: true,
    rules: [
      { token: 'comment',    foreground: '6A9955', fontStyle: 'italic' },
      { token: 'string',     foreground: 'CE9178' },
      { token: 'q-symbol',   foreground: '4FC1FF' },
      { token: 'number',     foreground: 'B5CEA8' },
      { token: 'keyword',    foreground: 'DCDC64' },
      { token: 'predefined', foreground: '4FC1FF' },
      { token: 'operator',   foreground: 'B4B4B4' },
      { token: 'delimiter',  foreground: 'C8C8C8' },
      { token: 'identifier', foreground: 'C8C8C8' },
    ],
    colors: { 'editor.background': '#2D3748' },
  })

  monaco.editor.defineTheme('q-light', {
    base: 'vs',
    inherit: true,
    rules: [
      { token: 'comment',    foreground: '008000', fontStyle: 'italic' },
      { token: 'string',     foreground: 'A31515' },
      { token: 'q-symbol',   foreground: '0070C1' },
      { token: 'number',     foreground: '098658' },
      { token: 'keyword',    foreground: '7B3E9E', fontStyle: 'bold' },
      { token: 'predefined', foreground: '0070C1' },
      { token: 'operator',   foreground: '555555' },
    ],
    colors: {},
  })
}
