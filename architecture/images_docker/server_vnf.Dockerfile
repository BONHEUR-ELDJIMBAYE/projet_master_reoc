FROM node:18-alpine


RUN apk add --update --no-cache \
        bash \
        tcpdump \
        iperf \
        busybox-extras \
        iproute2 \
        iputils \
        net-tools
       
WORKDIR /app
COPY test_server.js /app/
RUN npm install express systeminformation yargs


ENV VIM_EMU_CMD "node /app/test_server.js --local_ip 0.0.0.0 --local_port 8080"
ENV VIM_EMU_CMD_STOP "echo 'Stopping the VNF container...'"


CMD /bin/bash
