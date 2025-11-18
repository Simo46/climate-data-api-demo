#!/bin/bash
set -e  # Exit on error

# Colori output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # Nessun Colore

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN} Climate Data API Demo - Deploy Automatico${NC}"
echo -e "${GREEN}========================================${NC}\n"

# Configurazione
DOCKER_HUB_USER="simonedev1"
SSH_KEY="$HOME/.ssh/climate-data-api-demo-key"
TERRAFORM_DIR="infrastructure/terraform"

# Step 1: Terraform Apply
echo -e "${YELLOW}[1/9] Applicazione dell'infrastruttura Terraform...${NC}"
cd "$TERRAFORM_DIR"
docker compose --profile tools up -d terraform
docker compose exec -T terraform terraform apply -auto-approve

# Extrae gli IP dall'output di Terraform
echo -e "${YELLOW}[2/9] Estrazione degli IP delle istanze EC2...${NC}"
API_IP=$(docker compose exec -T terraform terraform output -raw api_public_ip)
ML_IP=$(docker compose exec -T terraform terraform output -raw ml_public_ip)

echo -e "${GREEN} API IP: $API_IP${NC}"
echo -e "${GREEN} ML IP: $ML_IP${NC}"

cd ../..

# Step 2: Aspetta che le istanze EC2 siano pronte
echo -e "${YELLOW}[3/9] Attesa che le istanze EC2 siano pronte (installazione Docker)...${NC}"
sleep 120  # Aspetta che lo script user_data installi Docker

# Funzione per controllare se Docker è pronto su un'istanza
check_docker_ready() {
    local ip=$1
    ssh -i "$SSH_KEY" -o StrictHostKeyChecking=no -o ConnectTimeout=5 ec2-user@"$ip" \
        "test -f /home/ec2-user/docker-ready.txt && docker --version" &>/dev/null
}

# Aspetta che l'istanza API sia pronta
echo "Controllo istanza API..."
until check_docker_ready "$API_IP"; do
    echo "  Attesa Docker sull'istanza API..."
    sleep 10
done
echo -e "${GREEN} Istanza API pronta${NC}"

# Aspetta che l'istanza ML sia pronta
echo "Controllo istanza ML..."
until check_docker_ready "$ML_IP"; do
    echo "Attesa Docker sull'istanza ML..."
    sleep 10
done
echo -e "${GREEN} Istanza ML pronta${NC}"

# Step 3: Deploy PostgreSQL sull'istanza API
# NOTE: credenziali hardcoded - OK per demo, da cambiare per produzione
echo -e "${YELLOW}[4/9] Deploying PostgreSQL...${NC}"
ssh -i "$SSH_KEY" ec2-user@"$API_IP" << 'EOF'
docker network create climate-network 2>/dev/null || true
docker rm -f postgres 2>/dev/null || true
docker run -d \
  --name postgres \
  --network climate-network \
  -e POSTGRES_USER=python_user \
  -e POSTGRES_PASSWORD=python_password \
  -e POSTGRES_DB=climate_data_api_demo \
  -v pgdata:/var/lib/postgresql/data \
  -p 5432:5432 \
  postgres:18.0-alpine3.22
EOF

echo -e "${GREEN} PostgreSQL deployato${NC}"

# Aspetta che PostgreSQL sia pronto
echo "Attesa PostgreSQL pronto..."
sleep 15

# Step 4: Deploy dell'API service sull'istanza API
# NOTE: credenziali hardcoded - OK per demo, da cambiare per produzione
echo -e "${YELLOW}[5/9] Deploying API service...${NC}"
ssh -i "$SSH_KEY" ec2-user@"$API_IP" << EOF
docker pull ${DOCKER_HUB_USER}/climate-data-api-demo-api:latest
docker rm -f api 2>/dev/null || true
docker run -d \
  --name api \
  --network climate-network \
  -e ENV=production \
  -e DEBUG=False \
  -e DB_DRIVER=postgresql \
  -e DB_HOST=postgres \
  -e DB_DATABASE=climate_data_api_demo \
  -e DB_USERNAME=python_user \
  -e DB_PASSWORD=python_password \
  -e DB_PORT=5432 \
  -e ML_SERVICE_URL=http://${ML_IP}:8001 \
  -p 8000:8000 \
  ${DOCKER_HUB_USER}/climate-data-api-demo-api:latest
