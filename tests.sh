#!/bin/bash

# Tests validos (1-5)
for i in {1..5}; do
    echo "Test $i"
    
    python3 main.py tests/test$i.txt
    sleep 10
done

echo ""
echo "Cambiando a tests invalidos"
echo ""
sleep 3

# Tests invalidos (6-10)
for i in {6..10}; do
    echo "Test $i"
    python3 main.py tests/test$i.txt
    sleep 10
done

echo "Todos los tests completados"
