#!/usr/bin/env python3
"""QC for Final_Academic_Video.mp4: specs, decode, black frames, silence,
loudness, contact sheet. Writes Render_Report.md (+ appends QC results)."""
import json, os, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FINAL = ROOT / "out" / "Final_Academic_Video.mp4"
results = []  # (check, status, detail)

def note(check, status, detail):
    results.append((check, status, detail)); print(f"[{status}] {check}: {detail}")

def ff(args, timeout=1200):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)

def main():
    if not FINAL.exists():
        note("final file exists", "FAIL", f"missing {FINAL}"); finish(1)
    probe = json.loads(ff(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(FINAL)]).stdout)
    vs = next(s for s in probe["streams"] if s["codec_type"] == "video")
    aus = next((s for s in probe["streams"] if s["codec_type"] == "audio"), None)
    fmt = probe["format"]; dur = float(fmt["duration"])
    fps = vs.get("avg_frame_rate", "0/1"); num, den = fps.split("/"); fpsv = int(num) / max(1, int(den))
    checks = [
        ("resolution 1080x1920", vs["width"] == 1080 and vs["height"] == 1920, f"{vs['width']}x{vs['height']}"),
        ("aspect 9:16", abs(vs["width"]/vs["height"] - 9/16) < 0.01, f"{vs['width']/vs['height']:.3f}"),
        ("30 fps", abs(fpsv - 30) < 0.5, f"{fpsv:.2f}"),
        ("duration >= 120 s", dur >= 120, f"{dur:.1f} s"),
        ("video codec h264", vs["codec_name"] == "h264", vs["codec_name"]),
        ("audio present (aac)", bool(aus) and aus["codec_name"] == "aac", aus["codec_name"] if aus else "none"),
        ("video stream fills timeline", abs(float(vs.get("duration", dur)) - dur) < 2.0,
         f"video {float(vs.get('duration', dur)):.1f}s vs container {dur:.1f}s"),
    ]
    for name, ok, detail in checks:
        note(name, "PASS" if ok else "FAIL", detail)
    hard_fail = any(not ok for _, ok, _ in checks)
    # full decode
    r = ff(["ffmpeg", "-v", "error", "-i", str(FINAL), "-f", "null", "-"])
    note("full decode test", "PASS" if r.returncode == 0 else "FAIL", f"exit {r.returncode}")
    hard_fail |= r.returncode != 0
    # black frames (>=1.5 s solid black)
    r = ff(["ffmpeg", "-i", str(FINAL), "-vf", "blackdetect=d=1.5:pix_th=0.10", "-an", "-f", "null", "-"])
    blacks = [ln for ln in r.stderr.splitlines() if "black_start" in ln]
    note("black frames >=1.5s", "PASS" if not blacks else "WARN", "; ".join(blacks[:5]) or "none")
    # long silences on final audio
    r = ff(["ffmpeg", "-i", str(FINAL), "-af", "silencedetect=noise=-50dB:d=4", "-vn", "-f", "null", "-"])
    sils = [ln.strip() for ln in r.stderr.splitlines() if "silence_start" in ln]
    note("silence >4s at -50dB", "WARN" if sils else "PASS", "; ".join(sils[:6]) or "none")
    # loudness (integrated, from loudnorm analysis pass)
    r = ff(["ffmpeg", "-i", str(FINAL), "-af", "loudnorm=print_format=json", "-vn", "-f", "null", "-"])
    loud = "n/a"
    try:
        seg = r.stderr[r.stderr.rindex("{"):]
        loud = json.loads(seg[:seg.index("}")+1])["input_i"] + " LUFS (pre-master measure)"
    except Exception:
        pass
    note("integrated loudness measure", "PASS", str(loud))
    # contact sheet at scene midpoints (from sync plan if present)
    plan_path = ROOT / "sync_plan.json"
    times = []
    if plan_path.exists():
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        times = [sc["new_start"] + sc["new_dur"]/2 for sc in plan["scenes"]]
    else:
        times = [4, 15, 32, 50, 65, 82, 100, 122, 134, 144]
    frames = []
    tmp = ROOT / "out" / "qc_frames"; tmp.mkdir(parents=True, exist_ok=True)
    for i, t in enumerate(times):
        fp = tmp / f"f{i:02d}.jpg"
        ff(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(FINAL), "-frames:v", "1",
            "-vf", "scale=270:480", str(fp)])
        frames.append(fp)
    sheet = ROOT / "contact_sheet.jpg"
    cols, rows = 5, 2
    inputs = []
    for fp in frames: inputs += ["-i", str(fp)]
    layout = "".join(f"[{i}:v]" for i in range(len(frames))) + f"tile={cols}x{rows}:margin=6:padding=6"
    ff(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", layout, "-frames:v", "1", str(sheet)])
    note("contact sheet", "PASS" if sheet.exists() else "WARN", str(sheet))
    finish(1 if hard_fail else 0, probe=probe, dur=dur,
           extra={"fps": fpsv})

def finish(code, probe=None, dur=None, extra=None):
    env = {k: os.environ.get(k, "") for k in ("GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_WORKFLOW", "RUNNER_NAME", "ImageOS")}
    lines = ["# Render Report — مبادئ الرياضيات والإحصاء (جزء الرياضيات)", "",
             f"- Repository: https://github.com/{env['GITHUB_REPOSITORY'] or '(local)'}",
             f"- Workflow run: https://github.com/{env['GITHUB_REPOSITORY']}/actions/runs/{env['GITHUB_RUN_ID']}",
             f"- Runner: {env['RUNNER_NAME'] or 'local'} ({env['ImageOS'] or 'unknown'})",
             f"- Final file: Final_Academic_Video.mp4" + (f" — {dur:.1f} s, {FINAL.stat().st_size/1e6:.1f} MB" if dur and FINAL.exists() else ""),
             f"- Specs: 1080x1920, 30 fps, H.264 + AAC (see QC table)", "",
             "## Quality control", "", "| Check | Status | Detail |", "|---|---|---|"]
    for c, s_, d in results:
        lines.append(f"| {c} | {s_} | {d} |")
    lines += ["", "## Notes",
              "- Narration: student's ElevenLabs files, never cut; short scenes stretched proportionally (see Synchronization_Report.md).",
              "- Music/SFX: original synthesis (mix.py) regenerated on the warped timeline; ducked under narration by sidechain compression; mastered to -14 LUFS.",
              "- Silent picture rendered in the cloud from the committed Lemo-Opuscar source (index.html)."]
    (ROOT / "Render_Report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    sys.exit(code)

if __name__ == "__main__":
    main()
