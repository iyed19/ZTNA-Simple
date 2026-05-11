ip addr add 192.168.42.157/24 dev eth0
ip route add default via 192.168.42.1 dev eth0
ip addr add 192.168.3.2/24 dev eth1
ip route add 192.168.1.0/24 via 192.168.3.1 dev eth1
ip route add 192.168.2.0/24 via 192.168.3.1 dev eth1
echo "nameserver 8.8.8.8" > /etc/resolv.conf
pip install pyjwt -q && python3 /client.py &