ip addr add 192.168.2.2/24 dev eth0
ip route add 192.168.1.0/24 via 192.168.2.1 dev eth0
ip addr add 192.168.75.130/24 dev eth1
ip route add default via 192.168.75.2 dev eth1
echo "nameserver 8.8.8.8" > /etc/resolv.conf
ip route add 192.168.3.0/24 via 192.168.2.1 dev eth0
pip install flask pyjwt && python3 /protected_app.py &
