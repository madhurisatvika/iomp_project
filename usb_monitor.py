# import wmi
# import time
# import sqlite3
# from datetime import datetime
# import ctypes
# import os

# DB = "database.db"

# # ===== POPUP WITH YES/NO =====
# def ask_permission(device_name):
#     return ctypes.windll.user32.MessageBoxW(
#         None,
#         f"Unauthorized USB Detected!\n\n{device_name}\n\nAllow this device?",
#         "🚨 USB SECURITY ALERT 🚨",
#         0x00000004 | 0x00000040 | 0x00001000
#     )

# # ===== LOGGING =====
# def log_event(device, status):
#     with open("logs.txt", "a") as f:
#         f.write(f"{datetime.now()} - {device} - {status}\n")

# # ===== AUTH CHECK =====
# def is_authorized(device_id):
#     device_id = device_id.strip().lower()

#     conn = sqlite3.connect(DB)
#     c = conn.cursor()
#     c.execute("SELECT device_id FROM devices")
#     devices = c.fetchall()
#     conn.close()

#     for d in devices:
#         db_id = d[0].strip().lower()

#         # match stable part
#         if db_id in device_id or device_id in db_id:
#             return True

#     return False

# # ===== ADD DEVICE =====
# def add_device(device_id):
#     conn = sqlite3.connect(DB)
#     c = conn.cursor()
#     c.execute("INSERT OR IGNORE INTO devices (device_id) VALUES (?)", (device_id,))
#     conn.commit()
#     conn.close()

# # ===== EJECT USB =====
# def eject_usb():
#     os.system('powershell -command "$drives = (New-Object -comObject Shell.Application).Namespace(17).Items(); foreach ($d in $drives) { $d.InvokeVerb(\'Eject\') }"')

# # ===== GET USB STORAGE DEVICES =====
# def get_usb_devices():
#     c = wmi.WMI()
#     devices = []

#     for disk in c.Win32_DiskDrive():
#         if "USBSTOR" in str(disk.PNPDeviceID):
#             devices.append((str(disk.Caption), str(disk.PNPDeviceID)))

#     return devices

# # ===== MONITOR =====
# def monitor():
#     print("USB Monitoring Started...")

#     known_devices = set([d[1] for d in get_usb_devices()])

#     while True:
#         current = get_usb_devices()
#         current_ids = set([d[1] for d in current])

#         new_devices = current_ids - known_devices

#         for name, device_id in current:
#             if device_id in new_devices:

#                 print("\nDetected USB:", name)
#                 print("ID:", device_id)

#                 if is_authorized(device_id):
#                     print("Status: AUTHORIZED ✅")
#                     log_event(device_id, "AUTHORIZED")

#                 else:
#                     print("Status: UNAUTHORIZED 🚨")
#                     log_event(device_id, "UNAUTHORIZED")

#                     choice = ask_permission(name)

#                     if choice == 6:  # YES
#                         print("User Allowed Device ✅")
#                         log_event(device_id, "USER_ALLOWED")
#                         add_device(device_id)

#                     else:  # NO
#                         print("User Rejected Device ❌")
#                         log_event(device_id, "REJECTED")
#                         eject_usb()

#         known_devices = current_ids
#         time.sleep(2)

# monitor()




# import wmi
# import time
# import sqlite3
# from datetime import datetime
# import ctypes
# import os

# DB = "database.db"

# # ===== POPUP =====
# def ask_permission(device_name):
#     return ctypes.windll.user32.MessageBoxW(
#         None,
#         f"Unauthorized USB Detected!\n\n{device_name}\n\nSend request to Admin?",
#         "🚨 USB SECURITY ALERT 🚨",
#         0x00000004 | 0x00000040 | 0x00001000
#     )

# # ===== LOG =====
# def log_event(device, status):
#     with open("logs.txt", "a") as f:
#         f.write(f"{datetime.now()} - {device} - {status}\n")

# # ===== AUTH CHECK (FIXED) =====
# def is_authorized(device_id):
#     device_id = device_id.strip().lower()

#     conn = sqlite3.connect(DB)
#     c = conn.cursor()
#     c.execute("SELECT device_id FROM devices")
#     devices = c.fetchall()
#     conn.close()

#     for d in devices:
#         db_id = d[0].strip().lower()

#         # ✅ MATCH CORE PART ONLY
#         core_db = db_id.split("&0")[0]
#         core_dev = device_id.split("&0")[0]

#         if core_db == core_dev:
#             return True

#     return False

# # ===== ADD REQUEST =====
# def add_request(name, device_id):
#     conn = sqlite3.connect(DB)
#     c = conn.cursor()
#     c.execute(
#         "INSERT INTO requests (device_name, device_id, status) VALUES (?, ?, 'PENDING')",
#         (name, device_id)
#     )
#     conn.commit()
#     conn.close()

# # ===== EJECT USB (WORKING) =====
# def eject_usb():
#     os.system(
#         'powershell -command "$drives = (New-Object -comObject Shell.Application).Namespace(17).Items(); '
#         'foreach ($d in $drives) { $d.InvokeVerb(\'Eject\') }"'
#     )

# # ===== GET USB DEVICES =====
# def get_usb_devices():
#     c = wmi.WMI()
#     devices = []

#     for disk in c.Win32_DiskDrive():
#         if "USBSTOR" in str(disk.PNPDeviceID):
#             devices.append((str(disk.Caption), str(disk.PNPDeviceID)))

#     return devices

# # ===== MONITOR =====
# def monitor():
#     print("USB Monitoring Started...")

