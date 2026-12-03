FROM node:18-alpine


RUN apk add --update --no-cache \
        bash \
        tcpdump \
        iperf \
        busybox-extras \
        iproute2 \
        iputils
       
WORKDIR /app
COPY server.js /app/
RUN npm install express systeminformation yargs


CMD /bin/bash
