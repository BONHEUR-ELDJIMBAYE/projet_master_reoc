# Copyright (c) 2015 SONATA-NFV and Paderborn University
# ALL RIGHTS RESERVED.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# Neither the name of the SONATA-NFV, Paderborn University
# nor the names of its contributors may be used to endorse or promote
# products derived from this software without specific prior written
# permission.
#
# This work has been performed in the framework of the SONATA project,
# funded by the European Commission under Grant number 671517 through
# the Horizon 2020 and 5G-PPP programmes. The authors would like to
# acknowledge the contributions of their colleagues of the SONATA
# partner consortium (www.sonata-nfv.eu).
import logging
import time
from mininet.log import setLogLevel
from emuvim.dcemulator.net import DCNetwork
from emuvim.api.rest.rest_api_endpoint import RestApiEndpoint
from emuvim.api.openstack.openstack_api_endpoint import OpenstackApiEndpoint

logging.basicConfig(level=logging.INFO)
setLogLevel('info')  # set Mininet loglevel
logging.getLogger('werkzeug').setLevel(logging.DEBUG)
logging.getLogger('api.openstack.base').setLevel(logging.DEBUG)
logging.getLogger('api.openstack.compute').setLevel(logging.DEBUG)
logging.getLogger('api.openstack.keystone').setLevel(logging.DEBUG)
logging.getLogger('api.openstack.nova').setLevel(logging.DEBUG)
logging.getLogger('api.openstack.neutron').setLevel(logging.DEBUG)
logging.getLogger('api.openstack.heat').setLevel(logging.DEBUG)
logging.getLogger('api.openstack.heat.parser').setLevel(logging.DEBUG)
logging.getLogger('api.openstack.glance').setLevel(logging.DEBUG)
logging.getLogger('api.openstack.helper').setLevel(logging.DEBUG)

# Coeur partage : Serveur, GI et GWF sur les deux switches.
SERVER_CORE_IP, SERVER_PORT = "10.0.0.11", 8080
GWI_IP, GWI_PORT = "10.0.0.20", 8181
GWF1_IP, GWF1_PORT = "10.0.0.30", 8282
GWF2_IP, GWF2_PORT = "10.0.0.40", 8282
GWF3_IP, GWF3_PORT = "10.0.0.50", 8282

# Reseau App-Serveur.
SERVER_APP_IP = "10.0.1.1"
APP_IP = "10.0.1.2"

# Un reseau distinct pour chaque paire GWF-device.
GWF1_DEVICE_IP, DEVICE1_IP, DEVICE1_PORT = "10.0.11.1", "10.0.11.2", 9001
GWF2_DEVICE_IP, DEVICE2_IP, DEVICE2_PORT = "10.0.12.1", "10.0.12.2", 9001
GWF3_DEVICE_IP, DEVICE3_IP, DEVICE3_PORT = "10.0.13.1", "10.0.13.2", 9001

DEVICE_PERIOD = 3000
APP_PERIOD = 5000

#permet de demarrer une commande dans un conteneur et d'écrire sa sortie dans un fichier de log en arrière-plan
def start_background(node, command, log_name):
    """Lance une commande dans le conteneur et écrit sa sortie dans un fichier."""
    node.cmd("{} > /tmp/{}.log 2>&1 &".format(command, log_name))


