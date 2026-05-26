from azure.iot.device import ProvisioningDeviceClient
from azure.iot.device import IoTHubDeviceClient

import json
import time
import threading
import random


ID_SCOPE = "0ne011C9ABB"

DEVICES = [

    {
        "device_id": "dataset01",
        "primary_key": "a0CYuXby9KiNr8r2deDnmXh3f+5pJVlBs2naU19/G3U="
    },

    {
        "device_id": "dataset02",
        "primary_key": "1tHqWBmeWvgsAdhW5duXpjxcGGiMG1OavjVKfxtn/TE="
    }

]


historical_data = [

    {
        "temperature": 22.4,
        "humidity": 65.2,
        "pressure": 1002.3,
        "light": 450,
        "co2": 390
    },

    {
        "temperature": 24.1,
        "humidity": 70.5,
        "pressure": 1004.8,
        "light": 520,
        "co2": 410
    },

    {
        "temperature": 27.8,
        "humidity": 80.1,
        "pressure": 998.2,
        "light": 700,
        "co2": 450
    },

    {
        "temperature": 30.3,
        "humidity": 60.4,
        "pressure": 995.5,
        "light": 850,
        "co2": 500
    }

]


def connect_device(device):

    print(f'Connecting {device["device_id"]}...')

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

    return device_client


def send_dataset(device, client):

    while True:

        data = random.choice(historical_data)

        message = json.dumps(data)

        print(f'{device["device_id"]} -> {message}')

        client.send_message(message)

        time.sleep(30)


clients = []

for device in DEVICES:

    client = connect_device(device)

    clients.append((device, client))


threads = []

for device, client in clients:

    thread = threading.Thread(
        target=send_dataset,
        args=(device, client)
    )

    thread.start()

    threads.append(thread)


for thread in threads:
    thread.join()
    