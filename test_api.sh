#!/bin/bash

# Script de teste da API Flask
echo "Testing Flask CRUD API..."

API_URL="http://localhost:8000"

echo "1. Testing health endpoint..."
curl -X GET "$API_URL/health"
echo -e "\n"

echo "2. Testing register endpoint..."
curl -X POST "$API_URL/register" \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser1", "password": "password123"}'
echo -e "\n"

echo "3. Testing register endpoint (should fail - duplicate)..."
curl -X POST "$API_URL/register" \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser1", "password": "password123"}'
echo -e "\n"

echo "4. Testing login endpoint..."
curl -X POST "$API_URL/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser1", "password": "password123"}'
echo -e "\n"

echo "5. Testing balance endpoint..."
curl -X GET "$API_URL/users/1/balance"
echo -e "\n"

echo "6. Testing buy endpoint..."
curl -X POST "$API_URL/users/1/buy" \
  -H "Content-Type: application/json" \
  -d '{"amount": 250.0}'
echo -e "\n"

echo "7. Testing balance after buy..."
curl -X GET "$API_URL/users/1/balance"
echo -e "\n"

echo "8. Testing sell endpoint..."
curl -X POST "$API_URL/users/1/sell" \
  -H "Content-Type: application/json" \
  -d '{"amount": 100.0}'
echo -e "\n"

echo "9. Testing final balance..."
curl -X GET "$API_URL/users/1/balance"
echo -e "\n"

echo "API testing completed!"
