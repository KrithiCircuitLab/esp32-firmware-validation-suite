![Status](https://img.shields.io/badge/Status-Complete-brightgreen)
![ESP32](https://img.shields.io/badge/Hardware-ESP32-blue)
![Python](https://img.shields.io/badge/Python-3.11-yellow)
![License](https://img.shields.io/badge/License-MIT-green)


# ESP32 Firmware Validation Suite

Automated Python test framework for validating ESP32 
embedded firmware — built as part of my embedded 
firmware engineering portfolio.

## What this covers
- Serial communication testing (pyserial)
- Automated test cases (pytest)
- WiFi connectivity validation
- OTA update verification
- Memory leak detection
- CI/CD pipeline (GitHub Actions)

## Tech Stack
- Python 3.x
- pytest
- pyserial
- GitHub Actions
- ESP32 / ESP-IDF## Test Results
- 
## Test Results
![Test Results](test_results.png)
<img width="935" height="455" alt="image" src="https://github.com/user-attachments/assets/2adef4c5-76f9-42c7-802d-a1492918e832" />
<img width="844" height="329" alt="image" src="https://github.com/user-attachments/assets/4920652d-bc4c-4995-812b-fb46a14a99fb" />

## How to run
1. Flash firmware to ESP32:
   idf.py -p COM3 flash

2. Install Python requirements:
   pip install pyserial

3. Run test suite:
   python test_suite.py --port COM3

## Status
Complete !

## Author
Krithiga Ramesh — Embedded Firmware Engineer
Singapore 🇸🇬
