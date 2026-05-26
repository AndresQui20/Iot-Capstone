from azure.iot.device import ProvisioningDeviceClient
from azure.iot.device import IoTHubDeviceClient

import threading
import random
import json
import time


ID_SCOPE = "0ne011C9ABB"

DEVICES = [

    {
        "device_id": "sensor01",
        "primary_key": "qTIYZl9taIKyi+Fc70OiwmIU/eJ4pgX9apF65dqI8hE="
    },

    {
        "device_id": "sensor02",
        "primary_key": "cSH9t4lVfRPTSF7wtHt/N6keEGF1rFgu2ujYsg6phwQ="
    },

    {
        "device_id": "sensor03",
        "primary_key": "qNeINDiNQ+9F1vljQkuJE5WhjZIkI7dKrlY0XymdUg4="
    },

    {
        "device_id": "sensor04",
        "primary_key": "8eNjZWkxgLjn/lcUbRhNR7puKwUFQ33diESyCIXOelA="
    }

]


def simulate_device(device):

    provisioning_host = "global.azure-devices-provisioning.net"

    provisioning_device_client = ProvisioningDeviceClient.create_from_symmetric_key(
        provisioning_host=provisioning_host,
        registration_id=device["device_id"],
        id_scope=ID_SCOPE,
        symmetric_key=device["primary_key"]
    )

    registration_result = provisioning_device_client.register()

    device_client = IoTHubDeviceClient.create_from_symmetric_key(
        symmetric_key=device["primary_key"],
        hostname=registration_result.registration_state.assigned_hub,
        device_id=device["device_id"]
    )

    device_client.connect()

    print(f'{device["device_id"]} connected!')

    while True:

        data = {
            "temperature": round(random.uniform(20, 35), 2),
            "humidity": round(random.uniform(40, 80), 2),
            "co2": round(random.uniform(300, 900), 2),
            "light": round(random.uniform(100, 1000), 2),
            "pressure": round(random.uniform(900, 1100), 2)
        }

        message = json.dumps(data)

        print(f'{device["device_id"]} -> {message}')

        device_client.send_message(message)

        time.sleep(15)


threads = []

for device in DEVICES:

    thread = threading.Thread(target=simulate_device, args=(device,))
    thread.start()

    threads.append(thread)


for thread in threads:
    thread.join()