"""
ESP32 Firmware Validation Suite - Python Test Side
Author: Krithiga Ramesh (KrithiCircuitLab)

This Python script connects to the ESP32 via Serial (USB)
and runs automated tests against the firmware.

Requirements:
    pip install pyserial pytest

Usage:
    python test_suite.py --port COM3
    pytest test_suite.py --port COM3 -v
"""

import serial
import time
import argparse
import json
from datetime import datetime


class ESP32TestSuite:
    """
    Professional firmware validation framework for ESP32.
    Sends commands via Serial and validates responses.
    """

    # ── Configuration ──────────────────────────────────
    EXPECTED_VERSION = "1.0.0"
    MIN_HEAP_BYTES   = 100000   # Alert if free heap below 100KB
    MAX_RESPONSE_MS  = 100      # Response must come within 100ms
    WIFI_SSID        = "Starhub_2DD4"
    WIFI_PASS        = "yourpassword"  # ← update this

    def __init__(self, port="COM3", baud=115200, timeout=5):
        """Connect to ESP32 via Serial port."""
        print(f"\n{'='*55}")
        print(f"  ESP32 Firmware Validation Suite")
        print(f"  Author: Krithiga Ramesh | KrithiCircuitLab")
        print(f"  Date:   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Port:   {port} @ {baud} baud")
        print(f"{'='*55}\n")

        try:
            self.serial = serial.Serial(port, baud, timeout=timeout)
            time.sleep(2)  # Wait for ESP32 to boot
            self.serial.flushInput()
            print(f"✅ Connected to ESP32 on {port}\n")
        except serial.SerialException as e:
            print(f"❌ Failed to connect: {e}")
            raise

        self.results = []

    def send_command(self, command, wait_ms=200):
        """Send a command to ESP32 and return the response."""
        self.serial.flushInput()
        self.serial.write(f"{command}\n".encode())
        time.sleep(wait_ms / 1000)
        response = self.serial.readline().decode().strip()
        return response

    def record_result(self, test_name, passed, 
                      details="", duration_ms=0):
        """Record test result for final report."""
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status} | {test_name}")
        if details:
            print(f"         | {details}")
        if duration_ms:
            print(f"         | Duration: {duration_ms:.1f}ms")
        self.results.append({
            "test":     test_name,
            "passed":   passed,
            "details":  details,
            "duration": duration_ms
        })
        return passed

    # ── Test 1: Ping / Response Time ───────────────────
    def test_ping_response_time(self):
        """
        Validates ESP32 responds to PING within 100ms.
        Tests basic communication and response time.
        """
        print("\n[Test 1] Ping Response Time")
        start = time.time()
        response = self.send_command("PING", wait_ms=50)
        elapsed_ms = (time.time() - start) * 1000

        passed = (response == "PONG" and 
                  elapsed_ms < self.MAX_RESPONSE_MS)
        return self.record_result(
            "Ping Response Time",
            passed,
            f"Response: '{response}' | "
            f"Expected: 'PONG' | "
            f"Limit: {self.MAX_RESPONSE_MS}ms",
            elapsed_ms
        )

    # ── Test 2: Firmware Version ───────────────────────
    def test_firmware_version(self):
        """
        Validates correct firmware version is running.
        Critical for OTA update verification.
        """
        print("\n[Test 2] Firmware Version Check")
        response = self.send_command("GET_VERSION")

        expected = f"VERSION:{self.EXPECTED_VERSION}"
        passed = response == expected
        return self.record_result(
            "Firmware Version",
            passed,
            f"Got: '{response}' | Expected: '{expected}'"
        )

    # ── Test 3: Memory Health ──────────────────────────
    def test_memory_health(self):
        """
        Validates free heap memory is above minimum threshold.
        Detects memory leaks in production firmware.
        """
        print("\n[Test 3] Memory Health Check")
        response = self.send_command("GET_HEAP")

        try:
            # Parse HEAP:FREE=xxxxx,MIN=xxxxx
            parts = response.replace("HEAP:", "").split(",")
            free_heap = int(parts[0].split("=")[1])
            min_heap  = int(parts[1].split("=")[1])

            passed = free_heap > self.MIN_HEAP_BYTES
            return self.record_result(
                "Memory Health",
                passed,
                f"Free: {free_heap:,} bytes | "
                f"Min ever: {min_heap:,} bytes | "
                f"Threshold: {self.MIN_HEAP_BYTES:,} bytes"
            )
        except Exception as e:
            return self.record_result(
                "Memory Health", False,
                f"Parse error: {e} | Response: '{response}'"
            )

    # ── Test 4: GPIO Control ───────────────────────────
    def test_gpio_control(self):
        """
        Validates GPIO pin can be set HIGH and LOW.
        Tests hardware I/O control capability.
        """
        print("\n[Test 4] GPIO Control")

        # Test HIGH
        resp_high = self.send_command("SET_GPIO:2:1")
        time.sleep(0.1)

        # Test LOW  
        resp_low = self.send_command("SET_GPIO:2:0")

        passed = ("GPIO_SET:PIN=2,VALUE=1" in resp_high and
                  "GPIO_SET:PIN=2,VALUE=0" in resp_low)
        return self.record_result(
            "GPIO Control",
            passed,
            f"HIGH: '{resp_high}' | LOW: '{resp_low}'"
        )

    # ── Test 5: WiFi Connectivity ──────────────────────
    def test_wifi_connectivity(self):
        """
        Validates ESP32 can connect to WiFi and get IP.
        Tests network stack functionality.
        """
        print("\n[Test 5] WiFi Connectivity")
        print(f"         | Connecting to: {self.WIFI_SSID}")

        cmd = f"CONNECT_WIFI:{self.WIFI_SSID}:{self.WIFI_PASS}"
        response = self.send_command(cmd, wait_ms=12000)

        passed = "WIFI_CONNECTED" in response
        details = response if response else "No response received"
        return self.record_result(
            "WiFi Connectivity", passed, details
        )

    # ── Test 6: Memory Leak Detection ─────────────────
    def test_memory_leak(self, iterations=10):
        """
        Runs repeated commands and checks if heap shrinks.
        Detects memory leaks — critical for production firmware.
        """
        print(f"\n[Test 6] Memory Leak Detection ({iterations} iterations)")

        heap_readings = []
        for i in range(iterations):
            response = self.send_command("GET_HEAP", wait_ms=100)
            try:
                parts    = response.replace("HEAP:", "").split(",")
                free     = int(parts[0].split("=")[1])
                heap_readings.append(free)
            except Exception:
                pass
            time.sleep(0.1)

        if len(heap_readings) < 2:
            return self.record_result(
                "Memory Leak Detection", False,
                "Could not collect enough readings"
            )

        heap_drop = heap_readings[0] - heap_readings[-1]
        # Allow max 1KB drop across iterations
        passed = heap_drop < 1024

        return self.record_result(
            "Memory Leak Detection",
            passed,
            f"Start: {heap_readings[0]:,} bytes | "
            f"End: {heap_readings[-1]:,} bytes | "
            f"Drop: {heap_drop} bytes"
        )

    # ── Run all tests ──────────────────────────────────
    def run_all_tests(self):
        """Run complete test suite and generate report."""
        print("Running all tests...\n")
        print("-" * 55)

        self.test_ping_response_time()
        self.test_firmware_version()
        self.test_memory_health()
        self.test_gpio_control()
        self.test_wifi_connectivity()
        self.test_memory_leak()

        self.generate_report()

    def generate_report(self):
        """Generate final test report."""
        total  = len(self.results)
        passed = sum(1 for r in self.results if r["passed"])
        failed = total - passed

        print(f"\n{'='*55}")
        print(f"  FINAL TEST REPORT")
        print(f"{'='*55}")
        print(f"  Total:  {total} tests")
        print(f"  Passed: {passed} ✅")
        print(f"  Failed: {failed} ❌")
        print(f"  Result: {'PASS ✅' if failed == 0 else 'FAIL ❌'}")
        print(f"{'='*55}\n")

        # Save report to file
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total": total,
                "passed": passed,
                "failed": failed,
                "result": "PASS" if failed == 0 else "FAIL"
            },
            "tests": self.results
        }
        with open("test_report.json", "w") as f:
            json.dump(report, f, indent=2)
        print(f"  Report saved to: test_report.json")

    def close(self):
        """Close serial connection."""
        if self.serial and self.serial.is_open:
            self.serial.close()
            print("\nSerial connection closed.")


# ── Main entry point ───────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="ESP32 Firmware Validation Suite"
    )
    parser.add_argument("--port", default="COM3",
                        help="Serial port (default: COM3)")
    parser.add_argument("--baud", default=115200, type=int,
                        help="Baud rate (default: 115200)")
    args = parser.parse_args()

    suite = ESP32TestSuite(port=args.port, baud=args.baud)
    try:
        suite.run_all_tests()
    finally:
        suite.close()