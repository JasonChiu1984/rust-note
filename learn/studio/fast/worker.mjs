import { WASI, File, OpenFile, PreopenDirectory, ConsoleStdout, Directory } from '@bjorn3/browser_wasi_shim'

// The browser compiles the immutable module once. Each invocation receives
// a new WASI file tree, argv, standard input, memory and output streams.
export function execute({ module, key, kind, stdin = '', arg, files }) {
  const encode = (s) => new TextEncoder().encode(s)
  const argv = [key]
  if (kind === 'go') argv.push(key)
  if (kind === 'gotests')
    argv.push('-test.v', '-test.run', key === 's50go' ? '^TestRemaining$' : '^Test(Add|Zero)$')
  if (kind === 'business' || key === 's51rs') argv.push('--test-threads=1')
  if (arg !== undefined) argv.push(arg)
  const tree = new Map(Object.entries(files || {}).map(([name, s]) => [name, new File(encode(s))]))
  tree.set('tmp', new Directory(new Map()))
  let size = 0
  const stream = () => {
    const decoder = new TextDecoder()
    let text = ''
    return {
      fd: new ConsoleStdout((data) => {
        size += data.length
        if (size > 192000) throw Error('輸出過長')
        text += decoder.decode(data, { stream: true })
      }),
      read: () => text + decoder.decode(),
    }
  }
  const out = stream(),
    err = stream()
  const wasi = new WASI(
    argv,
    ['TMPDIR=/tmp', 'PWD=/'],
    [new OpenFile(new File(encode(stdin))), out.fd, err.fd, new PreopenDirectory('/', tree)],
    { debug: false },
  )
  const instance = new WebAssembly.Instance(module, { wasi_snapshot_preview1: wasi.wasiImport })
  const rc = wasi.start(instance)
  return { ok: rc === 0, out: out.read(), err: err.read() }
}
self.onmessage = ({ data }) => {
  try {
    self.postMessage(execute(data))
  } catch {
    self.postMessage({ unavailable: true })
  }
}
