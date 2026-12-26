# Railroad Watch

## Project status — December 26, 2026

### Camera snapshots

- **MDOT camera 4362 — Square Lake @ W of Opdyke:** the GitHub Actions workflow downloads and publishes a latest still image to the `camera-latest` branch.
- The workflow's cron expression is `*/5 * * * *`, but the observed scheduled runs on December 26 were roughly 28–59 minutes apart. GitHub Actions scheduling is therefore **not currently reliable enough to promise five-minute monitoring**.
- **MDOT camera 1113 — M-8 @ Oakland St:** identified as a second useful east-facing view, but it has not yet been integrated into the monitor.

Latest published image:

![Latest Square Lake camera image](https://raw.githubusercontent.com/dabroski247-source/railroad-watch/camera-latest/latest.jpg)

### Snapshot archive

The `camera-archive` branch currently contains two images:

- `snapshots/2026-12-25/22-49.jpg`
- `snapshots/2026-12-25/23-05.jpg`

The former 30-minute archive workflow was removed from `main`. The two images prove that the capture-and-save steps worked on push-triggered runs, but there is no evidence of a continuing 30-minute scheduled archive. **Automatic archiving is currently disabled.**

### Train detection and notifications

The repository contains an earlier Flask prototype in `app.py`. It is separate from the GitHub Actions snapshot workflow and has not been verified as a live service.

The prototype currently:
- Polls one configured MDOT camera at a default interval of 60 seconds.
- Loads an Ultralytics YOLO model (default `yolo11n.pt`) and looks for the COCO `train` class.
- Requires a positive result on two consecutive snapshots before logging a possible train event.
- Stores events in SQLite.
- Has an SMTP email-alert function, but it only sends when the SMTP and recipient environment variables are configured.

Still needed before this is a working two-camera alerting system:
1. A dependable always-on polling host and verified access to both camera images.
2. Per-camera image storage, detection state, and event history.
3. Tested train recognition against these particular camera views, including a defined rail-area detection zone and false-positive review.
4. Configured and tested email delivery, alert cooldowns, and notification images.

### Deployment notes

`render.yaml` describes a Render web service with a Starter compute plan, a 1 GB persistent disk, and a 60-second poll interval. It has `autoDeploy: false`. The running deployment state has not been verified. A free Render web service can spin down after 15 minutes without inbound traffic and does not support persistent disks, so it is not a dependable drop-in for the current background monitor and its local event database.

This project is an independent personal experiment and is not affiliated with MDOT. MDOT camera views are still images, not continuous video. Missed snapshots, darkness, distance, occlusion, and model errors can all cause missed detections or false positives. Do not use it for safety-critical purposes.
