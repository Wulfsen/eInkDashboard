# eInk Dashboard (Raspberry Pi & Waveshare 7.5" HAT B)

A Python-based e-Ink dashboard designed for a Raspberry Pi (including Raspberry Pi Zero) paired with a 3-color **Waveshare 7.5" e-Paper HAT (B)** (Black / White / Red). It displays modular information such as weather, calendar events, financial charts, and daily widgets.

---

## Hardware & Software Prerequisites

* **Hardware:** Raspberry Pi (e.g., Raspberry Pi Zero W / Zero 2 W) with Raspberry Pi OS (Bookworm / Trixie)
* **Display:** Waveshare 7.5" e-Paper HAT (B) (3-color) connected via SPI
* **Python:** Python 3.11+ (tested with Python 3.13)

---

## 1. Enable SPI on the Raspberry Pi

Before running the dashboard, make sure the SPI interface is enabled:

```bash
sudo raspi-config
```

Navigate to **Interface Options → SPI**, select **Yes**, and reboot the system:

```bash
sudo reboot
```

Verify that the SPI devices are available after rebooting:

```bash
ls -l /dev/spidev*
```

---

## 2. Installation & Setup

### Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL> ~/eInkDashboard
cd ~/eInkDashboard
```

### Create Your Configuration File

Copy the example configuration file and adjust it to your needs:

```bash
cp config.example.json config.json
nano config.json
```

Validate that your `config.json` contains valid JSON syntax:

```bash
python3 -m json.tool config.json > /dev/null && echo "config.json OK"
```

### Install System Dependencies & Virtual Environment

Install heavy scientific and system-level packages via `apt` for stability on ARM/Raspberry Pi OS, and create a virtual environment (`.venv`) with `--system-site-packages` so it can access them:

```bash
sudo apt update
sudo apt install -y python3-pandas python3-numpy python3-pil python3-icalendar

python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install --no-cache-dir yfinance "git+https://github.com/waveshareteam/e-Paper.git#subdirectory=RaspberryPi_JetsonNano/python"
```

---

## 3. Manual Execution

To run the dashboard manually inside your virtual environment:

```bash
cd ~/eInkDashboard
source .venv/bin/activate
python3 eInkDashboard.py
```

Press `Ctrl + C` to stop a foreground run.

---

## 4. Autostart on a Headless Raspberry Pi Zero (via `systemd`)

To run a Python script inside a virtual environment (`.venv`) automatically on boot on a headless Raspberry Pi Zero, creating a **`systemd` service** is the cleanest and most reliable approach. You do not need to manually `source .../activate`—instead, call the `.venv` Python interpreter directly using its full path.

Setting `After=network-online.target`, defining `WorkingDirectory`, and configuring `Restart=on-failure` ensures the script waits for network availability and recovers gracefully if a transient error occurs during boot.

### Create the `systemd` Service File

Create a new unit file at `/etc/systemd/system/einkdashboard.service`:

```bash
sudo nano /etc/systemd/system/einkdashboard.service
```

Add the following configuration (adjust `User`, `Group`, and paths if your setup differs):

```ini
[Unit]
Description=eInk Dashboard Service
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
User=epaper
Group=epaper
WorkingDirectory=/home/epaper/eInkDashboard
ExecStart=/home/epaper/eInkDashboard/.venv/bin/python -u /home/epaper/eInkDashboard/eInkDashboard.py
Restart=on-failure
RestartSec=15

[Install]
WantedBy=multi-user.target
```

> **Note:** The `-u` flag forces unbuffered `stdout` and `stderr`, ensuring log messages appear immediately in `journalctl`.

Verify the file contents:

```bash
cat /etc/systemd/system/einkdashboard.service
```

### Enable and Start the Service

Reload `systemd`, enable the service to start automatically on boot, and start it immediately to test:

```bash
sudo systemctl daemon-reload
sudo systemctl enable einkdashboard.service
sudo systemctl start einkdashboard.service
```

Verify that the service is both enabled and running:

```bash
sudo systemctl is-enabled einkdashboard.service
sudo systemctl is-active einkdashboard.service
```

### Check Status and Logs

Inspect the service status and live logs to confirm the script starts without errors:

```bash
sudo systemctl status einkdashboard.service
```

To follow live log output:

```bash
sudo journalctl -u einkdashboard.service -f
```

### Useful Management Commands

* **Stop the service** (e.g., before manual testing or maintenance):
  ```bash
  sudo systemctl stop einkdashboard.service
  ```
* **Restart the service** (e.g., after updating code or `config.json`):
  ```bash
  sudo systemctl restart einkdashboard.service
  ```
* **Disable autostart on boot:**
  ```bash
  sudo systemctl disable einkdashboard.service
  ```
