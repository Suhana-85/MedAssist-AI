import sys

def main():
    try:
        import serial
        import serial.tools.list_ports
        print("SUCCESS: pyserial is installed correctly.")
    except ImportError as e:
        print(f"ERROR: Failed to import serial. {e}")
        sys.exit(1)

    ports = list(serial.tools.list_ports.comports())
    print(f"\nFound {len(ports)} active COM port(s):")
    for p in ports:
        print(f"  - Device: {p.device} | Description: {p.description}")

    if not ports:
        print("\nERROR: No active COM ports found! Is the Arduino connected via USB?")
        sys.exit(1)

    # Try to read from the ports
    for p in ports:
        target = p.device
        print(f"\nAttempting to connect to {target}...")
        try:
            ser = serial.Serial(target, 9600, timeout=3)
            print(f"SUCCESS: Opened {target}! Waiting for data (timeout 3s)...")
            line = ser.readline().decode('utf-8').strip()
            if line:
                print(f"SUCCESS: Received data -> '{line}'")
            else:
                print("WARNING: Connected, but received no data (timeout).")
            ser.close()
        except Exception as e:
            print(f"ERROR: Failed to connect to {target}. Reason: {e}")

if __name__ == '__main__':
    main()

