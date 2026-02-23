import threading
import time
from Ammeters.Circutor_Ammeter import CircutorAmmeter
from Ammeters.client import request_current_from_ammeter

# Start CIRCUTOR emulator
circutor = CircutorAmmeter(5002)
emulator_thread = threading.Thread(target=circutor.start_server, daemon=True)
emulator_thread.start()

time.sleep(2)

# Test connection
print("Testing CIRCUTOR connection...")
print("Command to send:", repr(b'MEASURE_CIRCUTOR -get_measurement'))

request_current_from_ammeter(5002, b'MEASURE_CIRCUTOR -get_measurement')

print("Done!")
