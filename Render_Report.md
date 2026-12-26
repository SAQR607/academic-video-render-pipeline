# Render Report — مبادئ الرياضيات والإحصاء (جزء الرياضيات)

- Repository: https://github.com/SAQR607/academic-video-render-pipeline
- Workflow run: https://github.com/SAQR607/academic-video-render-pipeline/actions/runs/51867861447
- Runner: GitHub Actions 1000002963 (ubuntu26)
- Final file: Final_Academic_Video.mp4 — 230.1 s, 28.1 MB
- Specs: 1080x1920, 30 fps, H.264 + AAC (see QC table)

## Quality control

| Check | Status | Detail |
|---|---|---|
| resolution 1080x1920 | PASS | 1080x1920 |
| aspect 9:16 | PASS | 0.562 |
| 30 fps | PASS | 30.00 |
| duration >= 120 s | PASS | 230.1 s |
| video codec h264 | PASS | h264 |
| audio present (aac) | PASS | aac |
| video stream fills timeline | PASS | video 230.1s vs container 230.1s |
| full decode test | PASS | exit 0 |
| black frames >=1.5s | WARN | [blackdetect @ 0x7f1f34002280] black_start:113.366667 black_end:122.666667 black_duration:9.3 |
| silence >4s at -50dB | PASS | none |
| integrated loudness measure | PASS | -13.50 LUFS (pre-master measure) |
| contact sheet | WARN | /home/runner/work/academic-video-render-pipeline/academic-video-render-pipeline/contact_sheet.jpg |

## Notes
- Narration: student's ElevenLabs files, never cut; short scenes stretched proportionally (see Synchronization_Report.md).
- Music/SFX: original synthesis (mix.py) regenerated on the warped timeline; ducked under narration by sidechain compression; mastered to -14 LUFS.
- Silent picture rendered in the cloud from the committed Lemo-Opuscar source (index.html).
