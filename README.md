# Railroad Watch — starter

A web dashboard and server-side monitor for the MDOT camera **Square Lake @ W of Opdyke**.

## Honest status
This is a deployable starter, not yet a verified live monitoring service. The dashboard works, but the MDOT camera-list endpoint and extracted image URL must be tested from the actual hosting provider before relying on it. MDOT states Mi Drive camera views are live monitoring and are not continuously recorded. Snapshot-based detection can only see trains present in retrieved images.

The app checks no faster than once every 60 seconds by default. Respect MDOT terms, rate limits, and access restrictions; do not bypass controls.

## Features
- Responsive dashboard, camera status, latest image, event history.
- Reads MDOT's camera-list endpoint and matches route `Square Lake`, location `W of Opdyke`.
- Extracts image source from the camera-list record.
- Optional YOLO detection for the COCO `train` class.
- Requires two consecutive positive snapshots before recording a detection.
- Optional SMTP email with image attachment and 30-minute cooldown.

## Local run
Python 3.11+:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://localhost:5000. First detector run downloads YOLO weights. For dashboard/camera testing without AI set `DETECTOR_ENABLED=false`.

## 24/7 hosting
Dockerfile and Render Blueprint are included. Create a Git repository with these files, connect it to Render as a Blueprint, and deploy. A paid always-on service and persistent disk are recommended; free instances may sleep. Set variables from `.env.example` in the hosting dashboard. Never commit secrets.

For Gmail SMTP use `smtp.gmail.com`, port `587`, and a Google App Password (requires 2-Step Verification), not your normal account password.

## Required validation before use
1. Confirm `/MiDrive/camera/list` is reachable from the deployment host and returns expected JSON.
2. Confirm the Square Lake / W of Opdyke record is uniquely matched.
3. Confirm extracted image URL returns a current image and measure its refresh interval.
4. Test the detector against actual images from this camera. Generic YOLO can miss distant, partial, dark, or obstructed trains.
5. Test email delivery and inspect false positives/negatives before relying on alerts.

Independent project, not affiliated with MDOT. Not a safety-critical or guaranteed train-warning system.
