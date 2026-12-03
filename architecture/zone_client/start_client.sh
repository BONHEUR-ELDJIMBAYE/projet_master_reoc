#!/bin/sh

# Gateway en arrière-plan
node server.js --local_ip "${SRV_LOCAL_IP:-0.0.0.0}" --local_port 8080 --local_name srv 
  


sleep 3

# Device au premier plan
node application.js --remote_ip "${SRV_REMOTE_IP:-127.0.0.1}" --remote_port 8080 --device_name "app" --send_period 5000




