#!/bin/bash
URL=http://127.0.0.1:4000/main/evm/11155111
rpc() { curl -s -o /dev/null -X POST -H "Content-Type: application/json" --data "$1" $URL; }
akhir=$((SECONDS+900))
while [ $SECONDS -lt $akhir ]; do
  for i in 1 2 3; do
    rpc '{"jsonrpc":"2.0","method":"eth_getBalance","params":["0xDf480C7366Cf171DDcD55B2e5eFA93a01846563c","latest"],"id":1}'
  done
  rpc '{"jsonrpc":"2.0","method":"eth_getBlockByNumber","params":["0xbb9000",false],"id":1}'
  if [ $((SECONDS % 60)) -lt 5 ]; then
    for i in $(seq 1 80); do
      rpc '{"jsonrpc":"2.0","method":"eth_chainId","params":[],"id":1}' &
    done
    wait
  fi
  sleep 5
done
