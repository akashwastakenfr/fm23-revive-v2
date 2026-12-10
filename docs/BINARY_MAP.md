# Native binary map (curated)

Target: `libFIFAMobileNeon.so.original` — ARM64 ELF64, stripped,
Build ID `5b68aef6cae0402e472aaae084aaa1367661b788`.
`.text` VA/file offset `0x0cf7000`, `.rodata` `0x685d1b0`.

Offsets below are from the old repo's confirmed work. Treat as leads to re-verify.

## Bootstrap / config

| Offset | Purpose |
| --- | --- |
| `0x118ee00`–`0x118f1c4` | builds primary `/config/Android/<ver>/config.ini?` URL |
| `0x118f484`–`0x118f800` | fallback URL builder |
| `0x118f8e8` | `config_verifyFifaMobileHostNameFetch__2` |
| `0x12687f8` | INI section filter (`[default]`, `[platform]`, 6-byte section) |
| `0x126a744` | map lookup by key (`hostName` at `0x6862770`) |
| `0x53c4278` | `HOST NAME VERIFY FAILED` log / popup |
| `0x68053ba` | config host string (patched to `http://127.0.0.1:8080/config/`) |

## Batch RPC

| Offset | Purpose |
| --- | --- |
| `0x4b13ea4` | `BatchResponse::mergeFrom` (1 status, 2 payload, 3 checksum) |
| `0x4b15a74` | `BatchResponseCollection::mergeFrom` |
| `0x4e68fdc` | byte-decoder init (enabled, multiplier) |
| `0x4e69764` | byte decoder: `(multiplier * byte) & 0xff` |
| `0x56f3080` | live batch response loop (`cmp w0,#0xc8` at `0x56f30c0`) |
| `0x56f38b4` | first-response 14-byte trailer stripper |
| `0x57015c0` | CRC32 checksum routine |
| `0x54a4124` | `_decryptPayload` (hook patches to passthrough) |
| `0x54b1b5c` | `RpcService._validateResponse` (hook test point) |

## Manifest / assets

| Offset | Purpose |
| --- | --- |
| `0x128c300` | `manifest.db` open / sqlite3_key (`aes256:mcryan`) |
| `0x128d8f0` | `SELECT src,length,crc FROM resources WHERE name = ?` |
| `0x55688a0` | reads manifest config keys |
| `0x556e654` | manifest/asset error handler |
| `0x5585eb8` | `_loadAllManifests` |
| `0x558acb0` | `_getUrlForName` |

## Frontend / current crash

| Offset | Purpose |
| --- | --- |
| `0x4ed0704` | `FrontEndNode._determineNextState` (login video skip) |
| `0x4f932bc` | warmup complete → force SUCCESS |
| `0x4f93410` | `b.ne → NOP` forces `download_all_complete` (golden patch) |
| `0x4ecb87c` | crash frame: `ldp x9,x8,[x8,#0x18]`, x8 null |
| `0x518f8d4` | stripped function returning the null object |
| `0x1206d10` | backend assets ready (force return value only, preserve body) |

## Golden patch

66 bytes in 4 ranges; reproduced by `scripts/apply_golden_patch.py`.
Only string change: config host at `0x68053ba`.
