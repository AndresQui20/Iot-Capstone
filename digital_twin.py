from azure.iot.device import ProvisioningDeviceClient
from azure.iot.device import IoTHubDeviceClient

import random
import json
import time
import threading


ID_SCOPE = "0ne011C9ABB"

DEVICES = [

    {
        "device_id": "twin01",
        "primary_key": "aF+D2hu03jugKVsE/PkYZVRj89l0mhB9TIZra1/dbkk="
    },

    {
        "device_id": "twin02",
        "primary_key": "VaoRNjYWc3etC4z/efIe8ehcsijnsuIEw6FbcaLdFso="
    }

]


STATUSES = [
    "ON",
    "OFF",
    "MAINTENANCE"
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


def simulate_twin(device, client):

    while True:

        status = random.choice(STATUSES)

        calibration_offset = random.uniform(-2, 2)

        data = {

            "temperature": round(
                random.uniform(18, 40) + calibration_offset,
                2
            ),

            "humidity": round(random.uniform(30, 90), 2),

            "pressure": round(random.uniform(980, 1030), 2),

            "light": round(random.uniform(100, 1000), 2),

            "co2": round(random.uniform(300, 1000), 2)

        }

        message = json.dumps(data)

        print(f'{device["device_id"]} [{status}] -> {message}')

        client.send_message(message)

        reported_properties = {
            "status": status,
            "calibrationOffset": round(calibration_offset, 2)
        }

        client.patch_twin_reported_properties(
            reported_properties
        )

        time.sleep(20)


clients = []

for device in DEVICES:

    client = connect_device(device)

    clients.append((device, client))


threads = []

for device, client in clients:

    thread = threading.Thread(
        target=simulate_twin,
        args=(device, client)
    )

    thread.start()

    threads.append(thread)


for thread in threads:
    thread.join()