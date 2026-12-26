# blinking-leds

A compact, headless example for GPIO access and MQTT control on a **Raspberry Pi Zero 2 W** using Python (`gpiozero` and `paho-mqtt`) and a [Mosquitto](https://mosquitto.org/) MQTT Server, managed as a non-root `systemd` user service.

## Hardware and Wiring

* **Board:** Raspberry Pi Zero 2 W with [Raspberry Pi OS Lite](https://www.raspberrypi.com/software/)
* **LED 1:** At GPIO 17 with 330 Ohm resistor
* **LED 2:** At GPIO 27 with 330 Ohm resistor
* **Button:** Connected from 3.3 V to GPIO 22 (with internal pull-down enabled)

![Circuit Diagram](circuit.png)

## Setup

Log in to the Raspberry Pi via SSH: `ssh <user>@<hostname-of-pi>`

### 1. Enable GPIO Access

Add your user to the `gpio` group with `sudo usermod -aG gpio "$USER"`, then log in again.

### 2. Install Packages and Configure Mosquitto

Install the MQTT broker and its command-line clients: `sudo apt install mosquitto mosquitto-clients`

Install the necessary Python packages: `sudo apt install python3-gpiozero python3-paho-mqtt` (`paho-mqtt` 2.0 or later is required)

To allow anonymous access from the LAN, create `/etc/mosquitto/conf.d/local.conf` with these two lines:

```conf
listener 1883 0.0.0.0
allow_anonymous true
```

Restart the MQTT broker to apply the configuration: `sudo systemctl restart mosquitto`

### 3. Clone and Test the Project

Clone the repository: `git clone https://github.com/ralph-lange/blinking-leds.git ~/blinking-leds`

Run the script: `python3 ~/blinking-leds/blinking-leds.py`

Both LEDs should blink at a rate of 1 Hz. If you hold the button, the second LED should switch to 5 Hz.

Stop the script with `Ctrl+C`.

### 4. Install the User Service

Link and start the service, and enable lingering so that it starts at boot and keeps running after logout:

```bash
mkdir -p ~/.config/systemd/user
ln -sfn ~/blinking-leds/blinking-leds.service ~/.config/systemd/user/blinking-leds.service
systemctl --user daemon-reload
systemctl --user enable --now blinking-leds.service
sudo loginctl enable-linger "$USER"
```

## Control via MQTT

Install a Mosquitto client on your computer, using the installers from [mosquitto.org/download](https://mosquitto.org/download/) or `sudo apt install mosquitto-clients` on Debian/Ubuntu.

Change the frequency of LED 1, e.g., to 7 Hz: `mosquitto_pub -h <hostname-of-pi> -t pi/led1 -m 7`

The value is the frequency in Hz; `0` turns the LED off and `100` or more turns it on permanently.

LED 2 blinks at 1 Hz, or at 5 Hz while the button is pressed. Its frequency is published on `pi/led2`.

To retrieve the current frequency of LED 2, use: `mosquitto_sub -h <hostname-of-pi> -t pi/led2`

## Notes

* Anonymous MQTT access is only suitable for a trusted network. Enable authentication if the broker is exposed beyond it.
* If GPIO permissions or boot ordering are unreliable in the user session, use a system unit in `/etc/systemd/system/` with `User=<username>` and `After=network-online.target mosquitto.service`.