def create_topology():
    net = DCNetwork(monitor=False, enable_learning=True)

    dc1 = net.addDatacenter("dc1")
    # add OpenStack-like APIs to the emulated DC
    api1 = OpenstackApiEndpoint("0.0.0.0", 6001)
    api1.connect_datacenter(dc1)
    api1.start()
    api1.connect_dc_network(net)
    # add the command line interface endpoint to the emulated DC (REST API)
    rapi1 = RestApiEndpoint("0.0.0.0", 5001)
    rapi1.connectDCNetwork(net)
    rapi1.connectDatacenter(dc1)
    rapi1.start()

    #info('*** Adding docker containers\n')
    
    #la zone du ou  il ya l'application et le serveur
    serveur = net.addDocker(
        'Serveur', ip=SERVER_CORE_IP + "/24", dimage='zone-client:latest')
    application = net.addDocker(
        'App', ip=APP_IP + "/24", dimage='zone-client:latest')
    gateway_intermediaire = net.addDocker(
        'GI', ip=GWI_IP + "/24", dimage='gi:latest')

    gwf1 = net.addDocker('gwf1', ip=GWF1_IP + "/24", dimage='zone:latest')
    device1 = net.addDocker(
        'device1', ip=DEVICE1_IP + "/24", dimage='zone:latest')
    gwf2 = net.addDocker('gwf2', ip=GWF2_IP + "/24", dimage='zone:latest')
    device2 = net.addDocker(
        'device2', ip=DEVICE2_IP + "/24", dimage='zone:latest')
    gwf3 = net.addDocker('gwf3', ip=GWF3_IP + "/24", dimage='zone:latest')
    device3 = net.addDocker(
        'device3', ip=DEVICE3_IP + "/24", dimage='zone:latest')

    

    #info('*** Adding switch\n')
    s1 = net.addSwitch('s1')
    s2 = net.addSwitch('s2')

    # Les IP sont explicites pour eviter les adresses automatiques en doublon.
    # eth0 du serveur et des GWF rejoint le coeur.
    net.addLink(serveur, s1, params1={"ip": SERVER_CORE_IP + "/24"})
    net.addLink(
        application,
        serveur,
        params1={"ip": APP_IP + "/24"},
        params2={"ip": SERVER_APP_IP + "/24"}
    )
    net.addLink(s1, gateway_intermediaire, params2={"ip": GWI_IP + "/24"})
    net.addLink(s1, s2)
    net.addLink(s2, gwf1, params2={"ip": GWF1_IP + "/24"})
    net.addLink(s2, gwf2, params2={"ip": GWF2_IP + "/24"})
    net.addLink(s2, gwf3, params2={"ip": GWF3_IP + "/24"})

    # eth1 de chaque GWF rejoint le sous-reseau de son device.
    net.addLink(
        gwf1, device1,
        params1={"ip": GWF1_DEVICE_IP + "/24"},
        params2={"ip": DEVICE1_IP + "/24"}
    )
    net.addLink(
        gwf2, device2,
        params1={"ip": GWF2_DEVICE_IP + "/24"},
        params2={"ip": DEVICE2_IP + "/24"}
    )
    net.addLink(
        gwf3, device3,
        params1={"ip": GWF3_DEVICE_IP + "/24"},
        params2={"ip": DEVICE3_IP + "/24"}
    )



    net.start()

    # Serveur
    start_background(
        serveur,
        "node /app/server.js --local_ip {} --local_port {} --local_name srv"
        .format(SERVER_CORE_IP, SERVER_PORT),
        "server"
    )
    time.sleep(3)  # wait a bit for the server to start
    # Gateway intermédiaire, enfant du serveur
    start_background(
        gateway_intermediaire,
        "node /app/gateway.js --local_ip {} --local_port {} "
        "--local_name gwi --remote_ip {} --remote_port {} --remote_name srv"
        .format(GWI_IP, GWI_PORT, SERVER_CORE_IP, SERVER_PORT),
        "gwi"
    )
    time.sleep(3)  # wait a bit for the gateway to start
    # Gateways de zone, enfants de la gateway intermédiaire
    gateways = [
        (gwf1, GWF1_IP, GWF1_PORT, "gwf1"),
        (gwf2, GWF2_IP, GWF2_PORT, "gwf2"),
        (gwf3, GWF3_IP, GWF3_PORT, "gwf3"),
    ]

    for gateway, gateway_ip, gateway_port, gateway_name in gateways:
        start_background(
            gateway,
            "node /app/gateway.js --local_ip {} --local_port {} "
            "--local_name {} --remote_ip {} --remote_port {} "
            "--remote_name gwi"
            .format(
                gateway_ip, gateway_port, gateway_name,
                GWI_IP, GWI_PORT
            ),
            gateway_name
        )
        time.sleep(2)  # wait a bit for the gateway to start

    # Devices, chacun relié à sa gateway de zone
    devices = [
        (device1, DEVICE1_IP, DEVICE1_PORT, "device1",
         GWF1_DEVICE_IP, GWF1_PORT, "gwf1"),
        (device2, DEVICE2_IP, DEVICE2_PORT, "device2",
         GWF2_DEVICE_IP, GWF2_PORT, "gwf2"),
        (device3, DEVICE3_IP, DEVICE3_PORT, "device3",
         GWF3_DEVICE_IP, GWF3_PORT, "gwf3"),
    ]

    for (device, device_ip, device_port, device_name,
         gateway_ip, gateway_port, gateway_name) in devices:
        start_background(
            device,
            "node /app/device.js --local_ip {} --local_port {} "
            "--local_name {} --remote_ip {} --remote_port {} "
            "--remote_name {} --send_period {}"
            .format(
                device_ip, device_port, device_name,
                gateway_ip, gateway_port, gateway_name, DEVICE_PERIOD
            ),
            device_name
        )

        time.sleep(DEVICE_PERIOD / 1000 + 1)

    # Une application par device, toutes interrogent le serveur.
        # Une application qui interroge device1
    start_background(
        application,
        "node /app/application.js --remote_ip {} --remote_port {} "
        "--device_name device1 --send_period {}"
        .format(SERVER_APP_IP, SERVER_PORT, APP_PERIOD),
        "application"
    )


    net.CLI()
    # when the user types exit in the CLI, we stop the emulator
    net.stop()


def main():
    create_topology()


if __name__ == '__main__':
    main()
