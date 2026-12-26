import threading, time
from gpiozero import LED, Button
import paho.mqtt.client as mqtt

led1 = LED(17)          # Physical pin 11
led2 = LED(27)          # Physical pin 13
btn  = Button(22, pull_up=False)  # Physical pin 15

mode = 1

def blink_led1():
    global mode
    while True:
        if mode == 0:
            led1.off(); time.sleep(0.1)
        elif mode >= 100:
            led1.on(); time.sleep(0.1)
        else:
            half = 0.5 / mode
            led1.on(); time.sleep(half)
            led1.off(); time.sleep(half)

def blink_led2():
    while True:
        high = btn.is_pressed
        half = 0.1 if high else 0.5  # 5 Hz high, 1 Hz low
        client.publish("pi/led2", 5 if high else 1)
        led2.on(); time.sleep(half)
        led2.off(); time.sleep(half)

def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe("pi/led1")

def on_message(client, userdata, msg):
    global mode
    try:
        val = int(msg.payload.decode())
        if val >= 0:
            mode = val
    except ValueError:
        pass

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect("localhost", 1883)

threading.Thread(target=blink_led1, daemon=True).start()
threading.Thread(target=blink_led2, daemon=True).start()

client.loop_forever()
