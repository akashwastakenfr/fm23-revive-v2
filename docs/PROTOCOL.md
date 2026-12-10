# Client–server protocol (curated)

## Stage 1 — bootstrap config

Requests:
- `GET /config/Android/<version>/config.ini?<uint64>`
- fallback `GET /config/Android/default/config.ini?<uint64>`

Parsing rules:
- The INI section must be `[default]`. Other sections are ignored with empty filters.
- Verification passes iff `hostName` exists in the parsed map. No RSA/HMAC check.
- On failure the client logs `HOST NAME VERIFY FAILED. url:` and shows an error popup.

Working fixture (bedo's 10-key config):

```ini
[default]
hostName=http://127.0.0.1:8080
alternateHostName=http://127.0.0.1:8080
current_contents_version=18.1.03
current_server_version=18.1.03
client_version_override=
replay_version=1
latency_metrics_log_enabled=false
latency_metrics_log_sample_batch_size=1
latency_metrics_log_sample_size=1
batch_checksum_enabled=false
obfuscation_enabled=false
```

Critical: `manifest_crc=0` and zero manifest lengths. Advertising real values caused
an endless re-download loop.

## Stage 2 — `/g/game/batch`

Headers: `User-Agent: ProtoHttp 1.3/DS 15.1.3.0.4 (Android)`,
`Content-Type: application/x.binary`, `Accept: application/x.binary`.

Request (`BatchCollection`):
- field 1, wire type 3/4 group, repeated `Batch`:
  - 1 bytes = endpoint name, 2 bytes = payload, 3 varint = id, 4 varint = isRetry
- field 2 varint = batchId

Response (`BatchResponseCollection`):
- field 1, group, repeated `BatchResponse`:
  - 1 varint = status (must be `200`/`0xc8`), 2 bytes = payload, 3 = checksum

Checksum: `zlib.crc32(raw_payload + bytes.fromhex("22ecd02d437fdc88")) & 0xffffffff`.

First non-empty reply needs a 14-byte trailer:
`[5 bytes] + [4-byte big-endian w2 = 1] + [5 bytes]`. The client strips it and uses
a byte decoder `(multiplier * byte) & 0xff`; multiplier 1 is identity.

Known ops: `game/system/settings`, `game/loginvideo/getCurrentVideo`,
`game/telemetry/logNonSessionEvent`, `game/player_leveling/crafting/constants`.

Note: what looked like "garbled responses" was actually obfuscated **request names**;
the client scrambles op names and the server decoder unscrambles them.

## Stage 3 — content / manifest

- `GET /cdn/manifest.db.zip`, `GET /cdn/config_manifest.db`, `/cdn/*`, `/assets/*`.
- `manifest.db` is a raw SQLite3 DB. Plain download is rekeyed in place with
  wxSQLite3 key `b"aes256:mcryan"`.
- Lookup: `SELECT src,length,crc FROM resources WHERE name = ?`. Zero rows for a
  required startup resource → `Error_Resource_Header`.
- Real manifest: 5,152,768 bytes, CRC32 3763764066, 1847 rows, 1138 assets.

Other endpoints seen: `/ea/gateway.ea.com//proxy/identity/geoagerequirements`,
`/ea/accounts.ea.com/connect/auth`, `/connect/token`, `/hygeia/...`, GameTalk 9876.