#     known_devices = set([d[1] for d in get_usb_devices()])

#     while True:
#         current = get_usb_devices()
#         current_ids = set([d[1] for d in current])

#         new_devices = current_ids - known_devices

#         for name, device_id in current:
#             if device_id in new_devices:

#                 print("\nDetected USB:", name)
#                 print("ID:", device_id)

#                 # ✅ AUTHORIZED
#                 if is_authorized(device_id):
#                     print("Status: AUTHORIZED ✅")
#                     log_event(device_id, "AUTHORIZED")

#                 # ❌ UNAUTHORIZED
#                 else:
#                     print("Status: UNAUTHORIZED 🚨")
#                     log_event(device_id, "UNAUTHORIZED")

#                     choice = ask_permission(name)

#                     # 👉 YES → SEND REQUEST + BLOCK
#                     if choice == 6:
#                         print("Request sent to Admin ⏳")
#                         log_event(device_id, "REQUESTED")
#                         add_request(name, device_id)

#                         print("⛔ Blocking until approval")
#                         eject_usb()

#                     # 👉 NO → REJECT + EJECT
#                     else:
#                         print("User Rejected Device ❌")
#                         log_event(device_id, "REJECTED")
#                         eject_usb()

#         known_devices = current_ids
#         time.sleep(2)

# monitor()


import wmi
import time
import sqlite3
from datetime import datetime
import ctypes
import os

DB = "database.db"

# ===== POPUP =====
def ask_permission(device_name):
    return ctypes.windll.user32.MessageBoxW(
        None,
        f"Unauthorized USB Detected!\n\n{device_name}\n\nSend request to Admin?",
        "🚨 USB SECURITY ALERT 🚨",
        0x00000004 | 0x00000040 | 0x00001000
    )

# ===== INFO POPUP =====
def show_info(msg):
    ctypes.windll.user32.MessageBoxW(
        None,
        msg,
        "USB Security",
        0x00000040 | 0x00001000
    )

# ===== LOG =====
def log_event(device, status):
    with open("logs.txt", "a") as f:
        f.write(f"{datetime.now()} - {device} - {status}\n")

# ===== AUTH CHECK =====
def is_authorized(device_id):
    device_id = device_id.strip().lower()

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT device_id FROM devices")
    devices = c.fetchall()
    conn.close()

    for d in devices:
        db_id = d[0].strip().lower()

        core_db = db_id.split("&0")[0]
        core_dev = device_id.split("&0")[0]

        if core_db == core_dev:
            return True

    return False

# ===== ADD REQUEST =====
def add_request(name, device_id):
    core_dev = device_id.split("&0")[0]

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "INSERT INTO requests (device_name, device_id, status) VALUES (?, ?, 'PENDING')",
        (name, core_dev)
    )
    conn.commit()
    conn.close()

# ===== EJECT USB =====
def eject_usb():
    os.system(
        'powershell -command "$drives = (New-Object -comObject Shell.Application).Namespace(17).Items(); '
        'foreach ($d in $drives) { $d.InvokeVerb(\'Eject\') }"'
    )

# ===== GET USB DEVICES =====
def get_usb_devices():
    c = wmi.WMI()
    devices = []

    for disk in c.Win32_DiskDrive():
        if "USBSTOR" in str(disk.PNPDeviceID):
            devices.append((str(disk.Caption), str(disk.PNPDeviceID)))

    return devices

# ===== MONITOR =====
def monitor():
    print("USB Monitoring Started...")

    known_devices = set([d[1] for d in get_usb_devices()])

    while True:
        current = get_usb_devices()
        current_ids = set([d[1] for d in current])

        new_devices = current_ids - known_devices

        for name, device_id in current:
            if device_id in new_devices:

                print("\nDetected USB:", name)
                print("ID:", device_id)

                # ✅ AUTHORIZED
                if is_authorized(device_id):
                    print("Status: AUTHORIZED ✅")
                    log_event(device_id, "AUTHORIZED")

                # ❌ UNAUTHORIZED
                else:
                    print("Status: UNAUTHORIZED 🚨")
                    log_event(device_id, "UNAUTHORIZED")

                    choice = ask_permission(name)

                    if choice == 6:  # YES
                        print("Request sent to Admin ⏳")
                        log_event(device_id, "REQUESTED")

                        core_dev = device_id.split("&0")[0]
                        add_request(name, device_id)

                        show_info("⛔ Waiting for Admin Approval...\n\nDevice is temporarily blocked.")
                        eject_usb()

                        # ===== WAIT FOR ADMIN =====
                        while True:
                            conn = sqlite3.connect(DB)
                            c = conn.cursor()

                            c.execute(
                                "SELECT status FROM requests WHERE device_id=? ORDER BY id DESC LIMIT 1",
                                (core_dev,)
                            )
                            result = c.fetchone()
                            conn.close()

                            if result:
                                status = result[0]

                                if status == "APPROVED":
                                    show_info("✅ Approved!\n\nReinsert USB to use.")
                                    print("Admin Approved ✅")
                                    break

                                elif status == "REJECTED":
                                    show_info("❌ Not Allowed by Admin.")
                                    print("Admin Rejected ❌")
                                    break

                            time.sleep(2)

                    else:  # NO
                        print("User Rejected Device ❌")
                        log_event(device_id, "REJECTED")

                        show_info("❌ Device Rejected.\n\nUSB will be removed.")
                        eject_usb()

        known_devices = current_ids
        time.sleep(2)

monitor()