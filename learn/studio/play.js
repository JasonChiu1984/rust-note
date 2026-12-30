// Only the current buffer and the original support files are sent to a compiler.
const Playground = (() => {
  const { items, zone } = studioCatalog
  const fixtures = Object.entries({ 'zone.txt': zone, ...studioCatalog.files })
  const text = JSON.stringify
  const rustString = (s) =>
    '"' +
    Array.from(s, (c) =>
      c < ' ' || c === '\x7f'
        ? '\\u{' + c.codePointAt(0).toString(16) + '}'
        : c === '"' || c === '\\'
          ? '\\' + c
          : c,
    ).join('') +
    '"'
  function rust({ key, code, arg, stdin }) {
    // The annotated source tab edits the same file as its main-book chapter.
    if (/^m\d\d$/.test(key)) {
      key = Object.keys(items).find((k) => k[0] === 'c' && items[k].path === items[key].path)
    }
    const source = (k) => (key === k ? code : items[k].code)
    const sql = { 'schema.sql': 'c18', 'v2.sql': 'c42', 'audit.sql': 'c43' }
    const embed = (s) =>
      s.replace(/include_str!\("(?:\.\.\/(?:\.\.\/)?src\/)?(schema\.sql|v2\.sql|audit\.sql)"\)/g, (_, n) =>
        rustString(source(sql[n])),
      )
    const file = items[key]
    let tests = !!file.tests,
      offset = 0
    let body = code
    if (/^s4[45]rs$/.test(key)) {
      body = body.replace(
        /fn\s+main\s*\(\s*\)[^{]*\{/,
        (head) =>
          head +
          fixtures
            .map(
              ([name, body]) =>
                ' std::fs::write(' +
                rustString(name) +
                ',' +
                rustString(body) +
                ').expect(' +
                rustString(name) +
                ');',
            )
            .join(''),
      )
    }
    if (key === 'm03rs') body = body.replace('e.extended_code ==', 'i32::from(e.extended_code) ==')
    if (file.cases) {
      body = embed(
        body.replaceAll(
          'std::env::args()',
          () => '[String::from("lesson"), String::from(' + rustString(arg) + ')].into_iter()',
        ),
      )
    }
    if (file.input) {
      body = body.replaceAll(
        'io::stdin().lock()',
        () => 'io::Cursor::new(' + rustString(stdin) + '.as_bytes())',
      )
    }
    const core = { c17: 'domain', c19: 'db', c20: 'stock', c21: 'orders', c22: 'history' }
    const checked = key in core || ['c18', 'c27', 'c42', 'c43', 'c44'].includes(key)
    if (checked || body.includes('harbor::')) {
      const deps =
        Object.entries(core)
          .sort(([a], [b]) => (a === key ? -1 : b === key ? 1 : 0))
          .map(([k, name]) => 'pub mod ' + name + ' {\n' + embed(source(k)) + '\n}\n')
          .join('') + 'extern crate self as harbor;\npub use db::Store;\npub use history::Report;\n'
      if (checked) {
        tests = true
        const test = ['c22', 'c42', 'c43', 'c44'].includes(key) ? 'c44' : 'c27'
        const suite =
          test === 'c27'
            ? source(test)
                .split('#[test]')
                .slice(0, 7)
                .join('#[test]')
                .replace('use std::sync::{Arc, Barrier};', '')
            : source(test)
        const checks = 'mod checks {\n' + embed(suite) + '\n}\n'
        body = test === key ? checks + deps : deps + checks
      } else {
        body =
          'mod program {\n' +
          body.replace(/\bfn\s+main\s*\(/, 'pub fn main(') +
          '\n}\nfn main() -> impl std::process::Termination { program::main() }\n' +
          deps
      }
      offset = 1
    }
    return { body, tests, offset }
  }
  function go({ key, code, arg, stdin }) {
    if (items[key].cases) code += '\nfunc init(){os.Args=[]string{"lesson",' + text(arg) + '}}\n'
    if (/^s4[45]go$/.test(key))
      code += fixtures
        .map(
          ([name, body]) =>
            '\nfunc init(){if e:=os.WriteFile(' +
            text(name) +
            ',[]byte(' +
            text(body) +
            '),0600);e!=nil{panic(e)}}\n',
        )
        .join('')
    if (items[key].input)
      code +=
        '\nfunc init(){f,e:=os.CreateTemp("","input");if e!=nil{panic(e)};if _,e=f.WriteString(' +
        text(stdin) +
        ');e!=nil{panic(e)};if _,e=f.Seek(0,0);e!=nil{panic(e)};os.Stdin=f}\n'
    return code
  }
  async function send(url, body, signal, headers = {}) {
    return RunIO.deadline(signal, 25000, async (cancel) => {
      const res = await fetch(url, {
        redirect: 'error',
        priority: 'high',
        method: 'POST',
        credentials: 'omit',
        referrerPolicy: 'no-referrer',
        headers,
        body,
        signal: cancel,
      })
      if (!res.ok) throw RunIO.http(res)
      const data = await res.json().catch(() => null)
      if (!data) throw RunIO.transient('編譯服務回覆不完整')
      if (data.error) throw Error(data.error)
      return data
    })
  }
  function rustPayload(job) {
    const { body, tests, offset } = rust(job)
    return {
      offset,
      payload: {
        channel: 'stable',
        mode: 'debug',
        edition: '2024',
        crateType: 'bin',
        tests,
        code: body,
        backtrace: false,
      },
    }
  }
  async function remote(job, signal, report = () => {}, preview = () => {}) {
    if (items[job.key].lang !== 'go' && typeof RustStream !== 'undefined') {
      report('正在連接 Rust Playground', 1)
      const { offset, payload } = rustPayload(job)
      const result = await RustStream.execute(job.key, payload, signal, report, preview)
      if (result) return { ...result, offset, transport: 'WebSocket' }
      signal.throwIfAborted()
    }
    return RunIO.retry(signal, report, '自動重試編譯', (i) => {
      report(i ? '正在重新編譯與執行' : '正在編譯與執行', 2)
      return compile(job, signal)
    })
  }
  async function compile(job, signal) {
    if (items[job.key].lang === 'go') {
      const data = await send(
        'https://play.golang.org/compile',
        new URLSearchParams({ version: '2', body: go(job), withVet: 'false' }),
        signal,
      )
      if (typeof data.Errors !== 'string') throw Error('Go 回傳格式不符')
      let out = '',
        err = data.Errors
      for (const event of data.Events || []) {
        if (event.Kind === 'stderr') err += event.Message
        else out += event.Message
      }
      return { ok: !data.Errors && !data.Status && !data.TestsFailed, out, err }
    }
    const { payload, offset } = rustPayload(job)
    const data = await send('https://play.rust-lang.org/execute', JSON.stringify(payload), signal, {
      'Content-Type': 'application/json',
    })
    if (typeof data.success !== 'boolean') throw Error('Rust 回傳格式不符')
    return { ok: data.success, out: data.stdout, err: data.stderr, offset }
  }
  return { remote, rust, go }
})()