EOF

echo -e "${GREEN} API service deployato${NC}"

# Aspetta che l'API sia avviata
sleep 10

# Step 5: Esegui le migrazioni del database
echo -e "${YELLOW}[6/9] Esecuzione migrazioni del database...${NC}"
ssh -i "$SSH_KEY" ec2-user@"$API_IP" << 'EOF'
docker exec api alembic upgrade head
EOF

echo -e "${GREEN} Migrazioni del database completate${NC}"

# Step 6: Docker Hub login (servirebbe per le immagini private, ma non fa male nemmeno per quelle pubbliche)
echo -e "${YELLOW}[7/8] Autenticazione Docker Hub...${NC}"
echo -e "${YELLOW}Inserisci le tue credenziali Docker Hub:${NC}"
read -p "Docker Hub username [$DOCKER_HUB_USER]: " INPUT_USER
DOCKER_HUB_USER=${INPUT_USER:-$DOCKER_HUB_USER}
read -sp "Docker Hub password/token: " DOCKER_HUB_PASSWORD
echo ""

# Login su entrambe le istanze
echo "Login su Docker Hub sull'istanza API..."
ssh -i "$SSH_KEY" ec2-user@"$API_IP" << EOF
echo "$DOCKER_HUB_PASSWORD" | docker login -u "$DOCKER_HUB_USER" --password-stdin
EOF

echo "Login su Docker Hub sull'istanza ML..."
ssh -i "$SSH_KEY" ec2-user@"$ML_IP" << EOF
echo "$DOCKER_HUB_PASSWORD" | docker login -u "$DOCKER_HUB_USER" --password-stdin
EOF

echo -e "${GREEN} Autenticazione Docker Hub completata${NC}"

# Step 7: Deploy ML service sull'istanza ML
echo -e "${YELLOW}[8/8] Deploying ML service...${NC}"
ssh -i "$SSH_KEY" ec2-user@"$ML_IP" << EOF
docker pull ${DOCKER_HUB_USER}/climate-data-api-demo-ml-service:latest
docker rm -f ml 2>/dev/null || true
docker run -d \
  --name ml \
  -e APP_PORT=8001 \
  -p 8001:8001 \
  ${DOCKER_HUB_USER}/climate-data-api-demo-ml-service:latest
EOF

echo -e "${GREEN}ML service deployato${NC}"

# Attendi che il servizio ML si avvii
sleep 10

# Step 8: Allena il modello ML
echo -e "${YELLOW}[9/9] Allenamento del modello ML...${NC}"
ssh -i "$SSH_KEY" ec2-user@"$ML_IP" << 'EOF'
docker exec ml python app/utils/train_model.py
EOF

echo -e "${GREEN} Modello ML allenato${NC}"

# Step 9: Verifica del deployment
echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN} DEPLOYMENT COMPLETATO!${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${YELLOW}Test degli endpoint...${NC}"

# Test API health
API_HEALTH=$(curl -s http://$API_IP:8000/health)
echo -e "API Health: ${GREEN}$API_HEALTH${NC}"

# Test ML health
ML_HEALTH=$(curl -s http://$ML_IP:8001/health)
echo -e "ML Health: ${GREEN}$ML_HEALTH${NC}"

echo -e "\n${GREEN}Tutti i servizi sono attivi e funzionanti!${NC}\n"

echo -e "${YELLOW}URL di accesso:${NC}"
echo -e "  API Swagger: http://$API_IP:8000/docs"
echo -e "  ML Swagger: http://$ML_IP:8001/docs"
echo -e "\n${YELLOW}Comandi SSH:${NC}"
echo -e "  API: ssh -i $SSH_KEY ec2-user@$API_IP"
echo -e "  ML: ssh -i $SSH_KEY ec2-user@$ML_IP"

echo -e "\n${GREEN}Fatto!${NC}\n"
