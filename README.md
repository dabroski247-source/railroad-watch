# Railroad Watch

## Latest MDOT camera snapshot

The image below is replaced automatically after each successful scheduled camera check (target: every 5 minutes).

![Latest Square Lake camera image](https://raw.githubusercontent.com/dabroski247-source/railroad-watch/camera-latest/latest.jpg)

Camera: **Square Lake @ W of Opdyke** (MDOT camera 4362).

## Project status

- Camera image retrieval: verified from GitHub Actions.
- Latest still image: automatically published to the `camera-latest` branch and displayed above.
- Archive: a separate workflow saves one timestamped image every 30 minutes to the `camera-archive` branch under `snapshots/YYYY-MM-DD/HH-MM.jpg`. Times use America/Detroit.
- The archive is intended as sample data for later detector development; it is not train-labeled data. It will grow over time.
- Train detection, event history, and email alerts: not yet implemented in the scheduled workflow.

This project is an independent experiment and is not affiliated with MDOT. MDOT camera views are snapshots, not continuous recordings. Checks may be delayed by GitHub Actions, and snapshots can miss trains between checks. Do not use this for safety-critical purposes.

## Existing starter application

The repository also contains an earlier Flask dashboard starter (`app.py`, `templates/`, and `static/`). Its separate server-based monitoring and detection code is not yet connected to the GitHub Actions snapshot workflow.
