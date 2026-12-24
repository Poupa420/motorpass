# Security audit — tpqi_bench `app/` + `firmware/tpqi_rig/` (2026-11-07)

**Mode:** focused source review (security-audit skill, guidance mode), read-only. No target code was executed for the audit itself. The only code run was argument-level checks of `MotorId.parse`, through the project venv.
**Source ref:** `master` @ `59be875` (merge of `audit-3motors`, tag `audit-complete-2026-11-07`).
**Scope:**
- Serial parsing: `validator.py`, `serial_io.py`, `pzem_usb.py`, and the firmware command and PZEM handlers.
- File writes: `storage.py`, `raw_logger.py`, `calibration.py`, `session_cache.py`, motor-folder JSON/CSV, and the `review.py` master CSV export.
- Path construction from motor IDs, and subprocess use.

**Coverage statement:** this is partial coverage. There is no prior ledger. Only the surfaces listed above were reviewed. UI rendering, PyInstaller packaging and the OS / USB permission model are out of scope.

## Trust model

| Principal | Trust | Path into the app |
|---|---|---|
| Operator at the PC | Trusted: owns the data, runs the app | Keyboard: motor ID, nameplate, inspection, skip reasons |
| Arduino Mega (USB CH341) | Semi-trusted hardware: it can malfunction, glitch or be re-flashed | 250000-baud text lines (`S`, `A`, `V`, `B`, `#`) |
| PZEM-004T (USB-TTL) | Semi-trusted hardware | 25-byte Modbus RTU replies |
| PC → firmware | Trusted host | `M1/M0/R1/R0/H/D0-3` commands |
| Readers of exported files (supervisor, report) | Downstream consumers | `master.csv`, JSON, Markdown |

There is no network listener, no authentication surface and no multi-tenant data. The realistic threats are malformed device input and unsafe file paths or contents.

## Results

**Severity counts:** CRITICAL 0 · HIGH 0 · MEDIUM 0 · LOW 1 · INFORMATIONAL 3.

No CRITICAL or HIGH finding, so no code was changed for this audit, as the brief instructed.

### Controls verified (no finding)

| Surface | Evidence | Why it holds |
|---|---|---|
| Motor ID → folder path | `storage.MotorId.parse`: `strip().upper()` then `^(\d{2})(\d{2})(\d{4})#(\d{1,3})$`. `MotorFolder` builds `base/data/<raw>` only from a parsed ID | Digits and `#` only, so traversal is impossible. Checked: `../24102026#1` and `24102026#1/../../x` are rejected, and a trailing newline is stripped |
| Motor-folder file names | `MotorFolder.write_json(name, …)` and `path(name)`: every caller passes a literal constant | No caller-controlled name reaches the filesystem |
| JSON writes | `write_json`: `mkstemp` in the same folder, `fsync`, `os.replace`, overwrite refusal unless explicit | Atomic; no truncated or half-written file on power loss |
| Slow-stream parser | `validator.parse_line`: exact field count (13 or 15), `float()` inside `try`; V/I/P/PF/HZ range-checked (NaN/inf fail the range test); temperatures NaN-isolated per channel | A malformed or hostile line is rejected or reduced to NaN, never a wrong value |
| PZEM USB frames | `pzem_usb.parse_reply`: length == 25, address ∈ {0xF8, 0x01}, function 0x04, byte count 20, CRC-16 checked before `struct.unpack` | Corrupt or forged frames are dropped |
| Firmware command input | `pollCommands`: `static char buf[16]`, writes guarded by `idx < sizeof(buf)-1`, NUL-terminated | No overflow from an over-long host line |
| Firmware `D3<pin>` | `atoi`, then allowlist 7–9 or 24–49 (22/23 refused, D-169) | Arbitrary pin toggling refused |
| Firmware PZEM receive | `g_pz_resp[16]`; `g_pz_total = 3 + 2·N + 2`, with N ≤ 2, so ≤ 9; the loop is bounded by `g_pz_n < g_pz_total` | No overflow |
| Subprocess | `logging_setup`: `["chronyc","tracking"]` and `["timedatectl","status"]`, list form, fixed arguments, `timeout=3`, found with `shutil.which` | No shell, no injection |
| Dangerous sinks | grep for `eval(`, `exec(` (code execution), `pickle`, `yaml.load`, `shell=True`, `os.system` | None; the `exec` hits are Qt `dialog.exec()` calls |
| `master.csv` export | `review._export_csv`: the cells are the motor ID (regex digits), numbers, and `band_status` (always starts with "FINAL" or "PROVISIONAL") | No cell can start with `= + - @`, so CSV/formula injection is impossible |

### LOW-1: the PC serial line buffer has no size cap (robustness)

- **Where:** `app/serial_io.py`, `SerialReader._loop`, where `buf += chunk` runs until a `\n` arrives.
- **Boundary:** device → host process memory.
- **Scenario:** a faulty or re-flashed Mega streams bytes with no newline. The buffer grows at up to about 25 kB/s at 250000 baud, roughly 90 MB/hour, and the app eventually slows or runs out of memory.
- **Impact:** availability of the operator's own session only. No data is disclosed or corrupted, because the raw files are flushed per line. A malfunctioning device is the realistic cause, not an attacker.
- **Smallest fix:** after the `while b"\n" in buf` loop, add `if len(buf) > 4096: buf = b""` and log a warning. The longest legitimate line is under 200 bytes.
- **Status:** not fixed (LOW; the brief says list, don't fix).

### INFO-1: the firmware accepts unauthenticated commands over USB

Anyone with physical USB access to the Mega can send `M1` and energise the motor. This is inherent to a USB-serial bench rig: physical access already equals control. The existing mitigation is the D-147 watchdog, which forces `M0` after 5 s of host silence. Keep the rig PC under the operator's control, and never expose the serial port over a network bridge.

### INFO-2: `rejected.log` stores device-supplied text

Rejected serial lines are written verbatim to `raw/rejected.log`, decoded as UTF-8 with `errors="replace"` and split on `\n`. Nothing analyses this file, so no injection results. It has no size limit beyond daily rotation, so it shares LOW-1's faulty-device growth profile at a slower rate.

### INFO-3: operator text appears in Qt rich-text dialogs

Some `QMessageBox` texts include operator-typed strings, such as the manufacturer and skip reasons, inside `<b>` / `<br>` markup. Qt rich text cannot run script, and the writer and the reader are the same principal, so this is a cosmetic effect only.

## Needs validation

None. Every decision point is in the repository source.

## Not covered (next pass)

- The PyInstaller bundle (`build_exe.spec`) and Windows path behaviour.
- `abort_reconstruction.py` and `data_integrity.py` write paths: their names are constants by grep, but they were not traced in depth.
- The `historical_replay` folder-glob inputs: archive folders are operator-owned.
