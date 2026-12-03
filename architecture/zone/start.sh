#!/bin/sh

# Gateway en arrière-plan
node gateway.js \
  --local_ip "${GW_LOCAL_IP:-0.0.0.0}" \
  --local_port 8282 \
  --local_name "${GW_LOCAL_NAME:-gwf}" \
  --remote_ip "${GW_REMOTE_IP:-127.0.0.1}" \
  --remote_port 8181 \
  --remote_name "${GW_REMOTE_NAME:-gwi}" \
  > /tmp/gateway.log 2>&1 &


sleep 3

# Device au premier plan
node device.js \
  --local_ip "${DEV_LOCAL_IP:-127.0.0.1}" \
  --local_port 9001 \
  --local_name "${DEV_LOCAL_NAME:-dev}" \
  --remote_ip "${DEV_REMOTE_IP:-127.0.0.1}" \
  --remote_port 8282 \
  --remote_name "${DEV_REMOTE_NAME:-gwf}" \
  --send_period 3000 \
  > /tmp/device.log 2>&1