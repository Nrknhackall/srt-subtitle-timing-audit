# SRT Subtitle Timing Audit

Check SubRip subtitle cue numbers, timestamp syntax and ranges, cue duration, chronological order, overlaps, and non-empty cue text. The tool reads a local `.srt` file without editing or playing it.

```powershell
python srt_subtitle_timing_audit.py captions.srt
```

Requires Python 3.10+ and the standard library only. Exit status is 0 when the file passes, 1 when issues are found, and 2 when the file cannot be read.

Run tests with `python -m unittest discover -s tests -v`.
