# Batch sink example (Node streams)

Input is already-parsed records. Configure the parser's byte limit separately. The sink checks serialized record/batch size and clears a batch only after a successful flush. `flushBatch` must implement the transaction + checkpoint contract. JSON sizing suits JSON-compatible records only.

```javascript
import { Writable } from 'node:stream';

export function createBatchSink({ flushBatch, maxRows = 5000,
  maxBytes = 4 * 1024 * 1024, maxRecordBytes = 256 * 1024 }) {
  if (!Number.isInteger(maxRows) || maxRows < 1 ||
      !(maxBytes > 0 && maxRecordBytes > 0 && maxRecordBytes <= maxBytes)) {
    throw new RangeError('Invalid batch limits');
  }
  let rows = [];
  let bytes = 0;
  async function flush() {
    if (!rows.length) return;
    await flushBatch(rows);
    rows = [];
    bytes = 0;
  }
  return new Writable({
    objectMode: true,
    highWaterMark: 1,
    write(row, encoding, callback) {
      (async () => {
        const json = JSON.stringify(row);
        if (json === undefined) throw new TypeError('Record must be JSON-compatible');
        const size = Buffer.byteLength(json);
        if (size > maxRecordBytes) throw new RangeError('Record too large');
        if (rows.length && bytes + size > maxBytes) await flush();
        rows.push(row);
        bytes += size;
        if (rows.length >= maxRows || bytes >= maxBytes) await flush();
      })().then(() => callback(), (error) => callback(error));
    },
    final(callback) {
      flush().then(() => callback(), (error) => callback(error));
    },
  });
}
```

Use `await pipeline(source, parser, sink, {signal})` from `node:stream/promises`. Batch size alone does not bound memory: object overhead and upstream buffering also count. Source: [Node stream implementer contract](https://nodejs.org/api/stream.html#transform_transformchunk-encoding-callback).
