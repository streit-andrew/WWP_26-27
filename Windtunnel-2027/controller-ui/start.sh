#!/bin/sh

# Let the Wayland desktop finish initializing before opening the kiosk UI.
sleep 2
exec /usr/bin/python3 /home/tunnel/wind-tunnel-ui/app.py >>/home/tunnel/wind-tunnel-ui/ui.log 2>&1
