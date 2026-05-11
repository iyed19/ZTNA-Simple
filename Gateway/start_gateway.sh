ip addr add 192.168.1.2/24 dev eth0
ip addr add 192.168.2.1/24 dev eth1
echo 1 > /proc/sys/net/ipv4/ip_forward
ip route add 192.168.3.0/24 via 192.168.1.1 dev eth0