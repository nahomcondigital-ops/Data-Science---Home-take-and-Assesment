"""
Decode a session code from a candidate's submission to get their start time.

Usage: python3 decode_session.py AH-XXXXXXX
"""
import sys
from datetime import datetime

def decode(code):
    encoded = code.replace("AH-", "")
    timestamp_ms = int(encoded, 36)
    start_time = datetime.fromtimestamp(timestamp_ms / 1000)
    return start_time

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 decode_session.py AH-XXXXXXX [email_time]")
        print("  email_time format: 'YYYY-MM-DD HH:MM' (optional)")
        sys.exit(1)

    code = sys.argv[1].strip()
    start = decode(code)
    print(f"Session code: {code}")
    print(f"Started at:   {start.strftime('%Y-%m-%d %H:%M:%S')}")

    if len(sys.argv) >= 3:
        email_str = " ".join(sys.argv[2:])
        email_time = datetime.strptime(email_str, "%Y-%m-%d %H:%M")
        delta = email_time - start
        minutes = delta.total_seconds() / 60
        print(f"Email sent:   {email_time.strftime('%Y-%m-%d %H:%M')}")
        print(f"Elapsed:      {minutes:.1f} minutes")
        if minutes > 45:
            print(f"  ⚠ OVER TIME by {minutes - 40:.0f} minutes")
        elif minutes > 40:
            print(f"  ⚠ Slightly over (within 5 min grace)")
        else:
            print(f"  ✓ Within time limit")
