#!/usr/bin/env python3
"""Plan voice/scene synchronization and assemble the final narrated video.

Modes:
  plan     probe voice-overs, compute new scene durations (proportional
           stretch so narration is never cut), write sync_plan.json,
           events_warped.json and Synchronization_Report.md
  assemble build Final_Academic_Video.mp4 from out/silent.mp4 + out/mix.wav
           (music+SFX, already warped) + voiceover/*.mp3 with ducking.

Silent-video scene timing (unchanged from Script.md):
  scenes (start, dur): 0:8 8:14 22:21 43:14 57:17 74:16 90:23 113:17 130:7 137:13
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCENES = [(0, 8), (8, 14), (22, 21), (43, 14), (57, 17), (74, 16), (90, 23), (113, 17), (130, 7), (137, 13)]
TAIL = 0.8  # seconds of visual tail kept after each voice-over


def probe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True)
    return float(json.loads(out.stdout)["format"]["duration"])


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-4000:]); sys.exit(f"command failed ({r.returncode}): {cmd[0]} ...")


def plan():
    rows = []; missing = []
    new_start = 0.0; plan_scenes = []
    for i, (os_, od) in enumerate(SCENES, 1):
        vf = ROOT / "voiceover" / f"scene_{i:02d}_voice.mp3"
        if not vf.exists():
            missing.append(vf.name); rows.append((i, vf.name, None, od, 0.0, "MISSING")); continue
        vd = probe_duration(vf)
        nd = max(float(od), vd + TAIL)
        status = "EXTENDED (stretch x%.2f)" % (nd / od) if nd > od else "OK"
        rows.append((i, vf.name, vd, od, nd, status))
        plan_scenes.append({"scene": i, "orig_start": float(os_), "orig_dur": float(od),
                            "new_start": round(new_start, 3), "new_dur": round(nd, 3),
                            "voice_file": vf.name, "voice_dur": round(vd, 3)})
        new_start += nd
    total = round(new_start, 3)
    (ROOT / "sync_plan.json").write_text(json.dumps(
        {"scenes": plan_scenes, "total_new_dur": total, "tail": TAIL}, indent=2), encoding="utf-8")
    # warped SFX/music events onto the new timeline
    evp = ROOT / "events.json"
    warped = []
    if evp.exists():
        ev = json.loads(evp.read_text(encoding="utf-8"))["ev"]
        for e in ev:
            t = float(e["t"])
            for sc in plan_scenes:
                if sc["orig_start"] <= t < sc["orig_start"] + sc["orig_dur"]:
                    nt = sc["new_start"] + (t - sc["orig_start"]) * (sc["new_dur"] / sc["orig_dur"])
                    warped.append({**e, "t": round(nt, 3)}); break
    (ROOT / "events_warped.json").write_text(json.dumps({"dur": total, "ev": warped}, indent=2), encoding="utf-8")
    lines = ["# Synchronization Report — مبادئ الرياضيات والإحصاء (جزء الرياضيات)", "",
             "Rule: narration is never cut. A scene shorter than its voice-over is "
             "stretched proportionally (setpts) so visual events keep their relative "
             "position; a scene longer than its voice-over simply holds.", "",
             "| Scene | Voice-over File | Audio Duration (s) | Scene Duration orig → new (s) | Status |",
             "|---|---|---|---|---|"]
    for (i, name, vd, od, nd, st) in rows:
        vds = f"{vd:.2f}" if vd is not None else "—"
        lines.append(f"| {i:02d} | `{name}` | {vds} | {od:g} → {nd:g} | {st} |")
    lines += ["", f"**Total new duration: {total:.1f} s** (silent cut was 150 s). "
              f"Warped music/SFX events: {len(warped)}."]
    if missing:
        lines.append(f"\n**MISSING voice files: {', '.join(missing)}** — assembly refused.")
    (ROOT / "Synchronization_Report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if missing:
        sys.exit("missing voice-over files: " + ", ".join(missing))
    print(f"plan ok: total {total}s, warped events {len(warped)}")


def assemble():
    plan = json.loads((ROOT / "sync_plan.json").read_text(encoding="utf-8"))
    scenes = plan["scenes"]; total = plan["total_new_dur"]
    silent = ROOT / "out" / "silent.mp4"
    tmp = ROOT / "out" / "scenes"; tmp.mkdir(parents=True, exist_ok=True)
    parts = []
    for sc in scenes:
        out = tmp / f"scene_{sc['scene']:02d}.mp4"; parts.append(out)
        if out.exists(): continue
        factor = sc["new_dur"] / sc["orig_dur"]
        # NOTE: trim inside the filter chain. Input-side -ss/-t followed by
        # setpts silently drops the stretch (verified: output stayed 8.00 s),
        # which desyncs picture from the warped narration timeline.
        vf = (f"trim=start={sc['orig_start']}:end={sc['orig_start']+sc['orig_dur']},setpts=PTS-STARTPTS,"
              f"setpts={factor:.6f}*PTS,fps=30,scale=1080:1920:flags=lanczos,setsar=1,"
              f"trim=duration={sc['new_dur']:.3f},setpts=PTS-STARTPTS")
        run(["ffmpeg", "-y", "-v", "error", "-i", str(silent),
             "-vf", vf,
             "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "16", str(out)])
    concat_list = tmp / "concat.txt"
    concat_list.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in parts), encoding="utf-8")
    video_only = ROOT / "out" / "video_only.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_list),
         "-c", "copy", str(video_only)])
    vdur = probe_duration(video_only)
    print(f"video_only duration {vdur:.2f}s (expected {total:.2f}s)")
    if abs(vdur - total) > 1.5:
        sys.exit(f"ABORT: stretched video is {vdur:.2f}s but narration timeline is {total:.2f}s — refusing desynced assembly")
    # audio graph: narration bus from delayed voices; music ducked by sidechain; loudnorm master
    mix = ROOT / "out" / "mix.wav"
    inputs = ["-i", str(video_only), "-i", str(mix)]
    labels = []
    for k, sc in enumerate(scenes):
        inputs += ["-i", str(ROOT / "voiceover" / sc["voice_file"])]
        ms = int(round(sc["new_start"] * 1000))
        labels.append(f"[{k+2}:a]adelay={ms}|{ms},apad,atrim=0:{total:.3f},aresample=48000[n{k}];")
    narr_join = "".join(f"[n{k}]" for k in range(len(scenes)))
    fc = ("".join(labels) + narr_join +
          f"amix=inputs={len(scenes)}:duration=longest:normalize=0[narr];"
          f"[1:a]apad,atrim=0:{total:.3f},aresample=48000[music];"
          "[narr]asplit=2[narr_main][narr_key];"
          "[music][narr_key]sidechaincompress=threshold=0.03:ratio=8:attack=120:release=600[ducked];"
          "[narr_main][ducked]amix=inputs=2:duration=first:normalize=0[mixed];"
          "[mixed]loudnorm=I=-14:TP=-1.3:LRA=11:linear=false,alimiter=limit=0.89[aout]")
    dest = ROOT / "out" / "Final_Academic_Video.mp4"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc,
         "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", "-t", f"{total:.3f}", str(dest)])
    print("assembled:", dest, dest.stat().st_size, "bytes")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "plan"
    {"plan": plan, "assemble": assemble}[mode]()
