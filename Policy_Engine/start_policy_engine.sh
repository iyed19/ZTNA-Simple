ip addr add 192.168.75.129/24 dev eth0
ip route add default via 192.168.75.2 dev eth0
ip addr add 192.168.1.1/24 dev eth1
ip route add 192.168.2.0/24 via 192.168.1.2 dev eth1
ip addr add 192.168.3.1/24 dev eth2
echo "nameserver 8.8.8.8" > /etc/resolv.conf
pip install flask pyjwt && python3 /policy_engine.py &