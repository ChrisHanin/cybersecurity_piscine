#!/usr/bin/env python3
"""
Test: El programa rechaza ejecutarse sin root.
"""
import os
import subprocess

try:
    result = subprocess.run(
        ["python3", "irondome.py"],
        capture_output=True,
        text=True
    )
    if os.geteuid() != 0:
        assert "must be run as root" in result.stdout or "must be run as root" in result.stderr, \
            f"Root check message not found.\nstdout: {result.stdout}\nstderr: {result.stderr}"
        print("✅ Root check works correctly")
    else:
        print("⚠️  You are root — cannot test the failure case from here")
except Exception as e:
    print("❌ Error running test:", e)
