# blinking-leds

A compact, headless IoT example for GPIO access and MQTT control on a **Raspberry Pi Zero 2 WH** using Python (`gpiozero` and `paho-mqtt`), managed as a non-root `systemd` user service.

## Hardware & Wiring

* **Board:** Raspberry Pi Zero 2 WH (Raspberry Pi OS Lite)
* **LED 1:** GPIO 17 (`LED(17)`)
* **LED 2:** GPIO 27 (`LED(27)`)
* **Button:** GPIO 22 (`Button(22)`, internal pull-down, active-high)

## Setup Procedure

### 1. Prepare the User Account and GPIO Access

Ensure your user belongs to the `gpio` group and re-login if needed:

```bash
groups
sudo usermod -aG gpio "$USER"

```

Verify GPIO device nodes are accessible:

```bash
ls -l /dev/gpiomem /dev/gpiochip* 2>/dev/null

```

### 2. Configure Mosquitto for LAN Access (Anonymous)

Configure `/etc/mosquitto/conf.d/local.conf` so Mosquitto listens on port `1883` across all interfaces with anonymous access enabled:

```ini
listener 1883 0.0.0.0
allow_anonymous true

```

Validate the configuration, restart the broker, and confirm the socket binding:

```bash
sudo mosquitto -c /etc/mosquitto/mosquitto.conf -t
sudo systemctl restart mosquitto
ss -tlnp | grep 1883

```

Expected output includes `0.0.0.0:1883` (and optionally `[::]:1883`).

### 3. Clone and Place the Project

Clone the repository into `~/blinking-leds`:

```bash
git clone https://github.com/ralph-lange/blinking-leds.git ~/blinking-leds
cd ~/blinking-leds

```

### 4. Test the Python Script Manually

Check syntax and imports before wiring up auto-start:

```bash
/usr/bin/python3 -m py_compile ~/blinking-leds/blinking-leds.py
/usr/bin/python3 -c "import gpiozero, paho.mqtt.client; print('OK')"

```

Run the script with unbuffered output to verify MQTT connectivity, button events, and LED behavior (including any shared `mode` state across threads):

```bash
cd ~/blinking-leds
PYTHONUNBUFFERED=1 /usr/bin/python3 ~/blinking-leds/blinking-leds.py

```

### 5. Install, Symlink, and Enable the User Service

Using the `blinking-leds.service` file included in the repository:

```bash
mkdir -p ~/.config/systemd/user
rm -f ~/.config/systemd/user/blinking_leds.service
ln -sfn ~/blinking-leds/blinking-leds.service ~/.config/systemd/user/blinking-leds.service
systemctl --user daemon-reload
systemctl --user enable --now blinking-leds.service

```

Enable lingering so the user service stays active after SSH logout and starts on headless boot:

```bash
sudo loginctl enable-linger "$USER"
loginctl show-user "$USER" -p Linger

```

### 6. Verification & Troubleshooting

Check the symlink target and service status:

```bash
readlink -f ~/.config/systemd/user/blinking-leds.service
systemctl --user status blinking-leds.service --no-pager

```

Inspect logs if the service exits (for example with exit code `2` from Python):

```bash
journalctl --user -u blinking-leds.service -n 50 --no-pager
sudo journalctl -u "user@$(id -u).service" -n 50 --no-pager

```

Test MQTT from the Pi and from another machine on the LAN:

```bash
mosquitto_sub -h 127.0.0.1 -p 1883 -t 'test/local' -v
mosquitto_pub -h raspi-zero2w -t pi/led1 -m 7

```

## Notes

* Anonymous MQTT access is convenient for local lab/LAN experiments, but restrict it or move back to authentication if the broker is ever exposed beyond your trusted network.
* If GPIO permissions or boot ordering ever become unreliable in a user session, migrate to a system unit under `/etc/systemd/system/` with `User=<username>` and `After=network-online.target mosquitto.service`.
