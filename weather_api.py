from azure.iot.device import ProvisioningDeviceClient
from azure.iot.device import IoTHubDeviceClient

import random
import json
import time
import threading


ID_SCOPE = "0ne011C9ABB"

DEVICES = [

    {
        "device_id": "weather01",
        "primary_key": "SplDA65x66KfxAMkA41hV44OcwQ6rVtiWUwLAHc3Cms="
    },

    {
        "device_id": "weather02",
        "primary_key": "WNZbTnSsZOtPojEUDUS6prps6wwgZiPTOVlqkZps76g="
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


def send_weather_data(device, client):

    while True:

        data = {

            "temperature": round(random.uniform(24, 34), 2),

            "humidity": round(random.uniform(60, 95), 2),

            "pressure": round(random.uniform(990, 1020), 2),

            "light": round(random.uniform(200, 900), 2),

            "co2": round(random.uniform(350, 500), 2)

        }

        message = json.dumps(data)

        print(f'{device["device_id"]} -> {message}')

        client.send_message(message)

        time.sleep(60)


clients = []

for device in DEVICES:

    client = connect_device(device)

    clients.append((device, client))


threads = []

for device, client in clients:

    thread = threading.Thread(
        target=send_weather_data,
        args=(device, client)
    )

    thread.start()

    threads.append(thread)


for thread in threads:
    thread.join()